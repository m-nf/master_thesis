"""
Download page handlers for main window.

Handles all download page functionality including configuration loading/saving,
download execution, and network response handling.
"""
from datetime import datetime, timezone

from PySide6.QtCore import Qt, Slot, QJsonDocument, QDateTime, QTime, QTimeZone
from PySide6.QtWidgets import QInputDialog
from PySide6.QtGui import QStandardItemModel
from pydantic import ValidationError

from gui.input_validation import DownloadConfigForm, validate_config_name
import constants
from utils import logger
from utils.datetime_utils import format_datetime_string, parse_datetime_string
import ccxt

class DownloadPageHandler:
    """Handler for download page UI interactions and network responses."""
    
    def __init__(self, main_window):
        """
        Initialize download page handler.
        
        Args:
            main_window: Reference to MainWindow instance for accessing UI elements
        """
        self.window = main_window
        # Track last log type to insert a blank line between different log categories
        self._last_log_type = [None]  # Use a mutable list for logger helpers
        # Populate data sources with a disabled placeholder as the first item
        self.window.dl_source_combo_box.clear()
        self.window.dl_source_combo_box.addItem("Select data source...")
        model = self.window.dl_source_combo_box.model()
        if isinstance(model, QStandardItemModel):
            item = model.item(0)
            if item:
                item.setEnabled(False)
        self.window.dl_source_combo_box.addItems(constants.DATA_SOURCES)
        self.window.dl_source_combo_box.setCurrentIndex(0)
        self.window.dl_source_combo_box.currentTextChanged.connect(self.dl_source_changed)

        # Ensure asset type combobox starts disabled and empty until source requires it
        self.window.dl_type_combo_box.clear()
        self.window.dl_type_combo_box.setDisabled(True)
        self.window.dl_type_label.setDisabled(True)
        self.window.network_client.list_download_configurations(tag="dl_combo_box")  # Populate download config combo box

        # Prepare UTC-aware defaults for the datetime edits with a 24h format and constrained time range
        for dt_edit in (self.window.dl_from_datetime_edit, self.window.dl_to_datetime_edit):
            dt_edit.setDisplayFormat(constants.GUI_DATETIME_FORMAT)
            dt_edit.setTimeZone(QTimeZone.utc())
            dt_edit.setMinimumTime(QTime(0, 0, 0))
            dt_edit.setMaximumTime(QTime(23, 59, 59))
            dt_edit.setDate(QDateTime.currentDateTimeUtc().date())  # current UTC date
            dt_edit.setTime(QTime(0, 0, 0))  # 00:00:00


    # ======================= LOGGING HELPERS ================================================
    def _reset_log_state(self, *, new_section: bool = False) -> None:
        """Reset progress tracking; optionally start a new section with a blank line."""
        if new_section and self.window.dl_status_text_browser.toPlainText():
            self.window.dl_status_text_browser.append("")
        self._last_log_type[0] = None

    @staticmethod
    def _datetime_edit_to_string(dt_edit) -> str:
        """Convert a QDateTimeEdit value to the shared UTC datetime string."""
        qdt = dt_edit.dateTime().toUTC()
        msecs = qdt.toMSecsSinceEpoch()
        py_dt = datetime.fromtimestamp(msecs / 1000, tz=timezone.utc)
        return format_datetime_string(py_dt)

    @staticmethod
    def _string_to_qdatetime(value: str) -> QDateTime:
        """Convert a stored datetime string into a UTC QDateTime."""
        dt = parse_datetime_string(value)
        msecs = int(dt.timestamp() * 1000)
        qdt = QDateTime.fromMSecsSinceEpoch(msecs, Qt.TimeSpec.UTC)
        qdt.setTimeZone(QTimeZone.utc())
        return qdt

    def _set_datetime_edit_value(self, dt_edit, value: str) -> None:
        """Safely set a QDateTimeEdit from a stored string, falling back to now on errors."""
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

    # ======================= CONFIGURATION HANDLERS =========================================
    def dl_load_button_clicked(self):
        """Load a saved download configuration from database.

        The combo-box selection is validated, logged, and forwarded to the network
        client. The response slot later hydrates the widgets, giving users quick
        switching between predefined download templates.
        """
        selected_name = self.window.dl_config_combo_box.currentText().strip()
        if not selected_name:
            logger.log_error_to_status_browser(self.window.dl_status_text_browser, "Please select a configuration to load.")
            return
        logger.log_action_to_status_browser(self.window.dl_status_text_browser, f"Loading configuration '{selected_name}'...")
        self.window.network_client.get_download_configuration(selected_name)
    
    def dl_save_conf_button_clicked(self):
        """Save current download configuration to database.

        Inputs are validated first (including multi-entry symbol/timeframe fields)
        before the user is asked to name the configuration. This prevents awkward
        reprompts if validation fails after the naming dialog. Once everything is
        sanitized the payload is forwarded to the backend for persistence and the
        status browser records the workflow.
        """
        # Collect all input values from the download page
        source = self.window.dl_source_combo_box.currentText().strip()
        symbol = self.window.dl_symbol_text_edit.toPlainText().strip()
        timeframe = self.window.dl_timef_text_edit.toPlainText().strip()
        from_datetime_str = self._datetime_edit_to_string(self.window.dl_from_datetime_edit)
        to_datetime_str = self._datetime_edit_to_string(self.window.dl_to_datetime_edit)
        asset_type = self.window.dl_type_combo_box.currentText().strip() or None
        
        # Step 1: Validate all inputs FIRST (before asking for name)
        symbols_list: list[str] = []
        timeframes_list: list[str] = []

        try:
            form_data = DownloadConfigForm(
                source=source,
                symbol=symbol,
                timeframe=timeframe,
                from_date=from_datetime_str,
                to_date=to_datetime_str,
                asset_type=asset_type,
            )
            # Additional validation: date range check
            form_data.validate_date_range()
            # Validate asset_type based on source
            form_data.validate_asset_type_for_source()
            symbols_list = form_data.parse_symbol_entries()
            timeframes_list = form_data.parse_timeframe_entries()
            
        except ValidationError as e:
            # Handle Pydantic validation errors - show in status browser
            self._reset_log_state(new_section=True)
            errors = []
            for error in e.errors():
                field = error['loc'][0] if error['loc'] else 'unknown'
                msg = error['msg']
                errors.append(f"  • {field}: {msg}")
            error_text = "\n".join(errors)
            logger.log_error_to_status_browser(self.window.dl_status_text_browser, f"❌ Validation Error:\n\n{error_text}")
            return
        except ValueError as e:
            # Handle custom validation errors (e.g., date range) - show in status browser
            self._reset_log_state(new_section=True)
            logger.log_error_to_status_browser(self.window.dl_status_text_browser, f"❌ Validation Error:\n\n  • {e}")
            return
        
        # Step 2: Ask for configuration name AFTER validation passes
        text, ok = QInputDialog.getText(
            self.window,
            "Configuration Name",
            "Enter a name for this download configuration:",
            text=f"{source}_{symbol}_{timeframe}"
        )
        if not ok or not text:
            return
        
        # Step 3: Validate the name itself
        try:
            config_name = validate_config_name(text)
        except ValueError as e:
            # Show name validation error in status browser
            self._reset_log_state(new_section=True)
            logger.log_error_to_status_browser(self.window.dl_status_text_browser, f"❌ Validation Error:\n\n  • name: {e}")
            return
        
        self._reset_log_state(new_section=True)
        logger.log_action_to_status_browser(self.window.dl_status_text_browser, f"Saving configuration '{config_name}'...")

        # Send to server via network client (using validated data)
        self.window.network_client.save_download_config(
            name=config_name,
            source=form_data.source,
            symbol=form_data.symbol,
            timeframe=form_data.timeframe,
            from_date=form_data.from_date,
            to_date=form_data.to_date,
            asset_type=form_data.asset_type,
        )
    
    def dl_dwnl_button_clicked(self):
        """Start data download with current configuration.

        After validating and expanding multi-entry fields, the handler logs a summary
        of the planned symbol/timeframe grid, disables conflicting GUI controls, and
        instructs the network client to hit the FastAPI download endpoint. Progress
        updates and completion events subsequently stream through the registered
        slots.
        """
        self.block_gui_before_download()

        # Collect all input values from the download page
        source = self.window.dl_source_combo_box.currentText().strip()
        symbol = self.window.dl_symbol_text_edit.toPlainText().strip()
        timeframe = self.window.dl_timef_text_edit.toPlainText().strip()
        from_datetime_str = self._datetime_edit_to_string(self.window.dl_from_datetime_edit)
        to_datetime_str = self._datetime_edit_to_string(self.window.dl_to_datetime_edit)
        asset_type = self.window.dl_type_combo_box.currentText().strip() or None
        
        # Prepare containers for parsed multi-entry fields
        symbols_list: list[str] = []
        timeframes_list: list[str] = []

        # Validate inputs with Pydantic
        try:
            form_data = DownloadConfigForm(
                source=source,
                symbol=symbol,
                timeframe=timeframe,
                from_date=from_datetime_str,
                to_date=to_datetime_str,
                asset_type=asset_type,
            )
            # Additional validation: date range check
            form_data.validate_date_range()
            # Validate asset_type based on source
            form_data.validate_asset_type_for_source()
            symbols_list = form_data.parse_symbol_entries()
            timeframes_list = form_data.parse_timeframe_entries()
            
        except ValidationError as e:
            # Handle Pydantic validation errors - show in status browser
            self._reset_log_state(new_section=True)
            errors = []
            for error in e.errors():
                field = error['loc'][0] if error['loc'] else 'unknown'
                msg = error['msg']
                errors.append(f"  • {field}: {msg}")
            error_text = "\n".join(errors)
            logger.log_error_to_status_browser(self.window.dl_status_text_browser, f"❌ Validation Error:\n\n{error_text}")
            self.unblock_gui_after_download()
            return
        except ValueError as e:
            # Handle custom validation errors (e.g., date range) - show in status browser
            self._reset_log_state(new_section=True)
            logger.log_error_to_status_browser(self.window.dl_status_text_browser, f"❌ Validation Error:\n\n  • {e}")
            self.unblock_gui_after_download()
            return
        
        # At this point validation succeeded and lists are populated

        total_jobs = len(symbols_list) * len(timeframes_list)

        # Begin new log section for this download
        self._reset_log_state(new_section=True)
        symbol_preview = ", ".join(symbols_list[:3])
        if len(symbols_list) > 3:
            symbol_preview += f", … (+{len(symbols_list) - 3})"
        timeframe_preview = ", ".join(timeframes_list[:3])
        if len(timeframes_list) > 3:
            timeframe_preview += f", … (+{len(timeframes_list) - 3})"
        logger.log_action_to_status_browser(
            self.window.dl_status_text_browser,
            f"Starting download for {len(symbols_list)} symbol(s) × {len(timeframes_list)} timeframe(s) ({total_jobs} combinations).",
        )
        logger.log_info_to_status_browser(
            self.window.dl_status_text_browser,
            f"Symbols: {symbol_preview}\nTimeframes: {timeframe_preview}"
        )

        # Show initial status
        logger.log_info_to_status_browser(
            self.window.dl_status_text_browser,
            "⏳ Download started...\n"
            "Status: Downloading... (checking status every 2 seconds)"
        )

        # Send download request to server via network client (using validated data)
        self.window.network_client.download_data(
            source=form_data.source,
            symbols=symbols_list,
            timeframes=timeframes_list,
            from_date=form_data.from_date,
            to_date=form_data.to_date,
            asset_type=form_data.asset_type,
        )
    
    def block_gui_before_download(self):
        """Disable buttons that threaten to download integrity."""
        self.window.dl_dwnl_button.setEnabled(False)
        self.window.imenu_settings_button.setEnabled(False)
        self.window.tmenu_settings_button.setEnabled(False)
    
    def unblock_gui_after_download(self):
        """Re-enable buttons after download completes or fails."""
        self.window.dl_dwnl_button.setEnabled(True)
        self.window.imenu_settings_button.setEnabled(True)
        self.window.tmenu_settings_button.setEnabled(True)

    # ======================= OTHER EVENT HANDLERS ===========================================
    
    def dl_source_changed(self) -> None:
        """Handle changes to the data source selection.

        Depending on the source the handler toggles the asset-type combo box,
        populates guidance text, and for CCXT exchanges instantiates the underlying
        class to inspect supported timeframes. This gives users immediate feedback on
        which combinations are valid before submitting a job.
        """
        selected_source = self.window.dl_source_combo_box.currentText()
        if selected_source == "Investing.com":
            self.window.dl_type_combo_box.setDisabled(False)
            self.window.dl_type_label.setDisabled(False)
            self.window.dl_type_combo_box.clear()
            self.window.dl_type_combo_box.addItems(list(constants.INVESTPY_ASSETS_MAP.keys()))
            logger.log_to_help_browser(
                self.window.dl_help_text_browser,
                source=selected_source,
                timeframes_supported=list(constants.INVESTPY_SUPPORTED_TIMEFRAMES.keys()))
        
        elif selected_source == "DukasCopy Bank":
            self.window.dl_type_combo_box.setDisabled(False)
            self.window.dl_type_label.setDisabled(False)
            self.window.dl_type_combo_box.clear()
            self.window.dl_type_combo_box.addItems(list(constants.DUKASCOPY_ASSETS_TYPES.keys()))
            logger.log_to_help_browser(
                self.window.dl_help_text_browser,
                source=selected_source,
                timeframes_supported=list(constants.DUKASCOPY_SUPPORTED_TIMEFRAMES.keys()))
        
        else:
            self.window.dl_type_combo_box.setDisabled(True)
            self.window.dl_type_label.setDisabled(True)
            self.window.dl_type_combo_box.clear()
            self.window.dl_type_combo_box.setCurrentIndex(-1)
            
            exchange = getattr(ccxt, constants.SOURCE_MAPPING[selected_source.lower().strip()])
            timeframes_suported = exchange().timeframes.keys()
            
            logger.log_to_help_browser(
                self.window.dl_help_text_browser,
                source=selected_source,
                timeframes_supported=list(timeframes_suported))
    
    # ======================= NETWORK RESPONSE HANDLERS =======================================

    @Slot(QJsonDocument)
    def on_dl_config_saved(self, data: QJsonDocument) -> None:
        """Handle successful configuration save and refresh combo boxes.

        Args:
            data: JSON payload returned by the save endpoint.
        """
        data_dict: dict = data.toVariant()
        config_name = data_dict.get('name', 'N/A')
        
        # Log to status browser
        self.window.dl_status_text_browser.append(
            f"Configuration saved successfully."
        )
        # Optionally add to combo box if not present
        if self.window.dl_config_combo_box.findText(config_name) == -1:
            self.window.dl_config_combo_box.addItem(config_name)
    
    @Slot(QJsonDocument)
    def on_dl_configs_listed(self, data: QJsonDocument) -> None:
        """Populate the configuration combo box with the list of saved configurations."""
        data_list: list = data.toVariant()
        self.window.dl_config_combo_box.clear()
        for cfg in data_list:
            name = cfg.get('name', '')
            if name:
                self.window.dl_config_combo_box.addItem(name)

    @Slot(QJsonDocument)
    def on_dl_config_loaded(self, data: QJsonDocument) -> None:
        """Populate the form with the loaded configuration details."""
        cfg: dict = data.toVariant()
        # Source
        source = cfg.get('source', '')
        idx = self.window.dl_source_combo_box.findText(source)
        if idx >= 0:
            self.window.dl_source_combo_box.setCurrentIndex(idx)
        elif source:
            # If source not in list, add temporarily
            self.window.dl_source_combo_box.addItem(source)
            self.window.dl_source_combo_box.setCurrentText(source)
        # Other fields
        self.window.dl_symbol_text_edit.setPlainText(cfg.get('symbol', ''))
        self.window.dl_timef_text_edit.setPlainText(cfg.get('timeframe', ''))
        # Asset type
        asset_type = cfg.get('asset_type', '')
        if asset_type:
            idx = self.window.dl_type_combo_box.findText(asset_type)
            if idx >= 0:
                self.window.dl_type_combo_box.setCurrentIndex(idx)
            else:
                # If not in list, add temporarily
                self.window.dl_type_combo_box.addItem(asset_type)
                self.window.dl_type_combo_box.setCurrentText(asset_type)
        else:
            self.window.dl_type_combo_box.setCurrentIndex(-1)  # Clear selection
        # Dates
        self._set_datetime_edit_value(self.window.dl_from_datetime_edit, cfg.get('from_date', ''))
        self._set_datetime_edit_value(self.window.dl_to_datetime_edit, cfg.get('to_date', ''))

        # Status
        name = cfg.get('name', '')
        cfg_id = cfg.get('id', 'N/A')
        self.window.dl_status_text_browser.append(f"Loaded configuration:\nname: '{name}'")
    
    @Slot(QJsonDocument)
    def on_dl_download_progress(self, data: QJsonDocument) -> None:
        """Handle download progress updates emitted by the status endpoint.

        Args:
            data: JSON payload returned by ``/download/status`` polling.

        The payload is reduced into a single line combining message text and row
        counts so the logger can seamlessly overwrite prior progress output instead
        of spamming the browser.
        """
        data_dict: dict = data.toVariant()
        
        progress_message = data_dict.get('progress_message', '')
        rows_fetched = data_dict.get('rows_fetched', 0)
        batches_completed = data_dict.get('batches_completed', 0)
        status = data_dict.get('status', 'unknown')
        
        # Build progress text
        progress_parts = []
        if progress_message:
            progress_parts.append(progress_message)
        if rows_fetched > 0:
            progress_parts.append(f"({rows_fetched} rows)")
        
        progress_text = " ".join(progress_parts) if progress_parts else f"Status: {status}"
        
        # Log progress consistently (replace last progress line; add spacing on first)
        logger.log_progress_to_status_browser(self.window.dl_status_text_browser, progress_text, self._last_log_type)
    
    @Slot(QJsonDocument)
    def on_dl_download_completed(self, data: QJsonDocument) -> None:
        """Summarize successful download completion and emit user-facing logs.

        Args:
            data: JSON payload returned by ``/download/status`` upon completion.

        Successes and failures are separated into sections, with totals and file
        paths highlighted so power users can jump straight to the downloaded data on
        disk. Once logging completes, GUI controls are re-enabled.
        """
        data_dict: dict = data.toVariant()
        
        result = data_dict.get('result', {}) or {}
        summary = result.get('summary', {}) or {}
        items = result.get('items', []) or []
        failures = result.get('failures', []) or []
        source = result.get('source', data_dict.get('exchange', data_dict.get('source', 'N/A')))
        total_rows = summary.get('total_rows', sum(item.get('row_count', 0) for item in items))
        successful = summary.get('successful', len(items))
        failed = summary.get('failed', len(failures))
        total_combinations = successful + failed if summary else len(items) + len(failures)

        lines: list[str] = [
            "✓ Download completed successfully!",
            f"Source: {source}",
            f"Combinations: {successful} succeeded / {failed} failed (total {total_combinations})",
            f"Total rows downloaded: {total_rows}",
        ]

        if items:
            lines.append("--- Successful downloads ---")
            for item in items:
                s_lines = [
                    f"Symbol: {item.get('symbol', 'N/A')}",
                    f"Timeframe: {item.get('timeframe', 'N/A')}",
                    f"Rows: {item.get('row_count', 0)}",
                    f"File: {item.get('file_path', 'N/A')}",
                ]
                lines.append(" | ".join(s_lines))

        if failures:
            lines.append("--- Failed downloads ---")
            for fail in failures:
                lines.append(
                    f"Symbol: {fail.get('symbol', 'N/A')} | Timeframe: {fail.get('timeframe', 'N/A')} | Error: {fail.get('error', 'Unknown error')}"
                )

        self._reset_log_state(new_section=True)
        logger.log_success_to_status_browser(
            self.window.dl_status_text_browser,
            "\n".join(lines) + "\n",
        )

        self.unblock_gui_after_download()

    @Slot(str)
    def on_dl_download_failed(self, error_message: str) -> None:
        """Handle download failure by logging context and re-enabling the GUI.

        Args:
            error_message: Text description emitted by ``NetworkClient``.
        """
        # Re-enable download button
        self.window.dl_dwnl_button.setEnabled(True)
        
        # Log error to status browser
        self._reset_log_state(new_section=True)
        logger.log_error_to_status_browser(
            self.window.dl_status_text_browser,
            f"Download failed!\n"
            f"Error: {error_message}"
        )

        self.unblock_gui_after_download()
