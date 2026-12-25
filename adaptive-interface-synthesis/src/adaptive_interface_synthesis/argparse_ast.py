"""Static argparse discovery without importing or executing the target program."""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .errors import DiscoveryError, UnsupportedProgram
from .models import ArgumentGroupSpec, ArgumentSpec, MutuallyExclusiveGroupSpec, ParserSpec
from .util import safe_slug


_ALLOWED_KEYWORDS = {"action", "choices", "const", "default", "dest", "help", "metavar", "nargs", "required", "type"}
_ALLOWED_ACTIONS = {"store", "store_true", "store_false", "store_const", "count", "append"}
_ALLOWED_TYPES = {"str": "string", "int": "integer", "float": "number", "Path": "path", "pathlib.Path": "path"}
_ALLOWED_NARGS = {None, "?", "*", "+"}


@dataclass
class _ParserRecord:
    variable: str
    line: int
    prog: str | None
    description: str | None


@dataclass
class _ArgumentGroupRecord:
    variable: str
    group_id: str
    title: str
    description: str | None
    line: int


@dataclass
class _MutexRecord:
    variable: str
    group_id: str
    required: bool
    section_id: str
    line: int
    member_names: list[str] = field(default_factory=list)


class ArgparseStaticExtractor(ast.NodeVisitor):
    """Extract a deliberately bounded, literal-only argparse grammar."""

    def __init__(self, source: str, filename: str) -> None:
        self.source = source
        self.filename = filename
        self.argparse_aliases: set[str] = set()
        self.argument_parser_names: set[str] = set()
        self.path_names: set[str] = set()
        self.parser_records: dict[str, _ParserRecord] = {}
        self.argument_groups: dict[str, _ArgumentGroupRecord] = {}
        self.mutex_groups: dict[str, _MutexRecord] = {}
        self.parser_construction_count = 0
        self.arguments: list[ArgumentSpec] = []
        self.parse_args_vars: set[str] = set()
        self.unsupported: list[dict[str, Any]] = []
        self._seen_argument_lines: set[int] = set()
        self._handled_constructor_lines: set[int] = set()

    def extract(self) -> ParserSpec:
        try:
            tree = ast.parse(self.source, filename=self.filename)
        except SyntaxError as exc:
            raise DiscoveryError(f"Unable to parse Python source: {exc}") from exc
        self.visit(tree)
        if not self.parser_records:
            raise UnsupportedProgram("No statically recognizable argparse.ArgumentParser construction was found.")
        if self.parser_construction_count != 1 or len(self.parser_records) != 1:
            raise UnsupportedProgram(
                "The bounded slice requires exactly one argparse parser.",
                details={"parser_variables": sorted(self.parser_records), "construction_count": self.parser_construction_count},
            )
        if self.unsupported:
            raise UnsupportedProgram(
                "The argparse program uses behavior outside the first bounded grammar retained and deepened through PASS 03.",
                details={"unsupported": self.unsupported},
            )
        parser_variable, record = next(iter(self.parser_records.items()))
        if parser_variable not in self.parse_args_vars:
            raise UnsupportedProgram("The discovered parser is never observed calling parse_args().")
        if not self.arguments:
            raise UnsupportedProgram("The discovered parser defines no arguments.")
        self._validate_uniqueness()
        mutex_specs: list[MutuallyExclusiveGroupSpec] = []
        for group in self.mutex_groups.values():
            if len(group.member_names) < 2:
                raise UnsupportedProgram(
                    "A supported mutually exclusive group must contain at least two arguments.",
                    details={"group_id": group.group_id, "members": group.member_names},
                )
            mutex_specs.append(
                MutuallyExclusiveGroupSpec(
                    group_id=group.group_id,
                    variable=group.variable,
                    required=group.required,
                    member_names=list(group.member_names),
                    section_id=group.section_id,
                    line=group.line,
                )
            )
        return ParserSpec(
            prog=record.prog,
            description=record.description,
            arguments=self.arguments,
            argument_groups=[
                ArgumentGroupSpec(
                    group_id=group.group_id,
                    variable=group.variable,
                    title=group.title,
                    description=group.description,
                    line=group.line,
                )
                for group in self.argument_groups.values()
            ],
            mutually_exclusive_groups=mutex_specs,
            parser_variable=parser_variable,
            parse_args_observed=True,
            source_lines={"parser": record.line, "parse_args": min(self._parse_lines(parser_variable))},
        )

    def _validate_uniqueness(self) -> None:
        names: set[str] = set()
        flags: set[str] = set()
        for argument in self.arguments:
            if argument.name in names:
                raise UnsupportedProgram("Duplicate argparse destination is unsupported.", details={"name": argument.name})
            names.add(argument.name)
            for flag in argument.flags:
                if not argument.positional and flag in flags:
                    raise UnsupportedProgram("Duplicate optional flag is unsupported.", details={"flag": flag})
                if not argument.positional:
                    flags.add(flag)

    def _parse_lines(self, parser_variable: str) -> list[int]:
        lines: list[int] = []
        tree = ast.parse(self.source, filename=self.filename)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and self._method_owner(node.func, "parse_args") == parser_variable:
                lines.append(node.lineno)
        return lines or [0]

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            if alias.name == "argparse":
                self.argparse_aliases.add(alias.asname or "argparse")
            if alias.name == "pathlib":
                self.path_names.add(alias.asname or "pathlib")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module == "argparse":
            for alias in node.names:
                if alias.name == "ArgumentParser":
                    self.argument_parser_names.add(alias.asname or alias.name)
        if node.module == "pathlib":
            for alias in node.names:
                if alias.name == "Path":
                    self.path_names.add(alias.asname or alias.name)
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name) or not isinstance(node.value, ast.Call):
            self.generic_visit(node)
            return
        target = node.targets[0].id
        call = node.value
        if self._is_argument_parser_constructor(call.func):
            kwargs = self._literal_keywords(call, context="ArgumentParser")
            unknown = sorted(set(kwargs) - {"prog", "description", "add_help", "allow_abbrev"})
            if unknown:
                self._unsupported(node, "unsupported_parser_keywords", unknown)
            if call.args:
                self._unsupported(node, "positional_ArgumentParser_constructor_arguments", len(call.args))
            self.parser_construction_count += 1
            self.parser_records[target] = _ParserRecord(
                variable=target,
                line=node.lineno,
                prog=self._optional_string(kwargs.get("prog"), node, "prog"),
                description=self._optional_string(kwargs.get("description"), node, "description"),
            )
            self._handled_constructor_lines.add(node.lineno)
        else:
            group_owner = self._method_owner(call.func, "add_argument_group")
            if group_owner in self.parser_records:
                self._register_argument_group(target, call, node)
                self._handled_constructor_lines.add(node.lineno)
            else:
                mutex_owner = self._method_owner(call.func, "add_mutually_exclusive_group")
                if mutex_owner in self.parser_records or mutex_owner in self.argument_groups:
                    self._register_mutex_group(target, mutex_owner, call, node)
                    self._handled_constructor_lines.add(node.lineno)
                elif mutex_owner in self.mutex_groups:
                    self._unsupported(node, "nested_mutually_exclusive_groups_are_not_supported", None)
        self.generic_visit(node)

    def _register_argument_group(self, target: str, call: ast.Call, node: ast.Assign) -> None:
        if len(call.args) > 2:
            self._unsupported(node, "argument_group_accepts_at_most_title_and_description", len(call.args))
            return
        kwargs = self._literal_keywords(call, context="add_argument_group")
        unknown = sorted(set(kwargs) - {"title", "description"})
        if unknown:
            self._unsupported(node, "unsupported_argument_group_keywords", unknown)
            return
        title_value = self._literal(call.args[0], "argument group title") if call.args else kwargs.get("title")
        description_value = self._literal(call.args[1], "argument group description") if len(call.args) == 2 else kwargs.get("description")
        if not isinstance(title_value, str) or not title_value:
            self._unsupported(node, "argument_group_title_must_be_nonempty_literal_string", None)
            return
        if description_value is not None and not isinstance(description_value, str):
            self._unsupported(node, "argument_group_description_must_be_literal_string", None)
            return
        group_id = f"section-{safe_slug(title_value)}-{node.lineno}"
        self.argument_groups[target] = _ArgumentGroupRecord(target, group_id, title_value, description_value, node.lineno)

    def _register_mutex_group(self, target: str, owner: str, call: ast.Call, node: ast.Assign) -> None:
        if call.args:
            self._unsupported(node, "mutually_exclusive_group_positional_arguments_are_not_supported", len(call.args))
            return
        kwargs = self._literal_keywords(call, context="add_mutually_exclusive_group")
        unknown = sorted(set(kwargs) - {"required"})
        if unknown:
            self._unsupported(node, "unsupported_mutually_exclusive_group_keywords", unknown)
            return
        required = kwargs.get("required", False)
        if not isinstance(required, bool):
            self._unsupported(node, "mutually_exclusive_group_required_must_be_literal_boolean", None)
            return
        section_id = self.argument_groups[owner].group_id if owner in self.argument_groups else "general"
        group_id = f"mutex-{safe_slug(target)}-{node.lineno}"
        self.mutex_groups[target] = _MutexRecord(target, group_id, required, section_id, node.lineno)

    def visit_Call(self, node: ast.Call) -> None:
        owner = self._method_owner(node.func, "add_argument")
        if owner in self.parser_records or owner in self.argument_groups or owner in self.mutex_groups:
            if node.lineno not in self._seen_argument_lines:
                self._seen_argument_lines.add(node.lineno)
                try:
                    argument = self._extract_argument(node, owner)
                    self.arguments.append(argument)
                    if owner in self.mutex_groups:
                        self.mutex_groups[owner].member_names.append(argument.name)
                except UnsupportedProgram as exc:
                    self._unsupported(node, exc.args[0], exc.details)

        for method in ("add_subparsers", "set_defaults", "register"):
            method_owner = self._method_owner(node.func, method)
            if method_owner in self.parser_records or method_owner in self.argument_groups or method_owner in self.mutex_groups:
                self._unsupported(node, f"unsupported_argparse_method:{method}", None)

        for method in ("add_argument_group", "add_mutually_exclusive_group"):
            method_owner = self._method_owner(node.func, method)
            if method_owner in self.parser_records or method_owner in self.argument_groups or method_owner in self.mutex_groups:
                if node.lineno not in self._handled_constructor_lines:
                    self._unsupported(node, f"{method}_result_must_be_assigned_to_a_name", None)

        parse_owner = self._method_owner(node.func, "parse_args")
        if parse_owner in self.parser_records:
            if node.args or node.keywords:
                self._unsupported(node, "parse_args_with_explicit_arguments", None)
            self.parse_args_vars.add(parse_owner)
        self.generic_visit(node)

    def _extract_argument(self, node: ast.Call, owner: str) -> ArgumentSpec:
        if not node.args:
            raise UnsupportedProgram("add_argument_without_name")
        flags: list[str] = []
        for raw in node.args:
            value = self._literal(raw, "argument name")
            if not isinstance(value, str) or not value:
                raise UnsupportedProgram("dynamic_or_invalid_argument_name")
            flags.append(value)
        kwargs = self._literal_keywords(node, context="add_argument", allow_type_expression=True)
        unknown = sorted(set(kwargs) - _ALLOWED_KEYWORDS)
        if unknown:
            raise UnsupportedProgram("unsupported_add_argument_keywords", details={"keywords": unknown})
        positional = not flags[0].startswith("-")
        if positional and any(flag.startswith("-") for flag in flags):
            raise UnsupportedProgram("mixed_positional_and_optional_names")
        if not positional and any(not flag.startswith("-") for flag in flags):
            raise UnsupportedProgram("mixed_positional_and_optional_names")
        action = kwargs.get("action", "store")
        if "const" in kwargs and action != "store_const":
            raise UnsupportedProgram("const_requires_store_const_action")
        if action == "store_const" and "const" not in kwargs:
            raise UnsupportedProgram("store_const_requires_literal_const")
        if action == "store_const" and not isinstance(kwargs.get("const"), (str, int, float, bool, type(None))):
            raise UnsupportedProgram("store_const_requires_scalar_literal_const")
        if not isinstance(action, str) or action not in _ALLOWED_ACTIONS:
            raise UnsupportedProgram("unsupported_action", details={"action": action})
        nargs = kwargs.get("nargs")
        if isinstance(nargs, int):
            if nargs < 1 or nargs > 16:
                raise UnsupportedProgram("unsupported_integer_nargs", details={"nargs": nargs})
        elif nargs not in _ALLOWED_NARGS:
            raise UnsupportedProgram("unsupported_nargs", details={"nargs": nargs})
        if action in {"store_true", "store_false", "store_const", "count", "append"} and nargs is not None:
            raise UnsupportedProgram("action_nargs_combination_is_unsupported")
        if nargs == "?" and not positional:
            raise UnsupportedProgram("optional_nargs_question_mark_is_not_supported_in_pass02")
        dest = kwargs.get("dest")
        if dest is not None and (not isinstance(dest, str) or not dest):
            raise UnsupportedProgram("invalid_dest")
        derived_name = flags[0] if positional else max(flags, key=len).lstrip("-").replace("-", "_")
        name = derived_name if action == "store_const" else (dest or derived_name)
        value_type = self._normalize_type(kwargs.get("type"), action)
        choices = kwargs.get("choices")
        if choices is not None:
            if not isinstance(choices, (list, tuple)) or not choices:
                raise UnsupportedProgram("choices_must_be_nonempty_literal_list_or_tuple")
            choices = list(choices)
            for choice in choices:
                if not isinstance(choice, (str, int, float)):
                    raise UnsupportedProgram("unsupported_choice_value", details={"choice": repr(choice)})
        explicit_required = kwargs.get("required", False)
        if not isinstance(explicit_required, bool):
            raise UnsupportedProgram("required_must_be_literal_boolean")
        if owner in self.mutex_groups and explicit_required:
            raise UnsupportedProgram("individual_required_members_inside_mutex_groups_are_not_supported")
        required = explicit_required if not positional else nargs not in {"?", "*"}
        default_is_explicit = "default" in kwargs
        default = kwargs.get("default")
        if action == "store_true" and not default_is_explicit:
            default = False
        elif action == "store_false" and not default_is_explicit:
            default = True
        elif action == "store_const" and not default_is_explicit:
            default = False
        elif action == "count" and not default_is_explicit:
            default = 0
        elif action == "append" and not default_is_explicit:
            default = []
        help_text = kwargs.get("help", "")
        if help_text is None:
            help_text = ""
        if not isinstance(help_text, str):
            raise UnsupportedProgram("help_must_be_literal_string")
        metavar = kwargs.get("metavar")
        if metavar is not None and not isinstance(metavar, str):
            raise UnsupportedProgram("metavar_must_be_literal_string")
        section_id = self.argument_groups[owner].group_id if owner in self.argument_groups else (
            self.mutex_groups[owner].section_id if owner in self.mutex_groups else "general"
        )
        mutex_id = self.mutex_groups[owner].group_id if owner in self.mutex_groups else None
        if mutex_id and action == "store" and default is not None and default != "" and default != []:
            raise UnsupportedProgram(
                "mutex_store_arguments_with_nonempty_defaults_are_not_supported",
                details={"argument": name, "default": default},
            )
        return ArgumentSpec(
            name=name,
            flags=flags,
            positional=positional,
            required=required,
            value_type=value_type,
            action=action,
            default=default,
            default_is_explicit=default_is_explicit,
            choices=choices,
            help=help_text,
            metavar=metavar,
            nargs=nargs,
            control=self._initial_control_for(action, value_type, choices, nargs),
            emit_policy=self._emit_policy(positional, required, action, default),
            section_id=section_id,
            mutually_exclusive_group_id=mutex_id,
            evidence=[f"source:{self.filename}:line:{node.lineno}", f"ast:add_argument:{owner}"],
        )


    @staticmethod
    def _initial_control_for(action: str, value_type: str, choices: list[Any] | None, nargs: str | int | None) -> str:
        if action in {"store_true", "store_false", "store_const"}:
            return "checkbox"
        if action == "count":
            return "integer_spinner"
        if action == "append":
            return "repeatable_text"
        if choices:
            return "choice_select"
        if nargs in {"*", "+"} or isinstance(nargs, int):
            return "repeatable_text"
        if value_type == "path":
            return "file_path"
        if value_type in {"integer", "number"}:
            return "numeric_entry"
        return "text_entry"

    @staticmethod
    def _emit_policy(positional: bool, required: bool, action: str, default: Any) -> str:
        if action in {"store_true", "store_false", "store_const", "count"}:
            return "emit_when_action_state_differs_from_default"
        if action == "append":
            return "emit_repeated_flag_for_each_value"
        if positional:
            return "emit_required_or_nondefault_positional"
        if required:
            return "emit_required_optional"
        if default is not None:
            return "omit_when_equal_to_default"
        return "emit_when_nonmissing"

    def _literal_keywords(self, node: ast.Call, *, context: str, allow_type_expression: bool = False) -> dict[str, Any]:
        values: dict[str, Any] = {}
        for keyword in node.keywords:
            if keyword.arg is None:
                raise UnsupportedProgram(f"{context} uses **kwargs, which is not statically bounded")
            if allow_type_expression and keyword.arg == "type":
                values[keyword.arg] = self._expression_name(keyword.value)
            else:
                values[keyword.arg] = self._literal(keyword.value, f"{context}.{keyword.arg}")
        return values

    def _literal(self, node: ast.AST, label: str) -> Any:
        try:
            return ast.literal_eval(node)
        except (ValueError, TypeError) as exc:
            raise UnsupportedProgram(f"{label} must be a literal value") from exc

    def _expression_name(self, node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            return f"{node.value.id}.{node.attr}"
        raise UnsupportedProgram("argument type must be one of str, int, float, or pathlib.Path")

    def _normalize_type(self, raw_type: Any, action: str) -> str:
        if action in {"store_true", "store_false", "store_const"}:
            return "boolean"
        if action == "count":
            return "integer"
        if action == "append" and raw_type is None:
            return "string"
        if raw_type is None:
            return "string"
        normalized = _ALLOWED_TYPES.get(raw_type)
        if normalized is None:
            raise UnsupportedProgram("unsupported_argument_type", details={"type": raw_type})
        return normalized

    def _is_argument_parser_constructor(self, node: ast.AST) -> bool:
        if isinstance(node, ast.Name):
            return node.id in self.argument_parser_names
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            return node.attr == "ArgumentParser" and node.value.id in self.argparse_aliases
        return False

    @staticmethod
    def _method_owner(node: ast.AST, method: str) -> str | None:
        if isinstance(node, ast.Attribute) and node.attr == method and isinstance(node.value, ast.Name):
            return node.value.id
        return None

    @staticmethod
    def _optional_string(value: Any, node: ast.AST, label: str) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str):
            raise UnsupportedProgram(f"ArgumentParser.{label} must be a literal string")
        return value

    def _unsupported(self, node: ast.AST, reason: str, details: Any) -> None:
        self.unsupported.append({"line": getattr(node, "lineno", None), "reason": reason, "details": details})


def extract_argparse_spec(path: Path) -> ParserSpec:
    return ArgparseStaticExtractor(path.read_text(encoding="utf-8"), path.name).extract()
