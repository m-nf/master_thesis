"""FastAPI router tests for download/backtest endpoints."""

from datetime import datetime, timezone

import httpx
import pytest
from fastapi import FastAPI

from api.routers import backtest, download
from db.database import get_db
from services import backtest_service, download_service


def _iso(dt: datetime) -> str:
	"""Format the datetime into the API's expected string representation."""
	return dt.strftime("%d/%m/%Y %H:%M:%S")


@pytest.fixture()
def api_app(db_session) -> FastAPI:
	"""Instantiate a FastAPI app with download/backtest routers and overrides."""
	app = FastAPI()

	async def override_get_db():
		yield db_session

	app.dependency_overrides[get_db] = override_get_db
	app.include_router(download.router, prefix="/api/download")
	app.include_router(backtest.router, prefix="/api/backtest")
	return app


@pytest.fixture()
async def api_client(api_app: FastAPI):
	"""Yield an ``httpx`` client bound to the ASGI test app."""
	transport = httpx.ASGITransport(app=api_app)
	async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
		yield client


@pytest.mark.anyio
async def test_download_endpoint_triggers_background(monkeypatch, api_client, task_manager_stub):
	"""Verify downloads launch background tasks and expose their status."""
	async def fake_handle_data_download(**kwargs):
		return {
			"summary": {"total_rows": 3},
			"items": [],
		}

	monkeypatch.setattr(download_service, "handle_data_download", fake_handle_data_download)
	from_date = _iso(datetime(2024, 1, 1, tzinfo=timezone.utc))
	to_date = _iso(datetime(2024, 1, 2, tzinfo=timezone.utc))

	payload = {
		"source": "Binance",
		"symbols": ["BTC/USDT"],
		"timeframes": ["1h"],
		"from_date": from_date,
		"to_date": to_date,
	}

	response = await api_client.post("/api/download/data", json=payload)
	assert response.status_code == 202
	body = response.json()
	task_id = body["task_id"]
	assert body["status"] == "accepted"

	status_resp = await api_client.get(f"/api/download/status/{task_id}")
	assert status_resp.status_code == 200
	status_json = status_resp.json()
	assert status_json["task_id"] == task_id
	assert status_json["status"] == "completed"
	assert status_json["result"]["summary"]["total_rows"] == 3


@pytest.mark.anyio
async def test_backtest_endpoint_triggers_background(monkeypatch, api_client, task_manager_stub):
	"""Verify backtests launch background tasks and expose their status."""
	async def fake_run_backtests(**kwargs):
		return {"summary": {"runs": 1}}

	monkeypatch.setattr(backtest_service, "run_backtests", fake_run_backtests)
	from_date = _iso(datetime(2023, 5, 1, tzinfo=timezone.utc))
	to_date = _iso(datetime(2023, 5, 10, tzinfo=timezone.utc))

	payload = {
		"source": "Binance",
		"symbols": ["BTC/USDT"],
		"timeframes": ["4h"],
		"from_date": from_date,
		"to_date": to_date,
		"strategy": "SMA strategy",
		"strat_params": {"window": 14},
	}

	response = await api_client.post("/api/backtest/run", json=payload)
	assert response.status_code == 202
	body = response.json()
	task_id = body["task_id"]

	status_resp = await api_client.get(f"/api/backtest/status/{task_id}")
	assert status_resp.status_code == 200
	status_json = status_resp.json()
	assert status_json["status"] == "completed"
	assert status_json["result"] == {"summary": {"runs": 1}}
