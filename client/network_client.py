from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from PySide6.QtCore import QObject, Signal, QUrl, QByteArray, QJsonDocument, QTimer
import json
from typing import Any, Dict, List, Optional


class NetworkClient(QObject):
    """Qt-based HTTP client that mirrors the FastAPI surface.

    The client centralizes every GUI-originated API request, attaches the
    authentication headers expected by the FastAPI server, and normalizes all
    responses into Qt signals.  Doing so keeps widgets free of networking code
    and ensures long-running tasks (downloads/backtests) are polled and
    reported in a consistent way across the application.
    """

    # General/server
    server_status_received = Signal(QJsonDocument)
    server_tasks_overview_received = Signal(QJsonDocument)
    database_reloaded = Signal(QJsonDocument)
    error_occurred = Signal(str)

    # Download configurations / data
    dl_config_saved = Signal(QJsonDocument)
    dl_config_loaded = Signal(QJsonDocument)
    dl_configs_listed_for_combo = Signal(QJsonDocument)
    dv_configs_listed_for_table = Signal(QJsonDocument)
    dv_data_listed_for_table = Signal(QJsonDocument)
    dv_configs_deleted = Signal(QJsonDocument)
    dv_data_deleted = Signal(QJsonDocument)
    bt_configs_listed_for_table = Signal(QJsonDocument)
    bt_configs_deleted = Signal(QJsonDocument)
    bt_config_saved = Signal(QJsonDocument)
    bt_config_loaded = Signal(QJsonDocument)
    bt_configs_listed_for_combo = Signal(QJsonDocument)
    bt_results_listed_for_table = Signal(QJsonDocument)
    results_results_listed = Signal(QJsonDocument)
    results_results_deleted = Signal(QJsonDocument)
    bt_backtest_progress = Signal(QJsonDocument)
    bt_backtest_completed = Signal(QJsonDocument)
    bt_backtest_failed = Signal(str)

    # Download task lifecycle
    dl_download_progress = Signal(QJsonDocument)
    dl_download_completed = Signal(QJsonDocument)
    dl_download_failed = Signal(str)

    def __init__(self, host: str, port: int, auth_token: str):
        super().__init__()
        """Initialize the network layer and periodic polling timers.

        Args:
            host: Hostname or IP address where the FastAPI server listens.
            port: TCP port on which the HTTP API is exposed.
            auth_token: Bearer token injected into every request.

        Notes:
            Two ``QTimer`` instances are created to periodically poll task
            status endpoints for downloads and backtests.  Polling is only
            active while there is a server task ID to track.
        """
        self.network_manager = QNetworkAccessManager(self)
        self.network_manager.finished.connect(self.response_router)

        self.auth_token = auth_token
        self.base_url = f"http://{host}:{port}"

        # Polling timers for long-running tasks
        self.download_status_timer = QTimer(self)
        self.download_status_timer.timeout.connect(self._poll_download_status)
        self.active_download_task_id: Optional[str] = None

        self.backtest_status_timer = QTimer(self)
        self.backtest_status_timer.timeout.connect(self._poll_backtest_status)
        self.active_backtest_task_id: Optional[str] = None

    # ---- Server status API ----
    def get_server_tasks_overview(self) -> None:
        """Request a snapshot of every task currently tracked by the server.

        Returns:
            None: The reply is handled asynchronously via
                ``server_tasks_overview_received``.
        """
        request = self._build_request(endpoint="/api/status/tasks/overview")
        self.network_manager.get(request)
    
    def get_server_status(self) -> None:
        """Fetch high-level server information such as uptime and version."""
        request = self._build_request(endpoint="/api/status/server")
        self.network_manager.get(request)

    def reload_database(self) -> None:
        """Request a hot reload of the database engine configuration.

        Returns:
            None: ``database_reloaded`` fires when the server acknowledges the
                reload.
        """
        request = self._build_request(endpoint="/api/database/reload_database")
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        self.network_manager.post(request, QByteArray())

    # ---- Download configuration/data management ----
    def list_download_configurations(self, tag: str = "dl_combo_box") -> None:
        """Fetch download configurations and tag the request for routing.

        Args:
            tag: Marker stored in the request so ``response_router`` knows
                whether to emit combo-box or table signals.
        """
        request = self._build_request(endpoint="/api/database/list_download_configurations")
        request.setAttribute(QNetworkRequest.Attribute.User, tag)
        self.network_manager.get(request)

    def list_backtest_configurations(self, tag: str = "bt_table") -> None:
        """Fetch saved backtest configurations for combo boxes or tables.

        Args:
            tag: Marker indicating which signal should be emitted once the
                response arrives.
        """
        request = self._build_request(endpoint="/api/database/list_backtest_configurations")
        request.setAttribute(QNetworkRequest.Attribute.User, tag)
        self.network_manager.get(request)

    def list_backtest_results(self) -> None:
        """Request every stored backtest run summary for GUI display."""
        request = self._build_request(endpoint="/api/database/list_backtest_results")
        self.network_manager.get(request)

    def search_backtest_results(
        self,
        *,
        symbols: Optional[List[str]] = None,
        strategies: Optional[List[str]] = None,
        timeframes: Optional[List[str]] = None,
    ) -> None:
        """Fetch backtest results filtered by the provided lists.

        Args:
            symbols: Optional collection of symbols selected in the results
                filter row.
            strategies: Optional list of strategy names to include.
            timeframes: Optional list of candle resolutions (``1m``, ``4h``,
                etc.).

        Returns:
            None: ``results_results_listed`` emits once the response arrives
            so the results table can be refreshed.
        """

        payload: Dict[str, Any] = {}
        if symbols:
            payload["symbols"] = symbols
        if strategies:
            payload["strategies"] = strategies
        if timeframes:
            payload["timeframes"] = timeframes

        json_data = QByteArray(json.dumps(payload).encode("utf-8"))
        request = self._build_request(endpoint="/api/database/search_backtest_results")
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        self.network_manager.post(request, json_data)

    def list_downloaded_data(self) -> None:
        """Retrieve metadata about downloaded datasets for the data grid."""
        request = self._build_request(endpoint="/api/database/list_downloaded_data")
        self.network_manager.get(request)

    def get_download_configuration(self, config_name: str) -> None:
        """Load a specific download configuration for editing.

        Args:
            config_name: Primary key/name of the configuration to fetch.
        """
        request = self._build_request(
            endpoint=f"/api/database/get_download_configuration_by_name?config_name={config_name}"
        )
        self.network_manager.get(request)

    def get_backtest_configuration(self, config_name: str) -> None:
        """Load a saved backtest configuration for the GUI forms.

        Args:
            config_name: Primary key/name of the configuration to fetch.
        """
        request = self._build_request(
            endpoint=f"/api/database/get_backtest_configuration_by_name?config_name={config_name}"
        )
        self.network_manager.get(request)

    def save_download_config(
        self,
        name: str,
        source: str,
        symbol: str,
        timeframe: str,
        from_date: str,
        to_date: str,
        asset_type: Optional[str] = None,
    ) -> None:
        """Persist a download configuration from the GUI form.

        Args:
            name: Friendly identifier shown throughout the UI.
            source: Data provider (e.g., Yahoo, ccxt exchange).
            symbol: Asset symbol to download.
            timeframe: Candle resolution (e.g., ``1m``).
            from_date: Inclusive start date in ISO format.
            to_date: Inclusive end date in ISO format.
            asset_type: Optional hint for providers requiring markets (spot,
                futures, FX, etc.).
        """
        data = {
            "name": name,
            "source": source,
            "symbol": symbol,
            "timeframe": timeframe,
            "from_date": from_date,
            "to_date": to_date,
        }
        if asset_type is not None:
            data["asset_type"] = asset_type

        json_data = QByteArray(json.dumps(data).encode("utf-8"))
        request = self._build_request(endpoint="/api/database/add_download_configuration")
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        self.network_manager.post(request, json_data)

    def save_backtest_config(
        self,
        name: str,
        source: str,
        symbol: str,
        timeframe: str,
        from_date: str,
        to_date: str,
        strategy: str,
        strat_params: Dict[str, Any],
        asset_type: Optional[str] = None,
    ) -> None:
        """Persist a backtest configuration from the GUI form.

        Args:
            name: Friendly identifier shown throughout the UI.
            source: Data provider (matches download source).
            symbol: Asset symbol to analyze.
            timeframe: Candle resolution (e.g., ``1h``).
            from_date: Inclusive start date in ISO format.
            to_date: Inclusive end date in ISO format.
            strategy: Name of the registered Backtesting.py strategy.
            strat_params: Dictionary of keyword arguments forwarded to the
                strategy class.
            asset_type: Optional hint for providers requiring markets.
        """
        data: Dict[str, Any] = {
            "name": name,
            "source": source,
            "symbol": symbol,
            "timeframe": timeframe,
            "from_date": from_date,
            "to_date": to_date,
            "strategy": strategy,
            "strat_params": strat_params,
        }
        if asset_type is not None:
            data["asset_type"] = asset_type

        json_data = QByteArray(json.dumps(data).encode("utf-8"))
        request = self._build_request(endpoint="/api/database/add_backtest_configuration")
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        self.network_manager.post(request, json_data)

    def delete_download_configurations(self, config_ids: list[int]) -> None:
        """Delete multiple download configurations in a single request.

        Args:
            config_ids: Primary key values selected in the GUI table.
        """
        data = {"config_ids": config_ids}
        json_data = QByteArray(json.dumps(data).encode("utf-8"))

        request = self._build_request(endpoint="/api/database/delete_download_configurations")
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        self.network_manager.sendCustomRequest(request, b"DELETE", json_data)

    def delete_backtest_configurations(self, config_ids: list[int]) -> None:
        """Delete multiple backtest configurations in a single request.

        Args:
            config_ids: Primary key values selected in the GUI table.
        """
        data = {"config_ids": config_ids}
        json_data = QByteArray(json.dumps(data).encode("utf-8"))

        request = self._build_request(endpoint="/api/database/delete_backtest_configurations")
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        self.network_manager.sendCustomRequest(request, b"DELETE", json_data)

    def delete_downloaded_data(self, data_ids: list[int]) -> None:
        """Delete metadata entries referencing downloaded datasets.

        Args:
            data_ids: Primary key values selected in the GUI table.
        """
        data = {"data_ids": data_ids}
        json_data = QByteArray(json.dumps(data).encode("utf-8"))

        request = self._build_request(endpoint="/api/database/delete_downloaded_data")
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        self.network_manager.sendCustomRequest(request, b"DELETE", json_data)

    def delete_backtest_results(self, result_ids: list[int]) -> None:
        """Delete stored backtest results by ID.

        Args:
            result_ids: Primary key values gathered from the selected table
                rows.

        Returns:
            None: ``results_results_deleted`` emits when the server confirms
            the deletion so the GUI can clear the rows.
        """

        data = {"result_ids": result_ids}
        json_data = QByteArray(json.dumps(data).encode("utf-8"))

        request = self._build_request(endpoint="/api/database/delete_backtest_results")
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        self.network_manager.sendCustomRequest(request, b"DELETE", json_data)

    # ---- Download flow ----
    def download_data(
        self,
        source: str,
        symbols: List[str],
        timeframes: List[str],
        from_date: str,
        to_date: str,
        asset_type: Optional[str] = None,
    ) -> None:
        """Kick off a download task and rely on polling for progress.

        Args:
            source: Data provider to use for the download.
            symbols: Collection of asset identifiers selected in the GUI.
            timeframes: Candle resolutions to fetch for each symbol.
            from_date: Inclusive start date in ISO format.
            to_date: Inclusive end date in ISO format.
            asset_type: Optional provider-specific market hint.
        """
        data = {
            "source": source,
            "symbols": symbols,
            "timeframes": timeframes,
            "from_date": from_date,
            "to_date": to_date,
        }
        if asset_type is not None:
            data["asset_type"] = asset_type

        json_data = QByteArray(json.dumps(data).encode("utf-8"))
        request = self._build_request(endpoint="/api/download/data")
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        self.network_manager.post(request, json_data)

    def run_backtest(
        self,
        source: str,
        symbols: List[str],
        timeframes: List[str],
        from_date: str,
        to_date: str,
        strategy: str,
        strat_params: Dict[str, Any],
        asset_type: Optional[str] = None,
    ) -> None:
        """Kick off a backtest task and rely on polling for progress.

        Args:
            source: Data provider to use for the backtest dataset.
            symbols: Collection of asset identifiers selected in the GUI.
            timeframes: Candle resolutions to evaluate.
            from_date: Inclusive start date in ISO format.
            to_date: Inclusive end date in ISO format.
            strategy: Name of the registered strategy to run.
            strat_params: Keyword arguments forwarded to the strategy class.
            asset_type: Optional provider-specific market hint.
        """
        data: Dict[str, Any] = {
            "source": source,
            "symbols": symbols,
            "timeframes": timeframes,
            "from_date": from_date,
            "to_date": to_date,
            "strategy": strategy,
            "strat_params": strat_params,
        }
        if asset_type is not None:
            data["asset_type"] = asset_type

        json_data = QByteArray(json.dumps(data).encode("utf-8"))
        request = self._build_request(endpoint="/api/backtest/run")
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        self.network_manager.post(request, json_data)

    def get_download_status(self, task_id: str) -> None:
        """Fetch the most recent status payload for a download task.

        Args:
            task_id: Identifier assigned by the server when the task started.
        """
        request = self._build_request(endpoint=f"/api/download/status/{task_id}")
        self.network_manager.get(request)

    def get_backtest_status(self, task_id: str) -> None:
        """Fetch the most recent status payload for a backtest task.

        Args:
            task_id: Identifier assigned by the server when the task started.
        """
        request = self._build_request(endpoint=f"/api/backtest/status/{task_id}")
        self.network_manager.get(request)

    def _poll_download_status(self) -> None:
        """Invoke the download status endpoint while a task is active."""
        if self.active_download_task_id:
            self.get_download_status(self.active_download_task_id)

    def _poll_backtest_status(self) -> None:
        """Invoke the backtest status endpoint while a task is active."""
        if self.active_backtest_task_id:
            self.get_backtest_status(self.active_backtest_task_id)

    def _start_download_polling(self, task_id: str, interval_ms: int = 2000) -> None:
        """Begin the periodic status refresh loop for download tasks.

        Args:
            task_id: Identifier issued by the server.
            interval_ms: Polling cadence in milliseconds.
        """
        self.active_download_task_id = task_id
        self.download_status_timer.start(interval_ms)

    def _stop_download_polling(self) -> None:
        """Stop the download polling timer and forget the task ID."""
        self.download_status_timer.stop()
        self.active_download_task_id = None

    def _start_backtest_polling(self, task_id: str, interval_ms: int = 2000) -> None:
        """Begin the periodic status refresh loop for backtest tasks.

        Args:
            task_id: Identifier issued by the server.
            interval_ms: Polling cadence in milliseconds.
        """
        self.active_backtest_task_id = task_id
        self.backtest_status_timer.start(interval_ms)

    def _stop_backtest_polling(self) -> None:
        """Stop the backtest polling timer and forget the task ID."""
        self.backtest_status_timer.stop()
        self.active_backtest_task_id = None

    # ---- Helpers ----
    def _build_request(self, endpoint: str) -> QNetworkRequest:
        """Create a ``QNetworkRequest`` with the bearer token header set.

        Args:
            endpoint: Relative API path (must start with ``/api``).

        Returns:
            QNetworkRequest: Ready-to-send request bound to the shared
            ``QNetworkAccessManager`` instance.
        """
        request = QNetworkRequest(QUrl(f"{self.base_url}{endpoint}"))
        request.setRawHeader(b"Authorization", f"Bearer {self.auth_token}".encode("utf-8"))
        return request

    # ---- Response routing ----
    def response_router(self, reply: QNetworkReply) -> None:
        """Map finished replies to Qt signals so widgets remain decoupled.

        Args:
            reply: The completed Qt reply object provided by
                ``QNetworkAccessManager``.

        Notes:
            The router inspects the request URL to decide which signal to emit
            and delegates complex branches (e.g., task polling) to helper
            methods.  Network errors short-circuit into ``error_occurred`` with
            the readable error string.
        """
        if reply.error() == QNetworkReply.NetworkError.NoError:
            data: QByteArray = reply.readAll()
            response_url = reply.url().toString()
            json_doc = QJsonDocument.fromJson(data)

            if "/api/status/tasks/overview" in response_url:
                self.server_tasks_overview_received.emit(json_doc)
            elif "/api/status/server" in response_url:
                self.server_status_received.emit(json_doc)
            elif "/api/database/reload_database" in response_url:
                self.database_reloaded.emit(json_doc)
            elif "/api/database/add_download_configuration" in response_url:
                self.dl_config_saved.emit(json_doc)
            elif "/api/database/add_backtest_configuration" in response_url:
                self.bt_config_saved.emit(json_doc)
            elif "/api/database/list_download_configurations" in response_url:
                self._handle_download_config_list(reply, json_doc)
            elif "/api/database/list_backtest_configurations" in response_url:
                self._handle_backtest_config_list(reply, json_doc)
            elif "/api/database/list_backtest_results" in response_url:
                self.bt_results_listed_for_table.emit(json_doc)
            elif "/api/database/search_backtest_results" in response_url:
                self.results_results_listed.emit(json_doc)
            elif "/api/database/list_downloaded_data" in response_url:
                self.dv_data_listed_for_table.emit(json_doc)
            elif "/api/database/delete_download_configurations" in response_url:
                self.dv_configs_deleted.emit(json_doc)
            elif "/api/database/delete_backtest_configurations" in response_url:
                self.bt_configs_deleted.emit(json_doc)
            elif "/api/database/delete_backtest_results" in response_url:
                self.results_results_deleted.emit(json_doc)
            elif "/api/database/delete_downloaded_data" in response_url:
                self.dv_data_deleted.emit(json_doc)
            elif "/api/database/get_download_configuration" in response_url:
                self.dl_config_loaded.emit(json_doc)
            elif "/api/database/get_backtest_configuration" in response_url:
                self.bt_config_loaded.emit(json_doc)
            elif "/api/download/data" in response_url and "/status/" not in response_url:
                self._handle_download_initiated(json_doc)
            elif "/api/download/status/" in response_url:
                self._handle_download_status(json_doc)
            elif "/api/backtest/run" in response_url and "/status/" not in response_url:
                self._handle_backtest_initiated(json_doc)
            elif "/api/backtest/status/" in response_url:
                self._handle_backtest_status(json_doc)
        else:
            self.error_occurred.emit(reply.errorString())

    def _handle_download_config_list(self, reply: QNetworkReply, json_doc: QJsonDocument) -> None:
        """Emit the proper signal after listing download configurations.

        Args:
            reply: Original reply object so the stored tag can be inspected.
            json_doc: Parsed payload to forward via the signal.
        """
        request_tag = reply.request().attribute(QNetworkRequest.Attribute.User)
        if request_tag == "dl_combo_box":
            self.dl_configs_listed_for_combo.emit(json_doc)
        elif request_tag == "dv_table":
            self.dv_configs_listed_for_table.emit(json_doc)
        else:
            self.dl_configs_listed_for_combo.emit(json_doc)

    def _handle_download_initiated(self, json_doc: QJsonDocument) -> None:
        """Start polling once the server acknowledges a download task.

        Args:
            json_doc: Response containing the ``task_id`` to monitor.
        """
        data_dict = json_doc.toVariant()
        task_id = data_dict.get("task_id")
        if task_id:
            self._start_download_polling(task_id)

    def _handle_download_status(self, json_doc: QJsonDocument) -> None:
        """Dispatch download status updates to success, failure, or progress signals.

        Args:
            json_doc: Latest polling response from the server.
        """
        data_dict = json_doc.toVariant()
        status = data_dict.get("status")

        if status == "completed":
            self._stop_download_polling()
            self.dl_download_completed.emit(json_doc)
        elif status == "failed":
            self._stop_download_polling()
            error_msg = data_dict.get("error_message", "Download failed")
            self.dl_download_failed.emit(error_msg)
        elif status in ("pending", "downloading", "running"):
            self.dl_download_progress.emit(json_doc)

    def _handle_backtest_config_list(self, reply: QNetworkReply, json_doc: QJsonDocument) -> None:
        """Emit the proper signal after listing backtest configurations.

        Args:
            reply: Original reply object so the stored tag can be inspected.
            json_doc: Parsed payload to forward via the signal.
        """
        request_tag = reply.request().attribute(QNetworkRequest.Attribute.User)
        if request_tag == "bt_combo_box":
            self.bt_configs_listed_for_combo.emit(json_doc)
        else:
            self.bt_configs_listed_for_table.emit(json_doc)

    def _handle_backtest_initiated(self, json_doc: QJsonDocument) -> None:
        """Start polling once the server acknowledges a backtest task.

        Args:
            json_doc: Response containing the ``task_id`` to monitor.
        """
        data_dict = json_doc.toVariant()
        task_id = data_dict.get("task_id")
        if task_id:
            self._start_backtest_polling(task_id)

    def _handle_backtest_status(self, json_doc: QJsonDocument) -> None:
        """Dispatch backtest status updates to success, failure, or progress signals.

        Args:
            json_doc: Latest polling response from the server.
        """
        data_dict = json_doc.toVariant()
        status = data_dict.get("status")

        if status == "completed":
            self._stop_backtest_polling()
            self.bt_backtest_completed.emit(json_doc)
        elif status == "failed":
            self._stop_backtest_polling()
            error_msg = data_dict.get("error_message", "Backtest failed")
            self.bt_backtest_failed.emit(error_msg)
        elif status in ("pending", "running"):
            self.bt_backtest_progress.emit(json_doc)
