"""Small real service used by the test application."""


def validate() -> bool:
    return True


def get_status() -> dict[str, str]:
    return {
        "service": "example_service",
        "state": "ready",
        "message": "DevPlaybook test app is running.",
    }

