import pytest
from django.urls import get_resolver


@pytest.fixture(scope="session", autouse=True)
def _preload_urlconf():
    # Import the URLconf before any freezegun block runs. Otherwise models it
    # pulls in are first defined under a frozen clock, where freezegun swaps
    # `datetime.datetime` for `FakeDatetime` and pydantic cannot build a schema.
    get_resolver().urlconf_module
