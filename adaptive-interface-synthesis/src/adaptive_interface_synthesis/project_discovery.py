"""PASS 06 bounded multi-file argparse and static subcommand discovery."""

from __future__ import annotations

import ast
import copy
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

from .argparse_ast import ArgparseStaticExtractor, _ArgumentGroupRecord, _MutexRecord
from .errors import DiscoveryError, UnsupportedProgram
from .models import ArgumentGroupSpec, ArgumentSpec, MutuallyExclusiveGroupSpec, ParserSpec
from .rules import select_controls
from .util import safe_slug


@dataclass(frozen=True)
class ProjectOperation:
    operation_id: str
    display_name: str
    description: str
    command_path: tuple[str, ...]
    parser: ParserSpec
    selected_rules: tuple[dict[str, Any], ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "operation_id": self.operation_id,
            "display_name": self.display_name,
            "description": self.description,
            "command_path": list(self.command_path),
            "parser": self.parser.to_dict(),
            "selected_rules": list(self.selected_rules),
        }


@dataclass(frozen=True)
class ProjectParserSpec:
    prog: str | None
    description: str | None
    operations: tuple[ProjectOperation, ...]
    parse_args_observed: bool
    source_files: tuple[str, ...]
    evidence: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "prog": self.prog,
            "description": self.description,
            "operations": [operation.to_dict() for operation in self.operations],
            "parse_args_observed": self.parse_args_observed,
            "source_files": list(self.source_files),
            "evidence": list(self.evidence),
        }


@dataclass(frozen=True)
class _Ref:
    kind: str
    key: str
    operation_id: str = "root"


@dataclass
class _OperationState:
    operation_id: str
    display_name: str
    description: str
    command_path: tuple[str, ...]
    arguments: list[ArgumentSpec] = field(default_factory=list)
    argument_groups: list[ArgumentGroupSpec] = field(default_factory=list)
    mutex_groups: dict[str, _MutexRecord] = field(default_factory=dict)
    handler: str | None = None


class _Interpreter:
    def __init__(self, root: Path, identity: dict[str, Any]) -> None:
        self.root = root
        self.identity = identity
        self.trees: dict[Path, ast.Module] = {}
        self.functions: dict[str, list[tuple[Path, ast.FunctionDef]]] = {}
        self.import_names: dict[Path, dict[str, str]] = {}
        self.helpers: dict[Path, ArgparseStaticExtractor] = {}
        self.root_ref: _Ref | None = None
        self.root_prog: str | None = None
        self.root_description: str | None = None
        self.root_arguments: list[ArgumentSpec] = []
        self.operations: dict[str, _OperationState] = {}
        self.parse_args_observed = False
        self.subparsers_created = False
        self.call_stack: list[str] = []
        self.evidence: list[str] = []
        self._load_sources()

    def _load_sources(self) -> None:
        for path in sorted(self.root.rglob("*.py")):
            relative = path.relative_to(self.root)
            if any(part in {"tests", "test", "__pycache__", ".venv", "venv"} for part in relative.parts):
                continue
            try:
                source = path.read_text(encoding="utf-8")
                tree = ast.parse(source, filename=str(relative))
            except (UnicodeDecodeError, SyntaxError) as exc:
                raise DiscoveryError(f"Unable to statically parse {relative}: {exc}") from exc
            self.trees[path] = tree
            aliases: dict[str, str] = {}
            helper = ArgparseStaticExtractor(source, str(relative))
            for node in tree.body:
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        aliases[alias.asname or alias.name] = alias.name
                        if alias.name == "argparse":
                            helper.argparse_aliases.add(alias.asname or "argparse")
                        if alias.name == "pathlib":
                            helper.path_names.add(alias.asname or "pathlib")
                elif isinstance(node, ast.ImportFrom):
                    for alias in node.names:
                        aliases[alias.asname or alias.name] = f"{node.module or ''}.{alias.name}".strip(".")
                        if node.module == "argparse" and alias.name == "ArgumentParser":
                            helper.argument_parser_names.add(alias.asname or alias.name)
                        if node.module == "pathlib" and alias.name == "Path":
                            helper.path_names.add(alias.asname or alias.name)
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if isinstance(node, ast.AsyncFunctionDef):
                        continue
                    self.functions.setdefault(node.name, []).append((path, node))
            self.import_names[path] = aliases
            self.helpers[path] = helper

    def run(self) -> ProjectParserSpec:
        entry = self.root / self.identity["entrypoint_source"]
        if entry not in self.trees:
            raise UnsupportedProgram("Identified entry-point source was not found in the parsed project.")
        launch = self.identity["launch"]
        if launch["kind"] == "console_script_callable":
            self._call_function(str(launch["callable"]), [], {}, preferred_path=entry)
        else:
            self._execute_statements(entry, self.trees[entry].body, {})
        if self.root_ref is None:
            raise UnsupportedProgram("No statically reachable argparse.ArgumentParser was found from the entry point.")
        if not self.parse_args_observed:
            raise UnsupportedProgram("The statically reachable parser is never observed calling parse_args().")
        if self.subparsers_created and self.root_arguments:
            raise UnsupportedProgram("PASS 06 does not yet support user-defined root options combined with subcommands.")
        if not self.operations:
            self.operations["root"] = _OperationState(
                operation_id="root",
                display_name=self.root_prog or launch["display_command"],
                description=self.root_description or "Run the discovered command.",
                command_path=(),
                arguments=self.root_arguments,
            )
        finalized: list[ProjectOperation] = []
        for operation in self.operations.values():
            if not operation.arguments:
                raise UnsupportedProgram("Every supported operation must define at least one argument.", details={"operation": operation.operation_id})
            mutex_specs: list[MutuallyExclusiveGroupSpec] = []
            for record in operation.mutex_groups.values():
                if len(record.member_names) < 2:
                    raise UnsupportedProgram("A mutex group must contain at least two arguments.", details={"operation": operation.operation_id, "group": record.group_id})
                mutex_specs.append(MutuallyExclusiveGroupSpec(
                    group_id=record.group_id,
                    variable=record.variable,
                    required=record.required,
                    member_names=list(record.member_names),
                    section_id=record.section_id,
                    line=record.line,
                ))
            parser = ParserSpec(
                prog=self.root_prog,
                description=operation.description,
                arguments=operation.arguments,
                argument_groups=operation.argument_groups,
                mutually_exclusive_groups=mutex_specs,
                parser_variable=self.root_ref.key,
                parse_args_observed=True,
                source_lines={"parser": 0, "parse_args": 0},
            )
            parser, rules = select_controls(parser)
            self._validate_unique(parser, operation.operation_id)
            finalized.append(ProjectOperation(
                operation_id=operation.operation_id,
                display_name=operation.display_name,
                description=operation.description,
                command_path=operation.command_path,
                parser=parser,
                selected_rules=tuple(rules),
            ))
        return ProjectParserSpec(
            prog=self.root_prog,
            description=self.root_description,
            operations=tuple(finalized),
            parse_args_observed=True,
            source_files=tuple(str(path.relative_to(self.root)) for path in sorted(self.trees)),
            evidence=tuple(sorted(set(self.evidence))),
        )

    @staticmethod
    def _validate_unique(parser: ParserSpec, operation_id: str) -> None:
        names: set[str] = set()
        flags: set[str] = set()
        for argument in parser.arguments:
            if argument.name in names:
                raise UnsupportedProgram("Duplicate destination inside operation.", details={"operation": operation_id, "name": argument.name})
            names.add(argument.name)
            for flag in argument.flags:
                if not argument.positional and flag in flags:
                    raise UnsupportedProgram("Duplicate flag inside operation.", details={"operation": operation_id, "flag": flag})
                if not argument.positional:
                    flags.add(flag)

    def _function(self, name: str, preferred_path: Path | None = None) -> tuple[Path, ast.FunctionDef]:
        candidates = self.functions.get(name, [])
        if preferred_path is not None:
            preferred = [item for item in candidates if item[0] == preferred_path]
            if len(preferred) == 1:
                return preferred[0]
        if len(candidates) != 1:
            raise UnsupportedProgram("A statically called parser helper must resolve uniquely.", details={"function": name, "matches": [str(path.relative_to(self.root)) for path, _ in candidates]})
        return candidates[0]

    def _call_function(self, name: str, args: list[Any], kwargs: dict[str, Any], *, preferred_path: Path | None = None) -> Any:
        if name in self.call_stack:
            raise UnsupportedProgram("Recursive parser construction is unsupported.", details={"call_stack": self.call_stack + [name]})
        if len(self.call_stack) >= 32:
            raise UnsupportedProgram("Parser-construction call depth exceeded 32.")
        path, function = self._function(name, preferred_path)
        parameters = [parameter.arg for parameter in function.args.args]
        if len(args) > len(parameters):
            raise UnsupportedProgram("Parser helper received too many positional arguments.", details={"function": name})
        env: dict[str, Any] = {}
        for parameter, value in zip(parameters, args):
            env[parameter] = value
        for key, value in kwargs.items():
            if key not in parameters:
                raise UnsupportedProgram("Parser helper received an unknown keyword.", details={"function": name, "keyword": key})
            env[key] = value
        if function.args.defaults:
            default_parameters = parameters[len(parameters) - len(function.args.defaults):]
            for parameter, default_node in zip(default_parameters, function.args.defaults):
                if parameter not in env:
                    try:
                        env[parameter] = self._static_value(path, default_node, env)
                    except UnsupportedProgram:
                        # An unresolved default remains unknown.  It is still optional for
                        # call binding, but condition evaluation will fail closed if parser
                        # construction depends on the unknown value.
                        pass
        required_parameters = parameters[: len(parameters) - len(function.args.defaults)]
        missing = [parameter for parameter in required_parameters if parameter not in env]
        if missing:
            raise UnsupportedProgram("Parser helper requires unresolved arguments.", details={"function": name, "missing": missing})
        self.call_stack.append(name)
        try:
            return self._execute_statements(path, function.body, env)
        finally:
            self.call_stack.pop()

    def _execute_statements(self, path: Path, statements: list[ast.stmt], env: dict[str, Any]) -> Any:
        for statement in statements:
            if isinstance(statement, ast.Assign) and len(statement.targets) == 1 and isinstance(statement.targets[0], ast.Name):
                value = self._eval_expr(path, statement.value, env)
                if value is not None:
                    env[statement.targets[0].id] = value
            elif isinstance(statement, ast.AnnAssign) and isinstance(statement.target, ast.Name) and statement.value is not None:
                value = self._eval_expr(path, statement.value, env)
                if value is not None:
                    env[statement.target.id] = value
            elif isinstance(statement, ast.Expr):
                self._eval_expr(path, statement.value, env)
            elif isinstance(statement, ast.Return):
                return self._eval_expr(path, statement.value, env) if statement.value is not None else None
            elif isinstance(statement, ast.Raise) and isinstance(statement.exc, ast.Call):
                # Common CLI main guard: raise SystemExit(main()). Evaluate only the inner
                # statically reachable call; no exception is executed during discovery.
                if isinstance(statement.exc.func, ast.Name) and statement.exc.func.id == "SystemExit" and len(statement.exc.args) == 1:
                    self._eval_expr(path, statement.exc.args[0], env)
            elif isinstance(statement, ast.If):
                decision = True if self._is_main_guard(statement.test) else self._condition_value(path, statement.test, env)
                if decision is True:
                    returned = self._execute_statements(path, statement.body, env)
                    if returned is not None:
                        return returned
                elif decision is False:
                    returned = self._execute_statements(path, statement.orelse, env)
                    if returned is not None:
                        return returned
                elif self._contains_parser_construction(statement):
                    raise UnsupportedProgram("Dynamic conditional parser construction is unsupported.", details={"file": str(path.relative_to(self.root)), "line": statement.lineno})
            elif isinstance(statement, ast.Try):
                # Parser construction commonly lives inside a try/except that handles
                # runtime command errors.  Static discovery evaluates the try body only;
                # no target code or exception handler is executed.
                returned = self._execute_statements(path, statement.body, env)
                if returned is not None:
                    return returned
            elif isinstance(statement, (ast.For, ast.While, ast.ListComp, ast.DictComp, ast.SetComp, ast.GeneratorExp)):
                if self._contains_parser_construction(statement):
                    raise UnsupportedProgram("Dynamic loop/comprehension parser construction is unsupported.", details={"file": str(path.relative_to(self.root)), "line": getattr(statement, "lineno", 0)})
            elif isinstance(statement, (ast.Import, ast.ImportFrom, ast.Pass)):
                continue
        return None

    def _eval_expr(self, path: Path, expression: ast.AST, env: dict[str, Any]) -> Any:
        if isinstance(expression, ast.Name):
            return env.get(expression.id)
        if not isinstance(expression, ast.Call):
            return None
        if self._is_argument_parser_constructor(expression.func):
            if self.root_ref is not None:
                raise UnsupportedProgram("PASS 06 requires one statically reachable root ArgumentParser.")
            kwargs = self._parser_keywords(path, expression, env)
            self.root_prog = kwargs.get("prog")
            self.root_description = kwargs.get("description")
            self.root_ref = _Ref("parser", "root-parser")
            self.evidence.append(f"ast:ArgumentParser:{path.relative_to(self.root)}:{expression.lineno}")
            return self.root_ref
        if isinstance(expression.func, ast.Attribute):
            owner = self._eval_expr(path, expression.func.value, env)
            method = expression.func.attr
            if isinstance(owner, _Ref):
                return self._method_call(path, owner, method, expression, env)
        name = self._call_name(expression.func)
        if name and name in self.functions:
            args = [self._eval_expr(path, arg, env) for arg in expression.args]
            kwargs = {keyword.arg: self._eval_expr(path, keyword.value, env) for keyword in expression.keywords if keyword.arg is not None}
            return self._call_function(name, args, kwargs)
        return None

    def _condition_value(self, path: Path, test: ast.AST, env: dict[str, Any]) -> bool | None:
        literal = self._literal_bool(test)
        if literal is not None:
            return literal
        if isinstance(test, ast.Compare) and len(test.ops) == 1 and len(test.comparators) == 1:
            try:
                left = self._static_value(path, test.left, env)
                right = self._static_value(path, test.comparators[0], env)
            except UnsupportedProgram:
                return None
            operator = test.ops[0]
            if isinstance(operator, ast.Is):
                return left is right
            if isinstance(operator, ast.IsNot):
                return left is not right
            if isinstance(operator, ast.Eq):
                return left == right
            if isinstance(operator, ast.NotEq):
                return left != right
        return None

    def _static_value(self, path: Path, node: ast.AST, env: dict[str, Any]) -> Any:
        if isinstance(node, ast.Name):
            if node.id in env:
                return env[node.id]
            raise UnsupportedProgram("Static value name is unresolved.", details={"name": node.id, "file": str(path.relative_to(self.root))})
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.List):
            return [self._static_value(path, item, env) for item in node.elts]
        if isinstance(node, ast.Tuple):
            return tuple(self._static_value(path, item, env) for item in node.elts)
        if isinstance(node, ast.Set):
            return set(self._static_value(path, item, env) for item in node.elts)
        if isinstance(node, ast.Dict):
            return {self._static_value(path, key, env): self._static_value(path, value, env) for key, value in zip(node.keys, node.values)}
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            value = self._static_value(path, node.operand, env)
            return -value if isinstance(node.op, ast.USub) else +value
        if isinstance(node, ast.BinOp):
            left = self._static_value(path, node.left, env)
            right = self._static_value(path, node.right, env)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Mod):
                return left % right
        if isinstance(node, ast.JoinedStr):
            parts: list[str] = []
            for item in node.values:
                if isinstance(item, ast.Constant) and isinstance(item.value, str):
                    parts.append(item.value)
                elif isinstance(item, ast.FormattedValue):
                    parts.append(str(self._static_value(path, item.value, env)))
                else:
                    raise UnsupportedProgram("Unsupported formatted string component.")
            return "".join(parts)
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in {"sorted", "list", "tuple", "set"} and len(node.args) == 1 and not node.keywords:
                value = self._static_value(path, node.args[0], env)
                return sorted(value) if node.func.id == "sorted" else {"list": list, "tuple": tuple, "set": set}[node.func.id](value)
            if isinstance(node.func, ast.Attribute) and not node.args and not node.keywords:
                owner = self._static_value(path, node.func.value, env)
                if node.func.attr == "keys" and isinstance(owner, dict):
                    return list(owner.keys())
                if node.func.attr == "lower" and isinstance(owner, str):
                    return owner.lower()
                if node.func.attr == "upper" and isinstance(owner, str):
                    return owner.upper()
        try:
            return ast.literal_eval(node)
        except (ValueError, TypeError) as exc:
            raise UnsupportedProgram("Expression is not bounded static data.", details={"file": str(path.relative_to(self.root)), "line": getattr(node, "lineno", 0)}) from exc

    @staticmethod
    def _value_node(value: Any) -> ast.AST:
        return ast.parse(repr(value), mode="eval").body

    def _parser_keywords(self, path: Path, call: ast.Call, env: dict[str, Any]) -> dict[str, Any]:
        if call.args:
            raise UnsupportedProgram("ArgumentParser positional constructor arguments are unsupported.")
        allowed = {"prog", "description", "epilog", "formatter_class", "add_help", "allow_abbrev", "usage"}
        unknown = sorted(keyword.arg for keyword in call.keywords if keyword.arg not in allowed)
        if unknown:
            raise UnsupportedProgram("Unsupported ArgumentParser keywords in PASS 08.", details={"keywords": unknown})
        values: dict[str, Any] = {}
        for keyword in call.keywords:
            if keyword.arg is None:
                raise UnsupportedProgram("ArgumentParser **kwargs are unsupported.")
            if keyword.arg == "formatter_class":
                self.evidence.append(f"ast:formatter_class_accepted:{path.relative_to(self.root)}:{call.lineno}")
                continue
            try:
                value = self._static_value(path, keyword.value, env)
            except UnsupportedProgram:
                if keyword.arg in {"prog", "description", "epilog", "usage"}:
                    self.evidence.append(f"ast:dynamic_cosmetic_parser_text_omitted:{path.relative_to(self.root)}:{call.lineno}:{keyword.arg}")
                    continue
                raise
            if keyword.arg in {"prog", "description", "epilog", "usage"} and value is not None and not isinstance(value, str):
                raise UnsupportedProgram(f"ArgumentParser.{keyword.arg} must resolve to text.")
            if keyword.arg in {"add_help", "allow_abbrev"} and not isinstance(value, bool):
                raise UnsupportedProgram(f"ArgumentParser.{keyword.arg} must resolve to a boolean.")
            values[keyword.arg] = value
        return values

    def _prepare_argument_call(self, path: Path, call: ast.Call, env: dict[str, Any]) -> ast.Call | None:
        action_node = next((keyword.value for keyword in call.keywords if keyword.arg == "action"), None)
        action = "store"
        if action_node is not None:
            try:
                action = self._static_value(path, action_node, env)
            except UnsupportedProgram:
                raise UnsupportedProgram("add_argument action must resolve to a bounded literal string.")
        if action == "version":
            self.evidence.append(f"ast:version_action_omitted_from_user_controls:{path.relative_to(self.root)}:{call.lineno}")
            return None
        prepared = copy.deepcopy(call)
        prepared.args = [self._value_node(self._static_value(path, item, env)) for item in call.args]
        keywords: list[ast.keyword] = []
        for keyword in call.keywords:
            if keyword.arg is None:
                raise UnsupportedProgram("add_argument **kwargs are unsupported.")
            if keyword.arg == "version":
                continue
            if keyword.arg == "type":
                value = keyword.value
                if isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute) and value.func.attr == "FileType":
                    keywords.append(ast.keyword(arg="type", value=ast.Name(id="Path", ctx=ast.Load())))
                    self.evidence.append(f"ast:argparse_FileType_mapped_to_path:{path.relative_to(self.root)}:{call.lineno}")
                else:
                    keywords.append(copy.deepcopy(keyword))
                continue
            try:
                value = self._static_value(path, keyword.value, env)
            except UnsupportedProgram:
                if keyword.arg == "default":
                    self.evidence.append(f"ast:runtime_default_preserved_by_omission:{path.relative_to(self.root)}:{call.lineno}")
                    continue
                if keyword.arg == "help":
                    value = ""
                    self.evidence.append(f"ast:dynamic_help_omitted:{path.relative_to(self.root)}:{call.lineno}")
                else:
                    raise UnsupportedProgram(
                        f"add_argument.{keyword.arg} must resolve to bounded static data.",
                        details={"file": str(path.relative_to(self.root)), "line": call.lineno},
                    )
            keywords.append(ast.keyword(arg=keyword.arg, value=self._value_node(value)))
        prepared.keywords = keywords
        ast.copy_location(prepared, call)
        ast.fix_missing_locations(prepared)
        return prepared

    def _method_call(self, path: Path, owner: _Ref, method: str, call: ast.Call, env: dict[str, Any]) -> Any:
        if method == "add_subparsers" and owner.kind == "parser":
            if self.subparsers_created:
                raise UnsupportedProgram("Only one subparser collection is supported.")
            kwargs = self._literal_keywords(path, call, allow_type=False)
            unknown = sorted(set(kwargs) - {"dest", "required", "title", "description", "metavar", "help"})
            if call.args or unknown:
                raise UnsupportedProgram("Unsupported add_subparsers shape.", details={"keywords": unknown})
            self.subparsers_created = True
            return _Ref("subparsers", f"subparsers-{call.lineno}")
        if method == "add_parser" and owner.kind == "subparsers":
            if len(call.args) != 1:
                raise UnsupportedProgram("add_parser requires one literal command name.")
            command = self._literal(call.args[0], "subcommand name")
            kwargs = self._literal_keywords(path, call, allow_type=False)
            unknown = sorted(set(kwargs) - {"help", "description", "aliases"})
            if unknown or not isinstance(command, str) or not command:
                raise UnsupportedProgram("Unsupported add_parser shape.", details={"keywords": unknown})
            aliases = kwargs.get("aliases", [])
            if aliases not in (None, []) and (not isinstance(aliases, list) or not all(isinstance(item, str) for item in aliases)):
                raise UnsupportedProgram("Subcommand aliases must be a literal string list.")
            operation_id = safe_slug(command)
            if operation_id in self.operations:
                raise UnsupportedProgram("Duplicate subcommand is unsupported.", details={"command": command})
            self.operations[operation_id] = _OperationState(
                operation_id=operation_id,
                display_name=command,
                description=str(kwargs.get("description") or kwargs.get("help") or f"Run {command}."),
                command_path=(command,),
            )
            self.evidence.append(f"ast:add_parser:{path.relative_to(self.root)}:{call.lineno}:{command}")
            return _Ref("operation", f"operation-{operation_id}-{call.lineno}", operation_id)
        if method == "add_subparsers" and owner.kind == "operation":
            raise UnsupportedProgram("Nested subcommands are not supported in PASS 06.")
        if method == "add_argument_group" and owner.kind in {"parser", "operation"}:
            operation = self._operation(owner)
            title, description = self._group_arguments(path, call)
            group_id = f"section-{safe_slug(title)}-{call.lineno}"
            record = ArgumentGroupSpec(group_id, f"group-{call.lineno}", title, description, call.lineno)
            operation.argument_groups.append(record)
            return _Ref("argument_group", record.variable, operation.operation_id)
        if method == "add_mutually_exclusive_group" and owner.kind in {"parser", "operation", "argument_group"}:
            operation = self._operation(owner)
            kwargs = self._literal_keywords(path, call, allow_type=False)
            if call.args or sorted(set(kwargs) - {"required"}):
                raise UnsupportedProgram("Unsupported mutually exclusive group shape.")
            required = kwargs.get("required", False)
            if not isinstance(required, bool):
                raise UnsupportedProgram("Mutex required must be a literal boolean.")
            section_id = "general"
            if owner.kind == "argument_group":
                matching = next((group for group in operation.argument_groups if group.variable == owner.key), None)
                if matching is None:
                    raise UnsupportedProgram("Argument-group ownership could not be resolved.")
                section_id = matching.group_id
            key = f"mutex-{operation.operation_id}-{call.lineno}"
            operation.mutex_groups[key] = _MutexRecord(key, key, required, section_id, call.lineno)
            return _Ref("mutex", key, operation.operation_id)
        if method == "add_argument" and owner.kind in {"parser", "operation", "argument_group", "mutex"}:
            operation = self._operation(owner)
            helper = self.helpers[path]
            helper.argument_groups = {
                group.variable: _ArgumentGroupRecord(group.variable, group.group_id, group.title, group.description, group.line)
                for group in operation.argument_groups
            }
            helper.mutex_groups = operation.mutex_groups
            owner_key = owner.key
            if owner.kind == "parser":
                owner_key = "root-parser"
                helper.parser_records[owner_key] = object()  # membership is all _extract_argument requires
            elif owner.kind == "operation":
                owner_key = owner.key
                helper.parser_records[owner_key] = object()
            prepared = self._prepare_argument_call(path, call, env)
            if prepared is None:
                return None
            argument = helper._extract_argument(prepared, owner_key)
            argument = replace(argument, evidence=argument.evidence + [f"project_file:{path.relative_to(self.root)}"])
            operation.arguments.append(argument)
            if owner.kind == "mutex":
                operation.mutex_groups[owner.key].member_names.append(argument.name)
            return None
        if method == "set_defaults" and owner.kind == "operation":
            for keyword in call.keywords:
                if keyword.arg == "func" and isinstance(keyword.value, ast.Name):
                    self.operations[owner.operation_id].handler = keyword.value.id
                elif keyword.arg is None:
                    raise UnsupportedProgram("set_defaults **kwargs is unsupported.")
            return None
        if method == "parse_args" and owner.kind == "parser":
            if len(call.args) > 1 or any(keyword.arg not in {"args", "namespace"} for keyword in call.keywords):
                raise UnsupportedProgram("parse_args explicit argv must use one bounded positional value or args=.")
            self.parse_args_observed = True
            self.evidence.append(f"ast:parse_args:{path.relative_to(self.root)}:{call.lineno}")
            return _Ref("namespace", f"namespace-{call.lineno}")
        return None

    def _operation(self, owner: _Ref) -> _OperationState:
        if owner.kind == "parser":
            if self.subparsers_created:
                raise UnsupportedProgram("Root parser arguments must be declared before subcommands and are unsupported with subcommands in PASS 06.")
            state = self.operations.get("root")
            if state is None:
                state = _OperationState("root", self.root_prog or "Run", self.root_description or "Run the discovered command.", ())
                self.operations["root"] = state
            return state
        return self.operations[owner.operation_id]

    def _group_arguments(self, path: Path, call: ast.Call) -> tuple[str, str | None]:
        kwargs = self._literal_keywords(path, call, allow_type=False)
        if len(call.args) > 2 or sorted(set(kwargs) - {"title", "description"}):
            raise UnsupportedProgram("Unsupported add_argument_group shape.")
        title = self._literal(call.args[0], "group title") if call.args else kwargs.get("title")
        description = self._literal(call.args[1], "group description") if len(call.args) == 2 else kwargs.get("description")
        if not isinstance(title, str) or not title or (description is not None and not isinstance(description, str)):
            raise UnsupportedProgram("Argument-group title/description must be literal strings.")
        return title, description

    def _literal_keywords(self, path: Path, call: ast.Call, *, allow_type: bool) -> dict[str, Any]:
        helper = self.helpers[path]
        return helper._literal_keywords(call, context="project_argparse", allow_type_expression=allow_type)

    @staticmethod
    def _literal(node: ast.AST, label: str) -> Any:
        try:
            return ast.literal_eval(node)
        except (ValueError, TypeError) as exc:
            raise UnsupportedProgram(f"{label} must be literal.") from exc

    @staticmethod
    def _call_name(function: ast.AST) -> str | None:
        if isinstance(function, ast.Name):
            return function.id
        return None

    @staticmethod
    def _is_argument_parser_constructor(function: ast.AST) -> bool:
        return (
            isinstance(function, ast.Attribute) and function.attr == "ArgumentParser"
        ) or (isinstance(function, ast.Name) and function.id == "ArgumentParser")

    @staticmethod
    def _is_main_guard(test: ast.AST) -> bool:
        return (
            isinstance(test, ast.Compare)
            and isinstance(test.left, ast.Name)
            and test.left.id == "__name__"
            and len(test.ops) == 1
            and isinstance(test.ops[0], ast.Eq)
            and len(test.comparators) == 1
            and isinstance(test.comparators[0], ast.Constant)
            and test.comparators[0].value == "__main__"
        )

    @staticmethod
    def _literal_bool(test: ast.AST) -> bool | None:
        if isinstance(test, ast.Constant) and isinstance(test.value, bool):
            return test.value
        return None

    @staticmethod
    def _contains_parser_construction(node: ast.AST) -> bool:
        methods = {"ArgumentParser", "add_parser", "add_subparsers", "add_argument", "add_argument_group", "add_mutually_exclusive_group"}
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                function = child.func
                if isinstance(function, ast.Name) and function.id in methods:
                    return True
                if isinstance(function, ast.Attribute) and function.attr in methods:
                    return True
        return False


def extract_project_argparse(root: Path, identity: dict[str, Any]) -> ProjectParserSpec:
    return _Interpreter(root.resolve(), identity).run()
