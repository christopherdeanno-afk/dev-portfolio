"""Core and project-owned structural contracts used by validation."""

from __future__ import annotations

import ast

from core.project_contracts import ContractMethod, load_project_contracts


class ContractSignatureError(RuntimeError):
    """Raised when a static entry does not satisfy one contract method."""


CORE_CONTRACT_METHODS: dict[str, tuple[ContractMethod, ...]] = {
    "application": (
        ContractMethod("validate"),
        ContractMethod("run"),
        ContractMethod("stop"),
    ),
    "config": (
        ContractMethod("load_architecture_config", max_positional=1),
        ContractMethod("inspect_architecture_config", max_positional=1),
    ),
    "debugger": (
        ContractMethod("validate"),
        ContractMethod("initialize"),
        ContractMethod("shutdown"),
        ContractMethod("inspect_runtime", max_positional=1),
        ContractMethod("record_event", min_positional=1, max_positional=2),
        ContractMethod(
            "run_with_traceback",
            min_positional=2,
            max_positional=None,
            allow_varargs=True,
            allow_varkwargs=True,
        ),
    ),
    "developer_tool": (ContractMethod("main", max_positional=1),),
    "expansion": (ContractMethod("validate", max_positional=1),),
    "database": (
        ContractMethod("validate"),
        ContractMethod("connect", max_positional=1),
        ContractMethod("execute", min_positional=2, max_positional=3),
        ContractMethod("disconnect", min_positional=1, max_positional=1),
    ),
    "gui": (
        ContractMethod("validate"),
        ContractMethod("initialize"),
        ContractMethod("start", min_positional=1, max_positional=1),
        ContractMethod("shutdown"),
    ),
    "router": (
        ContractMethod("validate"),
        ContractMethod("initialize", min_positional=1, max_positional=1),
        ContractMethod("start_active_gui", min_positional=2, max_positional=2),
        ContractMethod("shutdown", max_positional=1),
    ),
    "service": (ContractMethod("validate"),),
    "startup": (
        ContractMethod("validate"),
        ContractMethod("initialize_application"),
        ContractMethod("start_application"),
        ContractMethod("shutdown_application", min_positional=1, max_positional=1),
    ),
    "strainer": (
        ContractMethod("validate"),
        ContractMethod("initialize", max_positional=1),
        ContractMethod("is_strained", min_positional=1, max_positional=2),
        ContractMethod("require_not_strained", min_positional=1, max_positional=2),
    ),
}

CORE_CONTRACTS: dict[str, tuple[str, ...]] = {
    "application": ("validate", "run", "stop"),
    "config": ("load_architecture_config", "inspect_architecture_config"),
    "debugger": (
        "validate",
        "initialize",
        "shutdown",
        "inspect_runtime",
        "record_event",
        "run_with_traceback",
    ),
    "developer_tool": ("main",),
    "expansion": ("validate",),
    "database": ("validate", "connect", "execute", "disconnect"),
    "gui": ("validate", "initialize", "start", "shutdown"),
    "router": ("validate", "initialize", "start_active_gui", "shutdown"),
    "service": ("validate",),
    "startup": ("validate", "initialize_application", "start_application", "shutdown_application"),
    "strainer": ("validate", "initialize", "is_strained", "require_not_strained"),
}

# Backward-compatible, immutable view of scaffold-owned contract names. Runtime
# consumers must use get_contract_names() so project contracts are included.
CONTRACT_METHODS = CORE_CONTRACT_METHODS
CONTRACTS = CORE_CONTRACTS


def validate() -> bool:
    _merged_contract_methods()
    return True


def get_contract(name: str) -> tuple[str, ...]:
    return tuple(method.name for method in get_contract_methods(name))


def get_contract_methods(name: str) -> tuple[ContractMethod, ...]:
    return _merged_contract_methods()[name]


def get_contract_names() -> tuple[str, ...]:
    return tuple(sorted(_merged_contract_methods()))


def validate_static_contract_entry(
    method: ContractMethod,
    node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef,
) -> bool:
    is_function = isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    is_class = isinstance(node, ast.ClassDef)
    if method.kind == "function" and not is_function:
        raise ContractSignatureError(f'entry "{method.name}" must be a function')
    if method.kind == "class" and not is_class:
        raise ContractSignatureError(f'entry "{method.name}" must be a class')
    if method.kind == "callable" and not (is_function or is_class):
        raise ContractSignatureError(f'entry "{method.name}" must be callable')

    signature_node: ast.FunctionDef | ast.AsyncFunctionDef | None
    drop_instance_parameter = False
    if isinstance(node, ast.ClassDef):
        signature_node = next(
            (
                child
                for child in node.body
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
                and child.name == "__init__"
            ),
            None,
        )
        drop_instance_parameter = signature_node is not None
    else:
        signature_node = node

    if signature_node is None:
        positional_count = 0
        required_count = 0
        has_varargs = False
        has_varkwargs = False
        required_keyword_only: list[str] = []
        is_async = False
    else:
        is_async = isinstance(signature_node, ast.AsyncFunctionDef)
        positional = signature_node.args.posonlyargs + signature_node.args.args
        default_start = len(positional) - len(signature_node.args.defaults)
        required_flags = [index < default_start for index in range(len(positional))]
        if drop_instance_parameter and positional:
            positional = positional[1:]
            required_flags = required_flags[1:]
        positional_count = len(positional)
        required_count = sum(required_flags)
        has_varargs = signature_node.args.vararg is not None
        has_varkwargs = signature_node.args.kwarg is not None
        required_keyword_only = [
            argument.arg
            for argument, default in zip(
                signature_node.args.kwonlyargs,
                signature_node.args.kw_defaults,
            )
            if default is None
        ]

    if is_async and not method.allow_async:
        raise ContractSignatureError(f'entry "{method.name}" must be synchronous')
    if tuple(required_keyword_only) != method.required_keyword_only:
        expected = ", ".join(method.required_keyword_only) or "none"
        observed = ", ".join(required_keyword_only) or "none"
        raise ContractSignatureError(
            f'entry "{method.name}" required keyword-only arguments do not match; '
            f"expected [{expected}], found [{observed}]"
        )
    if has_varargs and not method.allow_varargs:
        raise ContractSignatureError(f'entry "{method.name}" must not use *args')
    if has_varkwargs and not method.allow_varkwargs:
        raise ContractSignatureError(f'entry "{method.name}" must not use **kwargs')
    if required_count > method.min_positional:
        raise ContractSignatureError(
            f'entry "{method.name}" requires {required_count} positional argument(s), '
            f"expected at most {method.min_positional}"
        )
    if method.max_positional is not None and positional_count > method.max_positional:
        raise ContractSignatureError(
            f'entry "{method.name}" accepts {positional_count} positional argument(s), '
            f"expected at most {method.max_positional}"
        )
    if positional_count < method.min_positional and not has_varargs:
        raise ContractSignatureError(
            f'entry "{method.name}" accepts {positional_count} positional argument(s), '
            f"expected at least {method.min_positional}"
        )
    return True


def _merged_contract_methods() -> dict[str, tuple[ContractMethod, ...]]:
    project_contracts = load_project_contracts()
    collisions = sorted(set(CORE_CONTRACT_METHODS).intersection(project_contracts))
    if collisions:
        raise ValueError(
            "project contracts cannot override core contracts: "
            + ", ".join(collisions)
        )
    return {**CORE_CONTRACT_METHODS, **project_contracts}
