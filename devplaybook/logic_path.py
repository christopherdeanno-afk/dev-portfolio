"""First-hop architecture inspection and validation subsystem."""

from __future__ import annotations

import argparse
import ast
from collections import defaultdict, deque
from dataclasses import asdict, dataclass
import inspect
import importlib
import json
from pathlib import Path
import re
import sys
import traceback
from typing import Any, Iterable

from config.settings import (
    ArchitectureConfig,
    PROJECT_ROOT,
    inspect_architecture_config,
    load_architecture_config,
)
from core.contracts import (
    ContractMethod,
    ContractSignatureError,
    get_contract_methods,
    get_contract_names,
    validate_static_contract_entry,
)
from core.lifecycle_plan import SHUTDOWN_SEQUENCE
from core.lifecycle_plan import startup_sequence as configured_startup_sequence
from expansion.registry import BayDefinition, get_bays


VALID_STATUSES = {
    "ACTIVE",
    "AVAILABLE",
    "RESERVE",
    "UNASSIGNED",
    "DISABLED",
    "STRAINED",
    "REPLACED",
    "FAILED_VALIDATION",
    "MISSING",
    "UNKNOWN",
}
ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")

EXIT_GENERIC_FAILURE = 1
EXIT_VALIDATION_FAILURE = 2
EXIT_MISSING_COMPONENT = 3
EXIT_INVALID_ROUTING = 4
EXIT_DEPENDENCY_CYCLE = 5
EXIT_CONTRACT_VIOLATION = 6


class LogicPathError(RuntimeError):
    """Base error for logic-path failures."""


class ArchitectureValidationError(LogicPathError):
    """Raised when architecture validation fails."""


class MissingComponentError(ArchitectureValidationError):
    """Raised when a declared component cannot be found."""


class ContractViolationError(ArchitectureValidationError):
    """Raised when a component does not satisfy its declared contract."""


class DependencyCycleError(ArchitectureValidationError):
    """Raised when the dependency graph contains a prohibited cycle."""


class RoutingConflictError(ArchitectureValidationError):
    """Raised when configured routing contradicts architecture metadata."""


class ReplacementError(ArchitectureValidationError):
    """Raised when replacement relationships are invalid."""


class StrainerConflictError(ArchitectureValidationError):
    """Raised when strainer declarations contradict active routing."""


class MetadataError(ArchitectureValidationError):
    """Raised when component metadata is malformed."""


@dataclass(frozen=True)
class Component:
    id: str
    display_name: str
    role: str
    status: str
    module_import: str
    file_path: str
    entry_points: tuple[str, ...] = ()
    depends_on: tuple[str, ...] = ()
    calls: tuple[str, ...] = ()
    resolves: tuple[str, ...] = ()
    replaces: str | None = None
    replaced_by: str | None = None
    config_keys: tuple[str, ...] = ()
    contract: str | None = None
    optional: bool = False
    editable: bool = True
    expansion_slot: str | None = None
    gui_route: str | None = None
    notes: str = ""
    allow_orphan: bool = False
    process_root: bool = False

    def absolute_path(self, root: Path = PROJECT_ROOT) -> Path:
        return (root / self.file_path).resolve()

    def as_public_dict(
        self,
        root: Path = PROJECT_ROOT,
        *,
        effective_status: str | None = None,
    ) -> dict[str, Any]:
        data = asdict(self)
        runtime_status = effective_status or self.status
        data["component_id"] = self.id
        data["canonical_path"] = str(self.absolute_path(root))
        data["path"] = data["canonical_path"]
        data["declared_status"] = self.status
        data["status"] = runtime_status
        data["strained"] = runtime_status == "STRAINED"
        data["active"] = runtime_status == "ACTIVE"
        return data


@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    edge_type: str

    def as_dict(self) -> dict[str, str]:
        return {"source": self.source, "target": self.target, "type": self.edge_type}


class ArchitectureRegistry:
    """Authoritative registry of declared application architecture."""

    def __init__(
        self,
        components: Iterable[Component] | None = None,
        *,
        root: Path = PROJECT_ROOT,
        config: ArchitectureConfig | None = None,
    ) -> None:
        self.root = root.resolve()
        self.config = config or load_architecture_config()
        self.components: dict[str, Component] = {}
        for component in components or declared_components(self.config):
            if component.id in self.components:
                raise MetadataError(f'duplicate component ID "{component.id}"')
            self.components[component.id] = component

    def get(self, component_id: str) -> Component:
        try:
            return self.components[component_id]
        except KeyError as exc:
            raise MissingComponentError(f'component "{component_id}" is not registered') from exc

    def editable_components(self) -> list[Component]:
        return sorted(
            (component for component in self.components.values() if component.editable),
            key=lambda component: component.id,
        )

    def effective_status(self, component: Component | str) -> str:
        current = self.get(component) if isinstance(component, str) else component
        config = self.config
        if current.id in config.strained_modules:
            return "STRAINED"
        if current.role == "gui":
            if current.id in config.disabled_guis:
                return "DISABLED"
            if current.id == config.active_gui:
                return "ACTIVE"
        if current.role == "database" and current.id == config.active_database_provider:
            return "ACTIVE"
        if current.expansion_slot and current.id in config.active_expansions:
            return "ACTIVE"
        return current.status

    def public_component(self, component: Component) -> dict[str, Any]:
        return component.as_public_dict(
            self.root,
            effective_status=self.effective_status(component),
        )

    def statuses(self, role: str | None = None) -> list[Component]:
        values = self.components.values()
        if role is not None:
            values = [component for component in values if component.role == role]
        return sorted(values, key=lambda component: component.id)


class LogicPathValidator:
    """Layered architecture validator."""

    def __init__(self, registry: ArchitectureRegistry) -> None:
        self.registry = registry

    def validate(self) -> bool:
        self._validate_metadata()
        self._validate_existence()
        self._validate_references()
        self._validate_imports_and_contracts()
        self._validate_declared_sequences()
        self._validate_routing()
        self._validate_replacements()
        self._validate_dependency_cycles()
        self._validate_orphans()
        return True

    def _validate_metadata(self) -> None:
        known_contracts = set(get_contract_names())
        for component in self.registry.components.values():
            if not ID_PATTERN.match(component.id):
                raise MetadataError(f'invalid component ID "{component.id}"')
            if component.status not in VALID_STATUSES:
                raise MetadataError(
                    f'component "{component.id}" has unknown status "{component.status}"'
                )
            if not component.module_import:
                raise MetadataError(f'component "{component.id}" must declare module_import')
            if not component.file_path:
                raise MetadataError(f'component "{component.id}" must declare file_path')
            if component.contract and component.contract not in known_contracts:
                raise ContractViolationError(
                    f'component "{component.id}" references unknown contract '
                    f'"{component.contract}"'
                )
            if component.process_root and not component.entry_points:
                raise MetadataError(
                    f'process root "{component.id}" must declare an entry point'
                )
            if component.process_root and component.allow_orphan:
                raise MetadataError(
                    f'process root "{component.id}" cannot also use allow_orphan'
                )

    def _validate_existence(self) -> None:
        for component in self.registry.components.values():
            path = component.absolute_path(self.registry.root)
            if self.registry.root != path and self.registry.root not in path.parents:
                raise MissingComponentError(
                    f'component "{component.id}" resolves outside project root: {path}'
                )
            if not path.exists():
                raise MissingComponentError(
                    f'component "{component.id}" file does not exist: {path}'
                )
            if not path.is_file():
                raise MissingComponentError(
                    f'component "{component.id}" path is not a regular file: {path}'
                )
            self._validate_module_import_matches_file(component, path)

    def _validate_module_import_matches_file(self, component: Component, path: Path) -> None:
        module_path = Path(*component.module_import.split("."))
        if path.name == "__init__.py":
            expected_path = (self.registry.root / module_path / "__init__.py").resolve()
        else:
            expected_path = (self.registry.root / module_path).with_suffix(".py").resolve()
        if expected_path != path:
            raise MetadataError(
                f'component "{component.id}" module_import "{component.module_import}" '
                f"maps to {expected_path}, but file_path declares {path}"
            )

    def _validate_references(self) -> None:
        known = set(self.registry.components)
        for component in self.registry.components.values():
            for field_name, values in (
                ("depends_on", component.depends_on),
                ("calls", component.calls),
                ("resolves", component.resolves),
            ):
                for target in values:
                    if target not in known:
                        raise MissingComponentError(
                            f'component "{component.id}" {field_name} references '
                            f'unknown component "{target}"'
                        )
                    if target == component.id:
                        raise ArchitectureValidationError(
                            f'component "{component.id}" has a self-reference in {field_name}'
                        )
            for field_name, target in (
                ("replaces", component.replaces),
                ("replaced_by", component.replaced_by),
            ):
                if target is not None and target not in known:
                    raise MissingComponentError(
                        f'component "{component.id}" {field_name} unknown component "{target}"'
                    )
            for target in component.resolves:
                resolved = self.registry.get(target)
                if resolved.expansion_slot is None or resolved.status == "UNASSIGNED":
                    raise MetadataError(
                        f'component "{component.id}" resolves target "{target}" '
                        "that is not an assigned expansion component"
                    )

    def _validate_imports_and_contracts(self) -> None:
        for component in self.registry.components.values():
            if self.registry.effective_status(component) == "STRAINED":
                self._validate_static_component(component)
                continue
            try:
                module = importlib.import_module(component.module_import)
            except Exception as exc:
                raise MissingComponentError(
                    f'component "{component.id}" cannot import module '
                    f'"{component.module_import}"'
                ) from exc
            for entry_point in component.entry_points:
                candidate = _resolve_attribute(module, entry_point)
                if not callable(candidate):
                    raise ContractViolationError(
                        f'component "{component.id}" entry point '
                        f'"{entry_point}" is not callable'
                    )
            if component.contract:
                declared = set(component.entry_points)
                for method in get_contract_methods(component.contract):
                    if method.name not in declared:
                        raise ContractViolationError(
                            f'component "{component.id}" contract '
                            f'"{component.contract}" requires entry point '
                            f'"{method.name}", but metadata does not declare it'
                        )
                    candidate = _resolve_attribute(module, method.name)
                    self._validate_contract_candidate_kind(
                        component,
                        method,
                        candidate,
                    )
                    self._validate_contract_signature(component, method, candidate)

    def _validate_static_component(self, component: Component) -> None:
        """Validate quarantined source without importing or executing it."""
        path = component.absolute_path(self.registry.root)
        try:
            source = path.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=str(path))
        except (OSError, SyntaxError, UnicodeError) as exc:
            raise ContractViolationError(
                f'component "{component.id}" failed static source inspection'
            ) from exc

        definitions = {
            node.name: node
            for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        }
        for entry_point in component.entry_points:
            if "." in entry_point:
                raise ContractViolationError(
                    f'strained component "{component.id}" cannot statically validate '
                    f'dotted entry point "{entry_point}"'
                )
            if entry_point not in definitions:
                raise ContractViolationError(
                    f'component "{component.id}" is missing static entry point '
                    f'"{entry_point}"'
                )

        if component.contract:
            declared = set(component.entry_points)
            for method in get_contract_methods(component.contract):
                if method.name not in declared:
                    raise ContractViolationError(
                        f'component "{component.id}" contract "{component.contract}" '
                        f'requires undeclared entry point "{method.name}"'
                    )
                node = definitions[method.name]
                try:
                    validate_static_contract_entry(method, node)
                except ContractSignatureError as exc:
                    raise ContractViolationError(
                        f'component "{component.id}" contract "{component.contract}" '
                        f"signature violation: {exc}"
                    ) from exc

    def _validate_contract_signature(
        self,
        component: Component,
        method: ContractMethod,
        candidate: object,
    ) -> None:
        if inspect.iscoroutinefunction(candidate) and not method.allow_async:
            raise ContractViolationError(
                f'component "{component.id}" contract method "{method.name}" '
                "must be synchronous"
            )
        signature = inspect.signature(candidate)
        positional = [
            parameter
            for parameter in signature.parameters.values()
            if parameter.kind
            in (parameter.POSITIONAL_ONLY, parameter.POSITIONAL_OR_KEYWORD)
        ]
        has_varargs = any(
            parameter.kind == parameter.VAR_POSITIONAL
            for parameter in signature.parameters.values()
        )
        has_varkwargs = any(
            parameter.kind == parameter.VAR_KEYWORD
            for parameter in signature.parameters.values()
        )
        if has_varargs and not method.allow_varargs:
            raise ContractViolationError(
                f'component "{component.id}" contract method "{method.name}" '
                "must not use *args"
            )
        if has_varkwargs and not method.allow_varkwargs:
            raise ContractViolationError(
                f'component "{component.id}" contract method "{method.name}" '
                "must not use **kwargs"
            )
        required = [
            parameter
            for parameter in positional
            if parameter.default is parameter.empty
        ]
        required_keyword_only = [
            parameter.name
            for parameter in signature.parameters.values()
            if parameter.kind == parameter.KEYWORD_ONLY
            and parameter.default is parameter.empty
        ]
        if tuple(required_keyword_only) != method.required_keyword_only:
            expected = ", ".join(method.required_keyword_only) or "none"
            observed = ", ".join(required_keyword_only) or "none"
            raise ContractViolationError(
                f'component "{component.id}" contract method "{method.name}" '
                "required keyword-only arguments do not match; "
                f"expected [{expected}], found [{observed}]"
            )
        if len(required) > method.min_positional:
            raise ContractViolationError(
                f'component "{component.id}" contract method "{method.name}" '
                f"requires {len(required)} positional argument(s), expected at most "
                f"{method.min_positional}"
            )
        if method.max_positional is not None and len(positional) > method.max_positional:
            raise ContractViolationError(
                f'component "{component.id}" contract method "{method.name}" '
                f"accepts {len(positional)} positional argument(s), expected at most "
                f"{method.max_positional}"
            )
        if len(positional) < method.min_positional and not has_varargs:
            raise ContractViolationError(
                f'component "{component.id}" contract method "{method.name}" '
                f"accepts {len(positional)} positional argument(s), expected at least "
                f"{method.min_positional}"
            )

    def _validate_contract_candidate_kind(
        self,
        component: Component,
        method: ContractMethod,
        candidate: object,
    ) -> None:
        if method.kind == "function" and not inspect.isfunction(candidate):
            expected = "a function"
        elif method.kind == "class" and not inspect.isclass(candidate):
            expected = "a class"
        elif method.kind == "callable" and not callable(candidate):
            expected = "callable"
        else:
            return
        raise ContractViolationError(
            f'component "{component.id}" contract entry "{method.name}" '
            f"must be {expected}"
        )

    def _validate_routing(self) -> None:
        config = self.registry.config
        strained = set(config.strained_modules)
        known = set(self.registry.components)
        unknown_strained = strained.difference(known)
        if unknown_strained:
            raise MissingComponentError(
                "strainer config references unknown component(s): "
                + ", ".join(sorted(unknown_strained))
            )
        for component in self.registry.components.values():
            if component.status == "ACTIVE" and component.id in strained:
                raise StrainerConflictError(
                    f'component "{component.id}" is ACTIVE but listed in the strainer'
                )
            if component.status == "STRAINED" and component.id not in strained:
                raise StrainerConflictError(
                    f'component "{component.id}" is STRAINED but missing from strainer config'
                )

        for disabled_gui in config.disabled_guis:
            disabled = self.registry.get(disabled_gui)
            if disabled.role != "gui":
                raise RoutingConflictError(
                    f'disabled GUI "{disabled_gui}" is not a GUI component'
                )
        selected_gui = self.registry.get(config.active_gui)
        if selected_gui.role != "gui":
            raise RoutingConflictError(
                f'config active_gui "{config.active_gui}" is not a GUI component'
            )
        if selected_gui.status not in {"ACTIVE", "AVAILABLE"}:
            raise RoutingConflictError(
                f'config active_gui "{config.active_gui}" has declared status '
                f"{selected_gui.status}; only installed GUI routes may be selected"
            )
        if config.active_gui in config.disabled_guis:
            raise RoutingConflictError(f'active GUI "{config.active_gui}" is disabled')
        if config.active_gui in strained:
            raise StrainerConflictError(f'active GUI "{config.active_gui}" is strained')
        if (
            selected_gui.expansion_slot
            and selected_gui.id not in config.active_expansions
        ):
            raise RoutingConflictError(
                f'assigned active GUI "{selected_gui.id}" must also be listed '
                "in active_expansions"
            )

        if config.active_database_provider is not None:
            provider = self.registry.get(config.active_database_provider)
            if provider.role != "database":
                raise RoutingConflictError(
                    f'active database provider "{provider.id}" is not a database component'
                )
            if provider.status not in {"ACTIVE", "AVAILABLE"}:
                raise RoutingConflictError(
                    f'active database provider "{provider.id}" has declared status '
                    f"{provider.status}; provider is not selectable"
                )
            if provider.id in strained:
                raise StrainerConflictError(
                    f'active database provider "{provider.id}" is strained'
                )
            if provider.expansion_slot and provider.id not in config.active_expansions:
                raise RoutingConflictError(
                    f'active database provider "{provider.id}" must also be listed '
                    "in active_expansions"
                )

        for expansion_id in config.active_expansions:
            expansion = self.registry.get(expansion_id)
            if expansion.expansion_slot is None:
                raise RoutingConflictError(
                    f'active expansion "{expansion_id}" has no expansion slot'
                )
            if expansion.status not in {"ACTIVE", "AVAILABLE"}:
                raise RoutingConflictError(
                    f'active expansion "{expansion_id}" has declared status '
                    f"{expansion.status}; expansion is not assigned"
                )
            if expansion_id in strained:
                raise StrainerConflictError(
                    f'active expansion "{expansion_id}" is strained'
                )
        if config.application_configured:
            component_id = config.application_entry_component
            entry_point = config.application_entry_point
            smoke_test = config.application_smoke_test_entry_point
            if component_id is None or entry_point is None or smoke_test is None:
                raise RoutingConflictError(
                    "configured application entry declaration is incomplete"
                )
            entry_component = self.registry.get(component_id)
            if (
                entry_component.expansion_slot is None
                or entry_component.status == "UNASSIGNED"
            ):
                raise RoutingConflictError(
                    f'application entry component "{component_id}" is not assigned '
                    "to an expansion bay"
                )
            if component_id not in config.active_expansions:
                raise RoutingConflictError(
                    f'application entry component "{component_id}" is not active'
                )
            for declared_entry in (entry_point, smoke_test):
                if declared_entry not in entry_component.entry_points:
                    raise ContractViolationError(
                        f'application entry component "{component_id}" does not declare '
                        f'profile entry point "{declared_entry}"'
                    )
            launcher = self.registry.get("application_launcher")
            if launcher.resolves != (component_id,):
                raise RoutingConflictError(
                    "application launcher resolution metadata does not match profile entry component"
                )

    def _validate_declared_sequences(self) -> None:
        known = set(self.registry.components)
        for sequence_name, sequence in (
            (
                "STARTUP_SEQUENCE",
                configured_startup_sequence(self.registry.config.active_gui),
            ),
            ("SHUTDOWN_SEQUENCE", SHUTDOWN_SEQUENCE),
        ):
            unknown = [component_id for component_id in sequence if component_id not in known]
            if unknown:
                raise MissingComponentError(
                    f"{sequence_name} references unknown component(s): "
                    + ", ".join(unknown)
                )

    def _validate_replacements(self) -> None:
        for component in self.registry.components.values():
            if component.replaces:
                target = self.registry.get(component.replaces)
                target_status = self.registry.effective_status(target)
                if target_status not in {"STRAINED", "REPLACED", "DISABLED"}:
                    raise ReplacementError(
                        f'component "{component.id}" replaces "{target.id}", '
                        f"but target effective status is {target_status}"
                    )
                if target.replaced_by != component.id:
                    raise ReplacementError(
                        f'replacement mismatch: "{component.id}" replaces "{target.id}" '
                        f'but target replaced_by is "{target.replaced_by}"'
                    )
            if component.replaced_by:
                replacement = self.registry.get(component.replaced_by)
                if replacement.replaces != component.id:
                    raise ReplacementError(
                        f'replacement mismatch: "{component.id}" replaced_by '
                        f'"{replacement.id}" but replacement.replaces is '
                        f'"{replacement.replaces}"'
                    )

        for component in self.registry.components.values():
            seen = set()
            current = component
            while current.replaced_by:
                if current.id in seen:
                    raise ReplacementError(
                        f'replacement loop detected at "{current.id}"'
                    )
                seen.add(current.id)
                current = self.registry.get(current.replaced_by)

    def _validate_dependency_cycles(self) -> None:
        graph = {
            component.id: list(component.depends_on)
            for component in self.registry.components.values()
        }
        visited: set[str] = set()
        visiting: list[str] = []

        def visit(node: str) -> None:
            if node in visiting:
                cycle = visiting[visiting.index(node) :] + [node]
                raise DependencyCycleError(
                    "dependency cycle detected: " + " -> ".join(cycle)
                )
            if node in visited:
                return
            visiting.append(node)
            for target in graph[node]:
                visit(target)
            visiting.pop()
            visited.add(node)

        for node in graph:
            visit(node)

    def _validate_orphans(self) -> None:
        graph = ArchitectureGraph.from_registry(self.registry)
        process_roots = tuple(
            component.id
            for component in self.registry.components.values()
            if component.process_root
        )
        if not process_roots:
            raise MetadataError("architecture must declare at least one process root")
        reachable: set[str] = set()
        for process_root in process_roots:
            reachable.update(
                graph.reachable_from(
                    process_root,
                    edge_types={
                        "CALLS",
                        "INITIALIZES",
                        "ROUTES_TO",
                        "DEPENDS_ON",
                        "RESOLVES",
                    },
                )
            )
        ignored_statuses = {"AVAILABLE", "RESERVE", "UNASSIGNED", "STRAINED", "DISABLED", "REPLACED"}
        for component in self.registry.components.values():
            if component.id in reachable:
                continue
            if (
                self.registry.effective_status(component) in ignored_statuses
                or component.optional
                or component.allow_orphan
            ):
                continue
            raise ArchitectureValidationError(
                f'orphan component detected: "{component.id}" has no inbound path '
                "from any process root (" + ", ".join(process_roots) + ")"
            )


GRAPH_SCOPES: dict[str, frozenset[str]] = {
    "runtime": frozenset({"INITIALIZES", "CALLS", "ROUTES_TO", "RESOLVES"}),
    "dependency": frozenset({"DEPENDS_ON"}),
    "resolution": frozenset({"RESOLVES", "GUARDS"}),
    "lifecycle": frozenset({"INITIALIZES", "SHUTS_DOWN"}),
    "configuration": frozenset({"CONFIGURES", "BLOCKS", "REPLACES"}),
    "all": frozenset(
        {
            "INITIALIZES",
            "SHUTS_DOWN",
            "DEPENDS_ON",
            "CALLS",
            "ROUTES_TO",
            "REPLACES",
            "CONFIGURES",
            "BLOCKS",
            "RESOLVES",
            "GUARDS",
        }
    ),
}


class ArchitectureGraph:
    """Typed architecture graph built from one registry."""

    def __init__(self, registry: ArchitectureRegistry, edges: Iterable[Edge]) -> None:
        self.registry = registry
        self.edges = list(edges)
        self.outgoing: dict[str, list[Edge]] = defaultdict(list)
        self.incoming: dict[str, list[Edge]] = defaultdict(list)
        for edge in self.edges:
            self.outgoing[edge.source].append(edge)
            self.incoming[edge.target].append(edge)

    @classmethod
    def from_registry(cls, registry: ArchitectureRegistry) -> "ArchitectureGraph":
        edges: list[Edge] = []
        seen: set[tuple[str, str, str]] = set()

        def add(source: str, target: str, edge_type: str) -> None:
            key = (source, target, edge_type)
            if source in registry.components and target in registry.components and key not in seen:
                edges.append(Edge(source, target, edge_type))
                seen.add(key)

        startup = configured_startup_sequence(registry.config.active_gui)
        for source, target in zip(startup, startup[1:]):
            add(source, target, "INITIALIZES")
        for source, target in zip(SHUTDOWN_SEQUENCE, SHUTDOWN_SEQUENCE[1:]):
            add(source, target, "SHUTS_DOWN")

        for component in registry.components.values():
            for target in component.depends_on:
                add(component.id, target, "DEPENDS_ON")
            for target in component.calls:
                add(component.id, target, "CALLS")
            for target in component.resolves:
                add(component.id, target, "RESOLVES")
            if component.replaces:
                add(component.id, component.replaces, "REPLACES")
            if registry.effective_status(component) == "STRAINED":
                add("strainer", component.id, "BLOCKS")
            if component.role == "gui":
                add("gui_interface", component.id, "ROUTES_TO")

        config = registry.config
        add("config", config.active_gui, "CONFIGURES")
        if config.active_database_provider is not None:
            add("config", config.active_database_provider, "CONFIGURES")
            add("database_service", config.active_database_provider, "ROUTES_TO")
        for expansion_id in config.active_expansions:
            add("config", expansion_id, "CONFIGURES")
        for component in registry.components.values():
            if component.expansion_slot and component.status != "UNASSIGNED":
                add("expansion_runtime", component.id, "RESOLVES")
                add("strainer", component.id, "GUARDS")

        return cls(registry, edges)

    def reachable_from(self, start: str, edge_types: set[str] | None = None) -> set[str]:
        seen = {start}
        queue: deque[str] = deque([start])
        while queue:
            node = queue.popleft()
            for edge in self.outgoing[node]:
                if edge_types is not None and edge.edge_type not in edge_types:
                    continue
                if edge.target not in seen:
                    seen.add(edge.target)
                    queue.append(edge.target)
        return seen

    def path_between(
        self,
        start: str,
        target: str,
        edge_types: set[str] | frozenset[str] | None = None,
    ) -> list[str]:
        self.registry.get(start)
        self.registry.get(target)
        selected_edges = edge_types or GRAPH_SCOPES["runtime"]
        queue: deque[tuple[str, list[str]]] = deque([(start, [start])])
        seen = {start}
        while queue:
            node, path = queue.popleft()
            if node == target:
                return path
            for edge in self.outgoing[node]:
                if edge.edge_type not in selected_edges:
                    continue
                if edge.target in seen:
                    continue
                seen.add(edge.target)
                queue.append((edge.target, path + [edge.target]))
        return []

    def transitive_forward(
        self,
        start: str,
        edge_types: set[str] | frozenset[str] | None = None,
    ) -> list[str]:
        selected_edges = edge_types or GRAPH_SCOPES["runtime"]
        return _ordered_without_start(
            self.reachable_from(start, edge_types=set(selected_edges)),
            start,
        )

    def transitive_reverse(
        self,
        start: str,
        edge_types: set[str] | frozenset[str] | None = None,
    ) -> list[str]:
        self.registry.get(start)
        selected_edges = edge_types or GRAPH_SCOPES["runtime"]
        seen = {start}
        queue: deque[str] = deque([start])
        while queue:
            node = queue.popleft()
            for edge in self.incoming[node]:
                if edge.edge_type not in selected_edges:
                    continue
                if edge.source not in seen:
                    seen.add(edge.source)
                    queue.append(edge.source)
        return _ordered_without_start(seen, start)

    def to_dict(self) -> dict[str, Any]:
        return {
            "project_root": str(self.registry.root),
            "config": inspect_architecture_config(self.registry.config),
            "components": [
                self.registry.public_component(component)
                for component in sorted(
                    self.registry.components.values(),
                    key=lambda item: item.id,
                )
            ],
            "edges": [edge.as_dict() for edge in self.edges],
        }


STARTUP_SEQUENCE = configured_startup_sequence("gui_primary")


def declared_components(
    config: ArchitectureConfig | None = None,
) -> tuple[Component, ...]:
    """Declare the scaffold architecture in one authoritative registry."""
    current_config = config or load_architecture_config()
    expansion_components = declared_expansion_components()
    expansion_component_ids = tuple(component.id for component in expansion_components)
    application_resolves = (
        (current_config.application_entry_component,)
        if current_config.application_configured
        and current_config.application_entry_component is not None
        else ()
    )
    assigned_expansion_ids = set(expansion_component_ids)
    database_resolves = (
        (current_config.active_database_provider,)
        if current_config.active_database_provider in assigned_expansion_ids
        else ()
    )
    gui_resolves = (
        (current_config.active_gui,)
        if current_config.active_gui in assigned_expansion_ids
        else ()
    )
    return (
        Component(
            id="main",
            display_name="main.py",
            role="entrypoint",
            status="ACTIVE",
            module_import="main",
            file_path="main.py",
            entry_points=("main",),
            calls=("logic_path",),
            process_root=True,
            notes="Process door. Logic-path is first application hop.",
        ),
        Component(
            id="logic_path",
            display_name="logic_path.py",
            role="architecture_inspector",
            status="ACTIVE",
            module_import="logic_path",
            file_path="logic_path.py",
            entry_points=(
                "bootstrap",
                "get_component",
                "get_editable_scripts",
                "get_available_expansion_bays",
                "main",
            ),
            depends_on=("contracts",),
            calls=("startup",),
            process_root=True,
            notes="Standalone architecture map and validation subsystem.",
        ),
        Component(
            id="application_launcher",
            display_name="application_launcher.py",
            role="application_entrypoint",
            status="AVAILABLE",
            module_import="application_launcher",
            file_path="application_launcher.py",
            entry_points=("validate", "run", "smoke_test", "main"),
            depends_on=(
                "logic_path",
                "config",
                "startup_validation",
                "expansion_runtime",
                "traceback_handler",
            ),
            calls=("logic_path", "traceback_handler"),
            resolves=application_resolves,
            process_root=True,
            notes="Standard profile-driven process door for an assigned application component.",
        ),
        Component(
            id="contracts",
            display_name="core.contracts",
            role="contract_registry",
            status="ACTIVE",
            module_import="core.contracts",
            file_path="core/contracts.py",
            entry_points=(
                "validate",
                "get_contract",
                "get_contract_methods",
                "get_contract_names",
                "validate_static_contract_entry",
            ),
            depends_on=("project_contracts",),
        ),
        Component(
            id="project_contracts",
            display_name="core.project_contracts",
            role="project_contract_registry",
            status="ACTIVE",
            module_import="core.project_contracts",
            file_path="core/project_contracts.py",
            entry_points=(
                "validate",
                "load_project_contracts",
                "project_contracts_from_document",
            ),
        ),
        Component(
            id="file_lock",
            display_name="core.file_lock",
            role="filesystem_primitive",
            status="ACTIVE",
            module_import="core.file_lock",
            file_path="core/file_lock.py",
            entry_points=("validate",),
            allow_orphan=True,
        ),
        Component(
            id="lifecycle_plan",
            display_name="core.lifecycle_plan",
            role="lifecycle_plan",
            status="ACTIVE",
            module_import="core.lifecycle_plan",
            file_path="core/lifecycle_plan.py",
            entry_points=("validate", "startup_sequence"),
        ),
        Component(
            id="config",
            display_name="config",
            role="config",
            status="ACTIVE",
            module_import="config",
            file_path="config/__init__.py",
            entry_points=(
                "load_architecture_config",
                "inspect_architecture_config",
                "load_application_profile",
            ),
            depends_on=("application_profile", "config_validation"),
            config_keys=(
                "DEVPLAYBOOK_ACTIVE_GUI",
                "DEVPLAYBOOK_DISABLED_GUIS",
                "DEVPLAYBOOK_STRAINED_MODULES",
                "DEVPLAYBOOK_ACTIVE_EXPANSIONS",
                "DEVPLAYBOOK_ACTIVE_DATABASE_PROVIDER",
                "DEVPLAYBOOK_APPLICATION_NAME",
                "DEVPLAYBOOK_APPLICATION_COMPONENT",
                "DEVPLAYBOOK_APPLICATION_ENTRY_POINT",
                "DEVPLAYBOOK_APPLICATION_ARGUMENT_MODE",
                "DEVPLAYBOOK_APPLICATION_SMOKE_TEST",
            ),
            contract="config",
        ),
        Component(
            id="application_profile",
            display_name="config.application_profile",
            role="application_profile",
            status="ACTIVE",
            module_import="config.application_profile",
            file_path="config/application_profile.py",
            entry_points=(
                "validate",
                "load_application_profile",
                "application_profile_from_document",
            ),
        ),
        Component(
            id="config_validation",
            display_name="config.validation",
            role="validation",
            status="ACTIVE",
            module_import="config.validation",
            file_path="config/validation.py",
            entry_points=("validate",),
        ),
        Component(
            id="debugger",
            display_name="debugger",
            role="debugger",
            status="ACTIVE",
            module_import="debugger",
            file_path="debugger/__init__.py",
            entry_points=(
                "validate",
                "initialize",
                "shutdown",
                "inspect_runtime",
                "record_event",
                "run_with_traceback",
            ),
            depends_on=("debugger_runtime",),
            contract="debugger",
        ),
        Component(
            id="debugger_runtime",
            display_name="debugger.debugger",
            role="debugger",
            status="ACTIVE",
            module_import="debugger.debugger",
            file_path="debugger/debugger.py",
            entry_points=(
                "validate",
                "initialize",
                "shutdown",
                "inspect_runtime",
                "enter_manual_debugger",
                "record_event",
                "run_with_traceback",
                "main",
            ),
            depends_on=(
                "debugger_context",
                "debugger_diagnostics",
                "debugger_events",
                "traceback_handler",
            ),
        ),
        Component(
            id="debugger_context",
            display_name="debugger.context",
            role="debugger",
            status="ACTIVE",
            module_import="debugger.context",
            file_path="debugger/context.py",
            entry_points=("validate", "collect_runtime_context", "redact_environment"),
        ),
        Component(
            id="debugger_events",
            display_name="debugger.events",
            role="debugger",
            status="ACTIVE",
            module_import="debugger.events",
            file_path="debugger/events.py",
            entry_points=("validate", "record_event", "get_events", "clear_events"),
        ),
        Component(
            id="debugger_diagnostics",
            display_name="debugger.diagnostics",
            role="debugger",
            status="ACTIVE",
            module_import="debugger.diagnostics",
            file_path="debugger/diagnostics.py",
            entry_points=("validate", "inspect_component"),
            depends_on=("logic_path",),
        ),
        Component(
            id="traceback_handler",
            display_name="debugger.traceback_handler",
            role="debugger",
            status="ACTIVE",
            module_import="debugger.traceback_handler",
            file_path="debugger/traceback_handler.py",
            entry_points=(
                "validate",
                "build_fatal_exception_report",
                "format_fatal_exception_report",
                "print_fatal_exception",
            ),
            depends_on=("debugger_context", "debugger_diagnostics"),
        ),
        Component(
            id="strainer",
            display_name="strainer",
            role="strainer",
            status="ACTIVE",
            module_import="strainer",
            file_path="strainer/__init__.py",
            entry_points=("validate", "initialize", "is_strained", "require_not_strained"),
            depends_on=("config", "strainer_validation"),
            contract="strainer",
        ),
        Component(
            id="strainer_validation",
            display_name="strainer.validation",
            role="validation",
            status="ACTIVE",
            module_import="strainer.validation",
            file_path="strainer/validation.py",
            entry_points=("validate", "validate_strainer_config"),
            depends_on=("config",),
        ),
        Component(
            id="startup",
            display_name="core.startup",
            role="startup",
            status="ACTIVE",
            module_import="core.startup",
            file_path="core/startup.py",
            entry_points=(
                "validate",
                "initialize_application",
                "start_application",
                "shutdown_application",
            ),
            depends_on=(
                "lifecycle_plan",
                "config",
                "debugger",
                "strainer",
                "startup_validation",
                "expansion",
                "service_manager",
                "gui_router",
                "application",
            ),
            calls=(
                "config",
                "debugger",
                "strainer",
                "startup_validation",
                "expansion",
                "service_manager",
                "gui_router",
                "application",
            ),
            contract="startup",
        ),
        Component(
            id="startup_validation",
            display_name="core.validation",
            role="validation",
            status="ACTIVE",
            module_import="core.validation",
            file_path="core/validation.py",
            entry_points=("validate", "run_startup_validation", "require_true_result"),
        ),
        Component(
            id="application",
            display_name="core.lifecycle",
            role="application",
            status="ACTIVE",
            module_import="core.lifecycle",
            file_path="core/lifecycle.py",
            entry_points=("validate", "run", "stop"),
            depends_on=("service_manager", "gui_router"),
            contract="application",
        ),
        Component(
            id="expansion_registry",
            display_name="expansion.registry",
            role="component_registry",
            status="ACTIVE",
            module_import="expansion.registry",
            file_path="expansion/registry.py",
            entry_points=(
                "validate",
                "get_bays",
                "get_bay",
                "get_bay_by_component_id",
                "available_bays",
            ),
            allow_orphan=True,
        ),
        Component(
            id="expansion_runtime",
            display_name="expansion.runtime",
            role="component_resolver",
            status="ACTIVE",
            module_import="expansion.runtime",
            file_path="expansion/runtime.py",
            entry_points=(
                "validate",
                "load_registered_component",
                "load_active_component",
                "resolve_registered_entry_point",
                "resolve_active_entry_point",
            ),
            depends_on=(
                "config",
                "startup_validation",
                "expansion_registry",
                "strainer",
            ),
        ),
        Component(
            id="expansion",
            display_name="expansion",
            role="expansion_manager",
            status="ACTIVE",
            module_import="expansion",
            file_path="expansion/__init__.py",
            entry_points=("validate", "initialize", "shutdown"),
            depends_on=(
                "config",
                "startup_validation",
                "expansion_registry",
                "expansion_runtime",
                *expansion_component_ids,
            ),
            calls=expansion_component_ids,
        ),
        *expansion_components,
        Component(
            id="service_manager",
            display_name="services.service_manager",
            role="service_manager",
            status="ACTIVE",
            module_import="services.service_manager",
            file_path="services/service_manager.py",
            entry_points=("validate", "initialize", "shutdown"),
            depends_on=(
                "config",
                "startup_validation",
                "database_service",
                "example_service",
            ),
            calls=("database_service", "example_service"),
        ),
        Component(
            id="database_service",
            display_name="services.database_service",
            role="service",
            status="ACTIVE",
            module_import="services.database_service",
            file_path="services/database_service.py",
            entry_points=("validate", "initialize", "execute", "shutdown"),
            depends_on=("config", "startup_validation", "expansion_runtime"),
            resolves=database_resolves,
            notes="Runtime boundary that consumes the configured database provider.",
        ),
        Component(
            id="example_service",
            display_name="services.example_service",
            role="service",
            status="ACTIVE",
            module_import="services.example_service",
            file_path="services/example_service.py",
            entry_points=("validate", "get_status"),
            contract="service",
        ),
        Component(
            id="legacy_database",
            display_name="services.legacy_database",
            role="database",
            status="AVAILABLE",
            module_import="services.legacy_database",
            file_path="services/legacy_database.py",
            entry_points=("validate", "connect", "execute", "disconnect"),
            replaced_by="expansion_b_database",
            contract="database",
            notes="Installed legacy adapter; default configuration quarantines execution.",
        ),
        Component(
            id="gui_interface",
            display_name="gui_interface",
            role="interface",
            status="AVAILABLE",
            module_import="core.contracts",
            file_path="core/contracts.py",
            entry_points=("get_contract",),
            editable=False,
            allow_orphan=True,
        ),
        Component(
            id="gui_router",
            display_name="gui.router",
            role="router",
            status="ACTIVE",
            module_import="gui.router",
            file_path="gui/router.py",
            entry_points=("validate", "initialize", "start_active_gui", "shutdown"),
            depends_on=(
                "config",
                "startup_validation",
                "gui_primary",
                "gui_reserve_a",
                "gui_reserve_b",
                "gui_reserve_c",
            ),
            resolves=gui_resolves,
            contract="router",
        ),
        Component(
            id="gui_primary",
            display_name="gui_primary",
            role="gui",
            status="AVAILABLE",
            module_import="gui.gui_primary",
            file_path="gui/gui_primary.py",
            entry_points=("validate", "initialize", "start", "shutdown"),
            contract="gui",
            gui_route="primary",
        ),
        Component(
            id="gui_reserve_a",
            display_name="gui_reserve_a",
            role="gui",
            status="AVAILABLE",
            module_import="gui.gui_reserve_a",
            file_path="gui/gui_reserve_a.py",
            entry_points=("validate", "initialize", "start", "shutdown"),
            contract="gui",
            gui_route="reserve_a",
            notes="Runnable alternate GUI route selectable through configuration.",
        ),
        Component(
            id="gui_reserve_b",
            display_name="gui_reserve_b",
            role="gui",
            status="RESERVE",
            module_import="gui.gui_reserve_b",
            file_path="gui/gui_reserve_b.py",
            entry_points=("validate", "initialize", "start", "shutdown"),
            contract="gui",
            gui_route="reserve_b",
            notes="Structurally wired reserve GUI route.",
        ),
        Component(
            id="gui_reserve_c",
            display_name="gui_reserve_c",
            role="gui",
            status="RESERVE",
            module_import="gui.gui_reserve_c",
            file_path="gui/gui_reserve_c.py",
            entry_points=("validate", "initialize", "start", "shutdown"),
            contract="gui",
            gui_route="reserve_c",
            notes="Structurally wired reserve GUI route.",
        ),
        Component(
            id="atomic_code_editor",
            display_name="developer_tools.atomic_code_editor",
            role="developer_tool",
            status="AVAILABLE",
            module_import="developer_tools.atomic_code_editor",
            file_path="developer_tools/atomic_code_editor.py",
            entry_points=("main",),
            depends_on=(
                "logic_path",
                "contracts",
                "application_profile",
                "component_manager",
                "file_lock",
            ),
            contract="developer_tool",
            optional=True,
            process_root=True,
            notes="Standalone developer tool. Not part of normal runtime startup.",
        ),
        Component(
            id="create_project",
            display_name="developer_tools.create_project",
            role="developer_tool",
            status="AVAILABLE",
            module_import="developer_tools.create_project",
            file_path="developer_tools/create_project.py",
            entry_points=("validate", "create_project", "main"),
            depends_on=("logic_path",),
            optional=True,
            process_root=True,
            notes="Standalone scaffold copier for creating new project folders.",
        ),
        Component(
            id="component_manager",
            display_name="developer_tools.component_manager",
            role="developer_tool",
            status="AVAILABLE",
            module_import="developer_tools.component_manager",
            file_path="developer_tools/component_manager.py",
            entry_points=("validate", "main", "ComponentManager"),
            depends_on=(
                "logic_path",
                "contracts",
                "application_profile",
                "expansion_registry",
                "file_lock",
            ),
            optional=True,
            process_root=True,
            notes="Transactional intake and A-ZZ expansion-bay integration tool.",
        ),
    )


def declared_expansion_components() -> tuple[Component, ...]:
    return tuple(_component_from_bay(bay) for bay in get_bays())


def _component_from_bay(bay: BayDefinition) -> Component:
    return Component(
        id=bay.component_id,
        display_name=bay.display_name,
        role=bay.role,
        status=bay.status,
        module_import=bay.module_import,
        file_path=bay.file_path,
        entry_points=bay.entry_points,
        depends_on=bay.depends_on,
        calls=bay.calls,
        resolves=bay.resolves,
        replaces=bay.replaces,
        replaced_by=bay.replaced_by,
        config_keys=bay.config_keys,
        contract=bay.contract,
        editable=bay.editable,
        expansion_slot=bay.slot_id,
        notes=bay.notes,
    )


def bootstrap() -> ArchitectureRegistry:
    """First-hop normal startup hook."""
    try:
        registry = ArchitectureRegistry()
        LogicPathValidator(registry).validate()
        return registry
    except Exception as exc:
        _print_fatal_exception(
            "LOGIC_PATH BOOTSTRAP FAILURE",
            exc,
            context={
                "message": "The application architecture could not be initialized.",
                "normal_startup": "blocked",
            },
        )
        raise


def validate_architecture(
    registry: ArchitectureRegistry | None = None,
) -> bool:
    current = registry or ArchitectureRegistry()
    return LogicPathValidator(current).validate()


def build_registry(
    components: Iterable[Component] | None = None,
    *,
    config: ArchitectureConfig | None = None,
    root: Path = PROJECT_ROOT,
) -> ArchitectureRegistry:
    return ArchitectureRegistry(components, config=config, root=root)


def build_graph(registry: ArchitectureRegistry | None = None) -> ArchitectureGraph:
    current = registry or ArchitectureRegistry()
    LogicPathValidator(current).validate()
    return ArchitectureGraph.from_registry(current)


def get_component(component_id: str) -> dict[str, Any]:
    registry = ArchitectureRegistry()
    LogicPathValidator(registry).validate()
    return registry.public_component(registry.get(component_id))


def get_editable_scripts() -> list[dict[str, Any]]:
    registry = ArchitectureRegistry()
    LogicPathValidator(registry).validate()
    return [
        registry.public_component(component)
        for component in registry.editable_components()
    ]


def get_available_expansion_bays() -> list[dict[str, Any]]:
    registry = ArchitectureRegistry()
    LogicPathValidator(registry).validate()
    return [
        {
            "slot_id": bay.slot_id,
            "label": bay.label,
            "component_id": bay.component_id,
            "status": registry.effective_status(bay.component_id),
            "canonical_path": str((registry.root / bay.file_path).resolve()),
        }
        for bay in get_bays()
        if not bay.assigned
    ]


def get_project_root() -> str:
    return str(PROJECT_ROOT)


def render_full_map(graph: ArchitectureGraph, *, compact: bool = False) -> str:
    registry = graph.registry
    expansion_components = [
        component
        for component in registry.components.values()
        if component.expansion_slot
    ]
    assigned_expansions = tuple(
        component.id
        for component in expansion_components
        if component.status != "UNASSIGNED"
    )
    unassigned_expansion_count = sum(
        component.status == "UNASSIGNED"
        for component in expansion_components
    )
    lines = [
        "APPLICATION LOGIC PATH",
        "======================",
        "ROOT",
        _node_line(registry, "main", 0),
        _node_line(registry, "logic_path", 1),
        _node_line(registry, "startup", 2),
    ]
    if compact:
        for component_id in ("config", "debugger", "strainer", "expansion", "service_manager", "gui_router", "application"):
            lines.append(_node_line(registry, component_id, 3))
        return "\n".join(lines)

    groups = [
        ("config", ("config_validation",)),
        (
            "debugger",
            (
                "debugger_runtime",
                "debugger_context",
                "debugger_events",
                "debugger_diagnostics",
                "traceback_handler",
            ),
        ),
        ("strainer", ("strainer_validation", "legacy_database")),
        ("startup_validation", ("lifecycle_plan",)),
        (
            "expansion",
            (
                "expansion_registry",
                "file_lock",
                *assigned_expansions,
            ),
        ),
        ("service_manager", ("database_service", "example_service")),
        ("gui_router", ("gui_primary", "gui_reserve_a", "gui_reserve_b", "gui_reserve_c")),
        ("application", ()),
        ("atomic_code_editor", ("component_manager", "create_project")),
    ]
    for parent, children in groups:
        lines.append(_node_line(registry, parent, 3))
        for child in children:
            lines.append(_node_line(registry, child, 4))
        if parent == "expansion":
            lines.append(
                "    " * 4
                + f"+-- {unassigned_expansion_count} UNASSIGNED BAYS "
                "[module_a..module_zz; inspect: logic_path.py expansion]"
            )
    return "\n".join(lines)


def render_component(graph: ArchitectureGraph, component_id: str, *, verbose: bool = False) -> str:
    component = graph.registry.get(component_id)
    effective_status = graph.registry.effective_status(component)
    incoming = sorted({edge.source for edge in graph.incoming[component_id]})
    outgoing = sorted({edge.target for edge in graph.outgoing[component_id]})
    lines = [
        "COMPONENT",
        "=========",
        f"ID: {component.id}",
        f"ROLE: {component.role}",
        f"STATUS: {effective_status}",
        f"DECLARED CAPABILITY: {component.status}",
        f"FILE: {component.file_path}",
        "ENTRY POINTS: " + _format_list(component.entry_points),
        "DEPENDS ON: " + _format_list(component.depends_on),
        "CALLED BY: " + _format_list(tuple(incoming)),
        "CALLS: " + _format_list(component.calls),
        "RESOLVES: " + _format_list(component.resolves),
        "OUTGOING GRAPH: " + _format_list(tuple(outgoing)),
        "CONFIGURATION: " + _format_list(component.config_keys),
        f"REPLACES: {component.replaces or 'none'}",
        f"REPLACED BY: {component.replaced_by or 'none'}",
        f"STRAINER: {'strained' if effective_status == 'STRAINED' else 'not strained'}",
        "VALIDATION: PASS",
    ]
    if verbose:
        lines.extend(
            [
                f"MODULE IMPORT: {component.module_import}",
                f"CONTRACT: {component.contract or 'none'}",
                f"EDITABLE: {component.editable}",
                f"PROCESS ROOT: {component.process_root}",
                f"ABSOLUTE PATH: {component.absolute_path(graph.registry.root)}",
                f"NOTES: {component.notes or 'none'}",
            ]
        )
    return "\n".join(lines)


def render_sequence(title: str, sequence: tuple[str, ...]) -> str:
    lines = [title, "=" * len(title)]
    for index, component_id in enumerate(sequence):
        if index:
            lines.append("  |")
            lines.append("  v")
        lines.append(component_id)
    return "\n".join(lines)


def render_gui(graph: ArchitectureGraph) -> str:
    registry = graph.registry
    lines = [
        "GUI ROUTING",
        "===========",
        "GUI CONTRACT: gui_interface",
    ]
    for component in registry.statuses("gui"):
        lines.append(f"{component.id}")
        lines.append(f"    STATUS: {registry.effective_status(component)}")
        lines.append(f"    DECLARED CAPABILITY: {component.status}")
    lines.extend(
        [
            f"ACTIVE ROUTE: {registry.config.active_gui}",
            "SELECTED BY: config.active_gui",
        ]
    )
    return "\n".join(lines)


def render_expansion(graph: ArchitectureGraph) -> str:
    lines = ["EXPANSION SUBSYSTEM", "==================="]
    for component in graph.registry.components.values():
        if component.expansion_slot:
            lines.append(component.id)
            lines.append(
                f"    STATUS: {graph.registry.effective_status(component)}"
            )
            lines.append(f"    DECLARED CAPABILITY: {component.status}")
            lines.append(f"    ROLE: {component.role}")
            if component.replaces:
                lines.append(f"    REPLACES: {component.replaces}")
            lines.append("    VALIDATION: PASS")
    return "\n".join(lines)


def render_strainer(graph: ArchitectureGraph) -> str:
    lines = ["STRAINER", "========"]
    strained = [
        component
        for component in graph.registry.components.values()
        if graph.registry.effective_status(component) == "STRAINED"
    ]
    if not strained:
        lines.append("No strained modules configured.")
    for component in sorted(strained, key=lambda item: item.id):
        lines.append(component.id)
        lines.append(f"    STATUS: {graph.registry.effective_status(component)}")
        lines.append("    EXECUTION: BLOCKED")
        lines.append(f"    REPLACED BY: {component.replaced_by or 'none'}")
    return "\n".join(lines)


def render_config(graph: ArchitectureGraph) -> str:
    inspected = inspect_architecture_config(graph.registry.config)
    lines = ["ARCHITECTURAL CONFIGURATION", "==========================="]
    for key, value in inspected.items():
        if isinstance(value, dict):
            lines.append(f"{key}:")
            for nested_key, nested_value in value.items():
                lines.append(f"    {nested_key}: {nested_value}")
        elif isinstance(value, list):
            lines.append(f"{key}: {', '.join(value) if value else 'none'}")
        else:
            lines.append(f"{key}: {value}")
    return "\n".join(lines)


def render_forward(
    graph: ArchitectureGraph,
    component_id: str,
    *,
    scope: str = "runtime",
) -> str:
    graph.registry.get(component_id)
    return _render_edge_tree(
        graph,
        component_id,
        reverse=False,
        edge_types=GRAPH_SCOPES[scope],
    )


def render_reverse(
    graph: ArchitectureGraph,
    component_id: str,
    *,
    scope: str = "runtime",
) -> str:
    graph.registry.get(component_id)
    return _render_edge_tree(
        graph,
        component_id,
        reverse=True,
        edge_types=GRAPH_SCOPES[scope],
    )


def render_path(
    graph: ArchitectureGraph,
    start: str,
    target: str,
    *,
    scope: str = "runtime",
) -> str:
    path = graph.path_between(start, target, GRAPH_SCOPES[scope])
    if not path:
        return "NO DECLARED PATH FOUND"
    lines: list[str] = []
    for index, component_id in enumerate(path):
        if index:
            lines.append("  |")
            lines.append("  v")
        lines.append(component_id)
    return "\n".join(lines)


def render_impact(
    graph: ArchitectureGraph,
    component_id: str,
    *,
    scope: str = "runtime",
) -> str:
    component = graph.registry.get(component_id)
    edge_types = GRAPH_SCOPES[scope]
    direct = sorted(
        {
            edge.source
            for edge in graph.incoming[component_id]
            if edge.edge_type in edge_types
        }
    )
    indirect = sorted(
        set(graph.transitive_reverse(component_id, edge_types)).difference(direct)
    )
    replacements = sorted(
        item.id for item in graph.registry.components.values() if item.replaces == component_id
    )
    lines = [
        f"CHANGE IMPACT: {component_id}",
        "=" * (15 + len(component_id)),
        "DIRECT DEPENDENTS:",
        *_dash_list(direct),
        "INDIRECT DEPENDENTS:",
        *_dash_list(indirect),
        f"GRAPH SCOPE: {scope}",
        f"STARTUP IMPACT: {'YES' if component_id in configured_startup_sequence(graph.registry.config.active_gui) else 'NO'}",
        f"GUI IMPACT: {_impact_gui(component, graph, component_id, edge_types)}",
        f"DATABASE IMPACT: {'DIRECT' if component.role == 'database' else 'NO'}",
        "REPLACEMENT AVAILABLE: " + (", ".join(replacements) if replacements else "none"),
        f"CURRENT STATUS: {graph.registry.effective_status(component)}",
    ]
    return "\n".join(lines)


def run_cli(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect the DevPlaybook architecture.")
    parser.add_argument("topic", nargs="?", help="startup, shutdown, gui, expansion, strainer, config, or component ID")
    parser.add_argument("--forward", dest="forward", help="show forward graph from component")
    parser.add_argument("--reverse", dest="reverse", help="show reverse graph for component")
    parser.add_argument("--path", dest="path", nargs=2, metavar=("START", "TARGET"))
    parser.add_argument("--impact", dest="impact", help="show change impact for component")
    parser.add_argument("--validate", action="store_true", help="validate architecture only")
    parser.add_argument("--json", action="store_true", help="export graph as JSON")
    parser.add_argument("--compact", action="store_true", help="show compact full map")
    parser.add_argument("--verbose", action="store_true", help="show more detail for component inspection")
    parser.add_argument(
        "--scope",
        choices=tuple(GRAPH_SCOPES),
        default="runtime",
        help="edge category for forward, reverse, path, and impact queries",
    )
    args = parser.parse_args(argv)

    graph = build_graph()
    if args.validate:
        print("LOGIC PATH VALIDATION: PASS")
        return 0
    if args.json:
        print(json.dumps(graph.to_dict(), indent=2, sort_keys=True))
        return 0
    if args.forward:
        print(render_forward(graph, args.forward, scope=args.scope))
        return 0
    if args.reverse:
        print(render_reverse(graph, args.reverse, scope=args.scope))
        return 0
    if args.path:
        print(render_path(graph, args.path[0], args.path[1], scope=args.scope))
        return 0
    if args.impact:
        print(render_impact(graph, args.impact, scope=args.scope))
        return 0

    topic = args.topic
    if topic is None:
        print(render_full_map(graph, compact=args.compact))
    elif topic == "startup":
        print(
            render_sequence(
                "STARTUP GRAPH",
                configured_startup_sequence(graph.registry.config.active_gui),
            )
        )
    elif topic == "shutdown":
        print(render_sequence("SHUTDOWN GRAPH", SHUTDOWN_SEQUENCE))
    elif topic == "gui":
        print(render_gui(graph))
    elif topic == "expansion":
        print(render_expansion(graph))
    elif topic == "strainer":
        print(render_strainer(graph))
    elif topic == "config":
        print(render_config(graph))
    else:
        print(render_component(graph, topic, verbose=args.verbose))
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return run_cli(argv)
    except Exception as exc:
        _print_fatal_exception("LOGIC PATH FATAL EXCEPTION", exc)
        return _exit_code_for(exc)


def _resolve_attribute(module: object, dotted_name: str) -> object:
    current = module
    for part in dotted_name.split("."):
        if not hasattr(current, part):
            raise ContractViolationError(
                f'module "{getattr(module, "__name__", module)}" missing '
                f'entry point "{dotted_name}"'
            )
        current = getattr(current, part)
    return current


def _node_line(registry: ArchitectureRegistry, component_id: str, depth: int) -> str:
    component = registry.get(component_id)
    return f"{'    ' * depth}+-- {component.id} [{registry.effective_status(component)}]"


def _format_list(values: tuple[str, ...]) -> str:
    return ", ".join(values) if values else "none"


def _dash_list(values: Iterable[str]) -> list[str]:
    items = list(values)
    if not items:
        return ["- none"]
    return [f"- {item}" for item in items]


def _ordered_without_start(values: set[str], start: str) -> list[str]:
    return sorted(value for value in values if value != start)


def _render_edge_tree(
    graph: ArchitectureGraph,
    start: str,
    *,
    reverse: bool,
    edge_types: frozenset[str],
) -> str:
    lines = [start]
    seen = {start}

    def visit(node: str, depth: int) -> None:
        edges = graph.incoming[node] if reverse else graph.outgoing[node]
        for edge in sorted(edges, key=lambda item: (item.edge_type, item.source, item.target)):
            if edge.edge_type not in edge_types:
                continue
            next_node = edge.source if reverse else edge.target
            prefix = "    " * depth
            lines.append(f"{prefix}+-- {edge.edge_type} --> {next_node}")
            if next_node in seen:
                lines.append(f"{prefix}    [already shown]")
                continue
            seen.add(next_node)
            visit(next_node, depth + 1)

    visit(start, 1)
    return "\n".join(lines)


def _impact_gui(
    component: Component,
    graph: ArchitectureGraph,
    component_id: str,
    edge_types: frozenset[str],
) -> str:
    if component.role in {"gui", "router"}:
        return "DIRECT"
    reverse = set(graph.transitive_reverse(component_id, edge_types))
    if any(graph.registry.get(item).role in {"gui", "router"} for item in reverse):
        return "INDIRECT"
    return "NO"


def _print_fatal_exception(
    header: str,
    exc: BaseException,
    *,
    context: dict[str, object] | None = None,
) -> None:
    print("=" * 60, file=sys.stderr)
    print(header, file=sys.stderr)
    print("=" * 60, file=sys.stderr)
    if context:
        for key, value in context.items():
            print(f"{key}: {value}", file=sys.stderr)
    print(f"{type(exc).__name__}: {exc}", file=sys.stderr)
    print("Traceback:", file=sys.stderr)
    traceback.print_exception(type(exc), exc, exc.__traceback__, file=sys.stderr)


def _exit_code_for(exc: BaseException) -> int:
    if isinstance(exc, MissingComponentError):
        return EXIT_MISSING_COMPONENT
    if isinstance(exc, RoutingConflictError):
        return EXIT_INVALID_ROUTING
    if isinstance(exc, DependencyCycleError):
        return EXIT_DEPENDENCY_CYCLE
    if isinstance(exc, ContractViolationError):
        return EXIT_CONTRACT_VIOLATION
    if isinstance(exc, ArchitectureValidationError):
        return EXIT_VALIDATION_FAILURE
    return EXIT_GENERIC_FAILURE


if __name__ == "__main__":
    raise SystemExit(main())
