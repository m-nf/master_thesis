"""API-level tests for the database router."""

from datetime import datetime, timezone

import httpx
import pytest
from fastapi import FastAPI

from api.routers import database
from db.database import get_db
from services import db_service


_DATETIME_FMT = "%d/%m/%Y %H:%M:%S"


def _dt(year: int, month: int, day: int) -> str:
    """Return a UTC datetime string for the provided date stub."""
    return datetime(year, month, day, tzinfo=timezone.utc).strftime(_DATETIME_FMT)


@pytest.fixture()
def database_app(db_session):
    """Build a FastAPI app that mounts the database router with overrides."""
    app = FastAPI()

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    app.include_router(database.router, prefix="/api/database")
    return app


@pytest.fixture()
async def database_client(database_app: FastAPI):
    """Provide an ``httpx`` client that talks to the in-memory FastAPI app."""
    transport = httpx.ASGITransport(app=database_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client


@pytest.mark.anyio
async def test_download_configuration_crud_flow(database_client):
    """Exercise add/list/detail/delete operations for download configurations."""
    payload = {
        "name": "cfg-download",
        "source": "Binance",
        "symbol": "BTC/USDT",
        "timeframe": "1h",
        "from_date": _dt(2024, 1, 1),
        "to_date": _dt(2024, 1, 2),
        "asset_type": "crypto",
    }

    created = await database_client.post("/api/database/add_download_configuration", json=payload)
    assert created.status_code == 201
    config_id = created.json()["id"]

    listing = await database_client.get("/api/database/list_download_configurations")
    assert listing.status_code == 200
    assert any(row["id"] == config_id for row in listing.json())

    detail = await database_client.get(
        "/api/database/get_download_configuration_by_name",
        params={"config_name": payload["name"]},
    )
    assert detail.status_code == 200
    assert detail.json()["symbol"] == "BTC/USDT"

    delete_resp = await database_client.request(
        "DELETE",
        "/api/database/delete_download_configurations",
        json={"config_ids": [config_id]},
    )
    assert delete_resp.status_code == 200
    assert delete_resp.json()["deleted_count"] == 1


@pytest.mark.anyio
async def test_backtest_configuration_crud_flow(database_client):
    """Exercise add/list/detail/delete operations for backtest configurations."""
    payload = {
        "name": "cfg-backtest",
        "source": "Binance",
        "symbol": "ETH/USDT",
        "timeframe": "4h",
        "from_date": _dt(2023, 6, 1),
        "to_date": _dt(2023, 7, 1),
        "strategy": "SMA strategy",
        "strat_params": {"window": 14},
        "asset_type": "crypto",
    }

    created = await database_client.post("/api/database/add_backtest_configuration", json=payload)
    assert created.status_code == 201
    config_id = created.json()["id"]

    configs = await database_client.get("/api/database/list_backtest_configurations")
    assert configs.status_code == 200
    assert any(row["id"] == config_id for row in configs.json())

    detail = await database_client.get(
        "/api/database/get_backtest_configuration_by_name",
        params={"config_name": payload["name"]},
    )
    assert detail.status_code == 200
    assert detail.json()["strategy"] == "SMA strategy"

    delete_resp = await database_client.request(
        "DELETE",
        "/api/database/delete_backtest_configurations",
        json={"config_ids": [config_id]},
    )
    assert delete_resp.status_code == 200
    assert delete_resp.json()["deleted_count"] == 1


@pytest.mark.anyio
async def test_backtest_result_listing_includes_metrics(database_client, db_session):
    """Ensure backtest results expose derived metric columns via API."""

    from_date = _dt(2023, 1, 1)
    to_date = _dt(2023, 6, 1)
    params = {"window": 10}

    await db_service.add_backtest_result(
        session=db_session,
        name="result-1",
        source="Binance",
        symbol="BTC/USDT",
        timeframe="1h",
        from_date=from_date,
        to_date=to_date,
        strategy="SMA strategy",
        strat_params=params,
        results_json={"Return [%]": 4.2},
        return_value=4.2,
        cagr=3.1,
        sharpe_ratio=0.8,
        max_drawdown=-12.0,
        number_of_trades=7,
        winrate=42.0,
        profit_factor=1.2,
        plot="<html>plot</html>",
    )

    resp = await database_client.get("/api/database/list_backtest_results")
    assert resp.status_code == 200
    payload = resp.json()
    assert payload and payload[0]["return"] == 4.2
    assert payload[0]["number_of_trades"] == 7
    assert payload[0]["plot"] == "<html>plot</html>"


@pytest.mark.anyio
async def test_backtest_results_search_and_delete(database_client, db_session):
    from_date = _dt(2024, 1, 1)
    to_date = _dt(2024, 2, 1)

    result = await db_service.add_backtest_result(
        session=db_session,
        name="result-search",
        source="Binance",
        symbol="ETH/USDT",
        timeframe="4h",
        from_date=from_date,
        to_date=to_date,
        strategy="SMA strategy",
        strat_params={"window": 20},
        results_json={},
    )

    search_payload = {
        "symbols": ["ETH/USDT"],
        "strategies": ["SMA strategy"],
        "timeframes": ["4h"],
    }
    search_resp = await database_client.post(
        "/api/database/search_backtest_results",
        json=search_payload,
    )
    assert search_resp.status_code == 200
    data = search_resp.json()
    assert len(data) == 1 and data[0]["symbol"] == "ETH/USDT"

    delete_resp = await database_client.request(
        "DELETE",
        "/api/database/delete_backtest_results",
        json={"result_ids": [result.id]},
    )
    assert delete_resp.status_code == 200
    assert delete_resp.json()["deleted_count"] == 1
