"""Backtest page handlers mirroring download workflow with strategy parameters support."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from PySide6.QtCore import Qt, Slot, QJsonDocument, QDateTime, QTime, QTimeZone
from PySide6.QtGui import QStandardItemModel
from PySide6.QtWidgets import QInputDialog
from pydantic import ValidationError

import ccxt
import constants
from gui.input_validation import DownloadConfigForm, validate_config_name
from utils import logger
from utils.datetime_utils import format_datetime_string, parse_datetime_string


class BacktestPageHandler:
    """Handle GUI interactions, configuration CRUD, and task feedback for backtests."""

    def __init__(self, main_window) -> None:
        """Initialize handlers and prime GUI widgets for backtest workflows."""
        self.window = main_window
        self._last_log_type = [None]
        self._setup_source_controls()
        self._setup_strategy_controls()
        self._setup_datetime_controls()
        self.window.network_client.list_backtest_configurations(tag="bt_combo_box")

    # ------------------------------------------------------------------
    # UI PREPARATION
    # ------------------------------------------------------------------
    def _setup_source_controls(self) -> None:
        """Configure source selectors and bind change handlers."""
        self.window.bt_source_combo_box.clear()
        self.window.bt_source_combo_box.addItem("Select data source...")
        model = self.window.bt_source_combo_box.model()
        if isinstance(model, QStandardItemModel):
            placeholder = model.item(0)
            if placeholder:
                placeholder.setEnabled(False)
        self.window.bt_source_combo_box.addItems(constants.DATA_SOURCES)
        self.window.bt_source_combo_box.setCurrentIndex(0)
        self.window.bt_source_combo_box.currentTextChanged.connect(self.bt_source_changed)

        self.window.bt_type_combo_box.clear()
        self.window.bt_type_combo_box.setDisabled(True)
        self.window.bt_type_label.setDisabled(True)

    def _setup_strategy_controls(self) -> None:
        """Populate the strategy combo box with registry entries."""
        combo = self.window.bt_strategy_combo_box
        combo.clear()
        combo.addItem("Select strategy...")
        model = combo.model()
        if isinstance(model, QStandardItemModel):
            placeholder = model.item(0)
            if placeholder:
                placeholder.setEnabled(False)
        combo.addItems(constants.STRATEGY_LIST)
        combo.setCurrentIndex(0)

    def _setup_datetime_controls(self) -> None:
        """Align datetime edits with UTC defaults and validation rules."""
        for dt_edit in (self.window.bt_from_datetime_edit, self.window.bt_to_datetime_edit):
            dt_edit.setDisplayFormat(constants.GUI_DATETIME_FORMAT)
            dt_edit.setTimeZone(QTimeZone.utc())
            dt_edit.setMinimumTime(QTime(0, 0, 0))
            dt_edit.setMaximumTime(QTime(23, 59, 59))
            dt_edit.setDate(QDateTime.currentDateTimeUtc().date())
            dt_edit.setTime(QTime(0, 0, 0))

    # ------------------------------------------------------------------
    # HELPERS
    # ------------------------------------------------------------------
    def _reset_log_state(self, *, new_section: bool = False) -> None:
        """Clear progress tracking and optionally insert a blank separator."""
        if new_section and self.window.bt_status_text_browser.toPlainText():
            self.window.bt_status_text_browser.append("")
        self._last_log_type[0] = None

    @staticmethod
    def _datetime_edit_to_string(dt_edit) -> str:
        """Convert a ``QDateTimeEdit`` value into the canonical UTC string."""
        qdt = dt_edit.dateTime().toUTC()
        msecs = qdt.toMSecsSinceEpoch()
        py_dt = datetime.fromtimestamp(msecs / 1000, tz=timezone.utc)
        return format_datetime_string(py_dt)

    @staticmethod
    def _string_to_qdatetime(value: str) -> QDateTime:
        """Convert a stored datetime string into a UTC ``QDateTime``."""
        dt = parse_datetime_string(value)
        msecs = int(dt.timestamp() * 1000)
        qdt = QDateTime.fromMSecsSinceEpoch(msecs, Qt.TimeSpec.UTC)
        qdt.setTimeZone(QTimeZone.utc())
        return qdt

    def _set_datetime_edit_value(self, dt_edit, value: str) -> None:
        """Set a ``QDateTimeEdit`` safely from persisted values or fallbacks."""
        if not value:
            fallback = QDateTime.currentDateTimeUtc()
            fallback.setTimeZone(QTimeZone.utc())
            dt_edit.setDateTime(fallback)
            return
        try:
            dt_edit.setDateTime(self._string_to_qdatetime(value))
        except ValueError:
            fallback = QDateTime.currentDateTimeUtc()
            fallback.setTimeZone(QTimeZone.utc())
            dt_edit.setDateTime(fallback)

    def _parse_strategy_params(self) -> Dict[str, Any]:
        """Parse JSON strategy parameters from the text edit widget."""
        raw_value = self.window.bt_strat_param_text_edit.toPlainText().strip()
        if not raw_value:
            return {}
        try:
            parsed = json.loads(raw_value)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Strategy parameters must be valid JSON: {exc.msg}") from exc
        if not isinstance(parsed, dict):
            raise ValueError("Strategy parameters JSON must describe an object (key/value pairs).")
        return parsed

    def _get_selected_strategy(self) -> Optional[str]:
        """Return the currently selected strategy name, or ``None`` if missing."""
        strategy = self.window.bt_strategy_combo_box.currentText().strip()
        if not strategy or strategy == "Select strategy...":
            return None
        return strategy

    # ------------------------------------------------------------------
    # CONFIGURATION ACTIONS
    # ------------------------------------------------------------------
    def bt_load_button_clicked(self) -> None:
        """Load the selected backtest configuration via the network client."""
        selected_name = self.window.bt_config_combo_box.currentText().strip()
        if not selected_name:
            logger.log_error_to_status_browser(
                self.window.bt_status_text_browser,
                "Please select a configuration to load.",
            )
            return
        logger.log_action_to_status_browser(
            self.window.bt_status_text_browser,
            f"Loading configuration '{selected_name}'...",
        )
        self.window.network_client.get_backtest_configuration(selected_name)

    def bt_save_conf_button_clicked(self) -> None:
        """Validate inputs, collect strategy params, and persist a configuration.

        The handler mirrors the download configuration flow but additionally ensures a
        strategy is chosen and that strategy parameters parse as JSON. After all
        validation (pydantic form, asset-type rules, user-provided name) succeeds, the
        payload is passed to the network client so the FastAPI backend can store it.
        Any validation issue surfaces inline within the status browser.
        """
        source = self.window.bt_source_combo_box.currentText().strip()
        symbol = self.window.bt_symbol_text_edit.toPlainText().strip()
        timeframe = self.window.bt_timef_text_edit.toPlainText().strip()
        from_datetime_str = self._datetime_edit_to_string(self.window.bt_from_datetime_edit)
        to_datetime_str = self._datetime_edit_to_string(self.window.bt_to_datetime_edit)
        asset_type = self.window.bt_type_combo_box.currentText().strip() or None
        strategy = self._get_selected_strategy()
        if strategy is None:
            self._reset_log_state(new_section=True)
            logger.log_error_to_status_browser(
                self.window.bt_status_text_browser,
                "❌ Validation Error:\n\n  • strategy: Please select a strategy before saving.",
            )
            return

        try:
            strategy_params = self._parse_strategy_params()
        except ValueError as exc:
            self._reset_log_state(new_section=True)
            logger.log_error_to_status_browser(
                self.window.bt_status_text_browser,
                f"❌ Strategy parameters error:\n\n  • {exc}",
            )
            return

        try:
            form_data = DownloadConfigForm(
                source=source,
                symbol=symbol,
                timeframe=timeframe,
                from_date=from_datetime_str,
                to_date=to_datetime_str,
                asset_type=asset_type,
            )
            form_data.validate_date_range()
            form_data.validate_asset_type_for_source()
            form_data.parse_symbol_entries()
            form_data.parse_timeframe_entries()
        except (ValidationError, ValueError) as exc:
            self._report_validation_error(exc)
            return

        text, ok = QInputDialog.getText(
            self.window,
            "Configuration Name",
            "Enter a name for this backtest configuration:",
            text=f"{source}_{symbol}_{timeframe}",
        )
        if not ok or not text:
            return

        try:
            config_name = validate_config_name(text)
        except ValueError as exc:
            self._reset_log_state(new_section=True)
            logger.log_error_to_status_browser(
                self.window.bt_status_text_browser,
                f"❌ Validation Error:\n\n  • name: {exc}",
            )
            return

        self._reset_log_state(new_section=True)
        logger.log_action_to_status_browser(
            self.window.bt_status_text_browser,
            f"Saving configuration '{config_name}'...",
        )

        self.window.network_client.save_backtest_config(
            name=config_name,
            source=form_data.source,
            symbol=form_data.symbol,
            timeframe=form_data.timeframe,
            from_date=form_data.from_date,
            to_date=form_data.to_date,
            asset_type=form_data.asset_type,
            strategy=strategy,
            strat_params=strategy_params,
        )

    def _report_validation_error(self, exc: Exception) -> None:
        """Log a validation error summary in the status browser."""
        self._reset_log_state(new_section=True)
        if isinstance(exc, ValidationError):
            problems = []
            for error in exc.errors():
                field = error['loc'][0] if error.get('loc') else 'unknown'
                problems.append(f"  • {field}: {error['msg']}")
            text = "\n".join(problems)
        else:
            text = f"  • {exc}"
        logger.log_error_to_status_browser(
            self.window.bt_status_text_browser,
            f"❌ Validation Error:\n\n{text}",
        )

    # ------------------------------------------------------------------
    # RUN BACKTEST
    # ------------------------------------------------------------------
    def bt_run_backtest_button_clicked(self) -> None:
        """Validate inputs and schedule one or more backtests via the server.

        This routine orchestrates the multi-dimensional backtest request: symbols and
        timeframes are expanded into combinations, strategy metadata is injected, and the
        task manager is notified via the REST client. GUI controls are temporarily
        disabled to prevent concurrent submissions, and the status browser receives a
        detailed summary of what will run plus live polling instructions.
        """
        self.block_gui_before_backtest()

        source = self.window.bt_source_combo_box.currentText().strip()
        symbol = self.window.bt_symbol_text_edit.toPlainText().strip()
        timeframe = self.window.bt_timef_text_edit.toPlainText().strip()
        from_datetime_str = self._datetime_edit_to_string(self.window.bt_from_datetime_edit)
        to_datetime_str = self._datetime_edit_to_string(self.window.bt_to_datetime_edit)
        asset_type = self.window.bt_type_combo_box.currentText().strip() or None
        strategy = self._get_selected_strategy()

        try:
            strategy_params = self._parse_strategy_params()
        except ValueError as exc:
            self._reset_log_state(new_section=True)
            logger.log_error_to_status_browser(
                self.window.bt_status_text_browser,
                f"❌ Strategy parameters error:\n\n  • {exc}",
            )
            self.unblock_gui_after_backtest()
            return

        try:
            form_data = DownloadConfigForm(
                source=source,
                symbol=symbol,
                timeframe=timeframe,
                from_date=from_datetime_str,
                to_date=to_datetime_str,
                asset_type=asset_type,
            )
            form_data.validate_date_range()
            form_data.validate_asset_type_for_source()
            symbols_list = form_data.parse_symbol_entries()
            timeframes_list = form_data.parse_timeframe_entries()
        except (ValidationError, ValueError) as exc:
            self._report_validation_error(exc)
            self.unblock_gui_after_backtest()
            return

        if strategy is None:
            self._reset_log_state(new_section=True)
            logger.log_error_to_status_browser(
                self.window.bt_status_text_browser,
                "❌ Validation Error:\n\n  • strategy: Please select a strategy before running.",
            )
            self.unblock_gui_after_backtest()
            return

        total_jobs = len(symbols_list) * len(timeframes_list)
        symbol_preview = ", ".join(symbols_list[:3])
        if len(symbols_list) > 3:
            symbol_preview += f", … (+{len(symbols_list) - 3})"
        timeframe_preview = ", ".join(timeframes_list[:3])
        if len(timeframes_list) > 3:
            timeframe_preview += f", … (+{len(timeframes_list) - 3})"

        self._reset_log_state(new_section=True)
        logger.log_action_to_status_browser(
            self.window.bt_status_text_browser,
            "Starting backtest for "
            f"{len(symbols_list)} symbol(s) × {len(timeframes_list)} timeframe(s) ({total_jobs} combinations).",
        )
        logger.log_info_to_status_browser(
            self.window.bt_status_text_browser,
            f"Symbols: {symbol_preview}\nTimeframes: {timeframe_preview}",
        )
        logger.log_info_to_status_browser(
            self.window.bt_status_text_browser,
            f"Strategy: {strategy}",
        )
        logger.log_info_to_status_browser(
            self.window.bt_status_text_browser,
            "⏳ Backtest started...\nStatus: Running (polling every 2 seconds)",
        )

        self.window.network_client.run_backtest(
            source=form_data.source,
            symbols=symbols_list,
            timeframes=timeframes_list,
            from_date=form_data.from_date,
            to_date=form_data.to_date,
            asset_type=form_data.asset_type,
            strategy=strategy,
            strat_params=strategy_params,
        )

    def block_gui_before_backtest(self) -> None:
        """Disable buttons that could conflict with a running backtest."""
        self.window.bt_run_bt_button.setEnabled(False)
        self.window.bt_save_conf_button.setEnabled(False)
        self.window.bt_load_button.setEnabled(False)
        self.window.imenu_settings_button.setEnabled(False)
        self.window.tmenu_settings_button.setEnabled(False)

    def unblock_gui_after_backtest(self) -> None:
        """Re-enable buttons after backtest completion or failure."""
        self.window.bt_run_bt_button.setEnabled(True)
        self.window.bt_save_conf_button.setEnabled(True)
        self.window.bt_load_button.setEnabled(True)
        self.window.imenu_settings_button.setEnabled(True)
        self.window.tmenu_settings_button.setEnabled(True)

    # ------------------------------------------------------------------
    # SOURCE CHANGES
    # ------------------------------------------------------------------
    def bt_source_changed(self) -> None:
        """Reconfigure asset-type controls based on the chosen data source.

        Investing.com and DukasCopy require an explicit asset type, so the combo box
        and label are enabled and populated dynamically. CCXT exchanges instead trigger
        a lightweight capability check that preloads timeframe metadata, helping users
        spot invalid selections earlier.
        """
        selected_source = self.window.bt_source_combo_box.currentText()
        if selected_source == "Investing.com":
            self.window.bt_type_combo_box.setDisabled(False)
            self.window.bt_type_label.setDisabled(False)
            self.window.bt_type_combo_box.clear()
            self.window.bt_type_combo_box.addItems(constants.INVESTPY_ASSETS_MAP.keys())
        elif selected_source == "DukasCopy Bank":
            self.window.bt_type_combo_box.setDisabled(False)
            self.window.bt_type_label.setDisabled(False)
            self.window.bt_type_combo_box.clear()
            self.window.bt_type_combo_box.addItems(constants.DUKASCOPY_ASSETS_TYPES.keys())
        else:
            self.window.bt_type_combo_box.setDisabled(True)
            self.window.bt_type_label.setDisabled(True)
            self.window.bt_type_combo_box.clear()
            self.window.bt_type_combo_box.setCurrentIndex(-1)
            try:
                exchange = getattr(ccxt, constants.SOURCE_MAPPING[selected_source.lower().strip()])
                _ = exchange().timeframes.keys()  # Trigger ccxt metadata load
            except Exception:
                pass

    # ------------------------------------------------------------------
    # NETWORK RESPONSES
    # ------------------------------------------------------------------
    @Slot(QJsonDocument)
    def on_bt_config_saved(self, data: QJsonDocument) -> None:
        """Handle successful save responses and refresh combo box entries."""
        payload: dict = data.toVariant()
        config_name = payload.get('name', 'N/A')
        self.window.bt_status_text_browser.append("Configuration saved successfully.")
        if self.window.bt_config_combo_box.findText(config_name) == -1:
            self.window.bt_config_combo_box.addItem(config_name)
        self.window.network_client.list_backtest_configurations(tag="bt_combo_box")

    @Slot(QJsonDocument)
    def on_bt_configs_listed(self, data: QJsonDocument) -> None:
        """Populate the config combo box with server-provided entries."""
        entries: List[dict] = data.toVariant()
        self.window.bt_config_combo_box.clear()
        for cfg in entries:
            name = cfg.get('name', '').strip()
            if name:
                self.window.bt_config_combo_box.addItem(name)

    @Slot(QJsonDocument)
    def on_bt_config_loaded(self, data: QJsonDocument) -> None:
        """Fill backtest form widgets with a configuration payload."""
        cfg: dict = data.toVariant()
        source = cfg.get('source', '')
        idx = self.window.bt_source_combo_box.findText(source)
        if idx >= 0:
            self.window.bt_source_combo_box.setCurrentIndex(idx)
        elif source:
            self.window.bt_source_combo_box.addItem(source)
            self.window.bt_source_combo_box.setCurrentText(source)

        self.window.bt_symbol_text_edit.setPlainText(cfg.get('symbol', ''))
        self.window.bt_timef_text_edit.setPlainText(cfg.get('timeframe', ''))

        asset_type = cfg.get('asset_type')
        if asset_type:
            idx = self.window.bt_type_combo_box.findText(asset_type)
            if idx >= 0:
                self.window.bt_type_combo_box.setCurrentIndex(idx)
            else:
                self.window.bt_type_combo_box.addItem(asset_type)
                self.window.bt_type_combo_box.setCurrentText(asset_type)
        else:
            self.window.bt_type_combo_box.setCurrentIndex(-1)

        self._set_datetime_edit_value(self.window.bt_from_datetime_edit, cfg.get('from_date', ''))
        self._set_datetime_edit_value(self.window.bt_to_datetime_edit, cfg.get('to_date', ''))

        strat_params = cfg.get('strat_params') or {}
        self.window.bt_strat_param_text_edit.setPlainText(json.dumps(strat_params, indent=2))

        strategy = cfg.get('strategy')
        combo = self.window.bt_strategy_combo_box
        if strategy:
            idx = combo.findText(strategy)
            if idx == -1:
                combo.addItem(strategy)
                idx = combo.count() - 1
            combo.setCurrentIndex(idx)
        else:
            combo.setCurrentIndex(0)

        name = cfg.get('name', 'N/A')
        self.window.bt_status_text_browser.append(f"Loaded configuration: {name}")

    @Slot(QJsonDocument)
    def on_bt_backtest_progress(self, data: QJsonDocument) -> None:
        """Render backtest progress updates in the status browser.

        The task manager periodically emits JSON payloads describing human-readable
        messages and row counts. This slot formats those into a single line so the
        log alternates between action, info, and progress styles without duplicating
        messaging logic across pages.
        """
        payload: dict = data.toVariant()
        progress_message = payload.get('progress_message', '')
        rows = payload.get('rows_fetched')
        status = payload.get('status', 'unknown')
        parts: List[str] = []
        if progress_message:
            parts.append(progress_message)
        if rows:
            parts.append(f"({rows} rows)")
        progress_text = " ".join(parts) if parts else f"Status: {status}"
        logger.log_progress_to_status_browser(
            self.window.bt_status_text_browser,
            progress_text,
            self._last_log_type,
        )

    @Slot(QJsonDocument)
    def on_bt_backtest_completed(self, data: QJsonDocument) -> None:
        """Summarize completion stats and log successes/failures.

        Upon completion the backend returns a structured payload describing each
        symbol/timeframe result plus a summary aggregate. The handler formats that into
        a readable report (success table, failure table) so users can quickly review
        what ran without drilling into raw JSON.
        """
        payload: dict = data.toVariant()
        result = payload.get('result', {}) or {}
        summary = result.get('summary', {}) or {}
        items = result.get('items', []) or []
        failures = result.get('failures', []) or []

        lines: List[str] = [
            "✓ Backtest completed successfully!",
            f"Combinations: {summary.get('successful', len(items))} succeeded / "
            f"{summary.get('failed', len(failures))} failed",
        ]

        if items:
            lines.append("--- Successful backtests ---")
            for item in items:
                lines.append(
                    " | ".join(
                        [
                            f"Symbol: {item.get('symbol', 'N/A')}",
                            f"Timeframe: {item.get('timeframe', 'N/A')}",
                            f"Result: {item.get('status', 'ok')}",
                        ]
                    )
                )

        if failures:
            lines.append("--- Failed backtests ---")
            for failure in failures:
                lines.append(
                    f"Symbol: {failure.get('symbol', 'N/A')} | "
                    f"Timeframe: {failure.get('timeframe', 'N/A')} | "
                    f"Error: {failure.get('error', 'Unknown error')}"
                )

        self._reset_log_state(new_section=True)
        logger.log_success_to_status_browser(
            self.window.bt_status_text_browser,
            "\n".join(lines) + "\n",
        )
        self.unblock_gui_after_backtest()

    @Slot(str)
    def on_bt_backtest_failed(self, error_message: str) -> None:
        """Handle failures by logging and re-enabling backtest controls."""
        self._reset_log_state(new_section=True)
        logger.log_error_to_status_browser(
            self.window.bt_status_text_browser,
            f"Backtest failed!\nError: {error_message}",
        )
        self.unblock_gui_after_backtest()
