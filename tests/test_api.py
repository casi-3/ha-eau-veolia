import asyncio
from datetime import date
import time

from custom_components.eau_veolia.api import Account, VeoliaClient, VeoliaError


class FakeResponse:
    def __init__(self, status: int, body: str = "") -> None:
        self.status = status
        self.headers: dict[str, str] = {}
        self._body = body

    async def __aenter__(self) -> "FakeResponse":
        return self

    async def __aexit__(self, *exc: object) -> None:
        return None

    async def text(self) -> str:
        return self._body

    async def json(self, content_type: str | None = None) -> object:
        return []


class FakeSession:
    def __init__(self, status: int) -> None:
        self.status = status

    def get(self, *args: object, **kwargs: object) -> FakeResponse:
        return FakeResponse(self.status, '{"message": "Unprocessable"}')


def make_client(status: int) -> VeoliaClient:
    client = VeoliaClient(FakeSession(status), "user@example.com", "secret")
    client._token = "token"
    client._token_expiry = time.monotonic() + 3600
    client.account = Account(
        id_abonnement="1",
        numero_pds="2",
        numero_compteur="3",
        date_debut=date(2010, 1, 1),
        code_insee=None,
        code_contrat=None,
    )
    return client


def test_a_month_older_than_the_daily_history_has_no_readings() -> None:
    readings = asyncio.run(make_client(422).async_get_daily(2011, 1))

    assert readings == []


def test_any_other_refusal_still_fails_the_update() -> None:
    try:
        asyncio.run(make_client(400).async_get_daily(2026, 11))
    except VeoliaError:
        return
    raise AssertionError("a 400 must not read as a month without data")
