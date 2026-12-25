"""Reserve GUI route with structural contract only."""

ROUTE_READY = False


def validate() -> bool:
    return True


def initialize() -> dict[str, str]:
    return {"component": "gui_reserve_b", "state": "structural"}


def start(_service_state: dict[str, object]) -> str:
    raise RuntimeError("gui_reserve_b has no assigned runtime GUI implementation")


def shutdown() -> bool:
    return True
