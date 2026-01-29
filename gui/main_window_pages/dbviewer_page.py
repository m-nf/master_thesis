"""
Database viewer page handlers for main window.

Handles all database viewer functionality including table loading,
configuration deletion, and table view management.
"""
from PySide6.QtCore import Slot, QJsonDocument
from PySide6.QtWidgets import QMessageBox
from gui.table_view import TableView
import constants


class DbViewerPageHandler:
    """Handler for database viewer page UI interactions and network responses."""
	
    def __init__(self, main_window):
        """Initialize handlers and table widgets for the DB viewer page.

        Args:
            main_window: Host ``MainWindow`` providing UI controls.
        """
        self.window = main_window

        self.window.dv_table_combo_box.addItems(constants.DATABASE_TABLES) # populate database tables combo box
        self.window.table_view = TableView(table_widget=self.window.dv_table_widget)

    # ======================= INTERNAL HELPERS ===============================================

    def _show_info(self, title: str, message: str) -> None:
        """Display an informational dialog bound to the parent window."""
        QMessageBox.information(self.window, title, message)

    def _show_warning(self, title: str, message: str) -> None:
        """Display a warning dialog bound to the parent window."""
        QMessageBox.warning(self.window, title, message)

    def _load_table_or_notify(
        self,
        data_list: list,
        column_order: list[str],
        empty_message: str,
    ) -> None:
        """Populate the table view or show a friendly empty-state dialog.

        The helper centralizes how the database viewer page reacts to list endpoints:
        if the server returns rows, they are piped directly into the shared
        ``TableView`` with a deterministic column order; otherwise a contextual
        message pops up so users know the call succeeded but yielded no content.
        """
        if not data_list:
            self._show_info("No Data", empty_message)
            self.window.table_view.load_data([])
            return
        self.window.table_view.load_data(data_list, column_order)
        
    
    # ======================= BUTTON CLICK HANDLERS ===========================================
    
    def dv_load_button_clicked(self):
        """Load data from the selected table into the table view.

        The handler reads the combo-box selection, maps it to the appropriate API
        call, and fires the list request. Using a dispatch dictionary keeps the code
        symmetric and makes it trivial to add more tables later.
        """
        selected_table = self.window.dv_table_combo_box.currentText()
        handlers = {
            "Download Configurations": lambda: self.window.network_client.list_download_configurations(tag="dv_table"),
            "Downloaded Data": lambda: self.window.network_client.list_downloaded_data(),
            "Backtest Configurations": lambda: self.window.network_client.list_backtest_configurations(tag="dv_table"),
            "Backtest Results": lambda: self.window.network_client.list_backtest_results(),
        }

        handler = handlers.get(selected_table)
        if handler is None:
            self._show_warning("Error", "Unknown table selected")
            return

        handler()
    
    def dv_delete_button_clicked(self):
        """Delete selected records (configs or data) after confirmation.

        Selected rows are inspected to build both the ID list for the API request and
        a human-readable preview for the confirmation dialog. The handler branches
        per table so the correct REST endpoint fires and warns users when Parquet
        files will be removed alongside metadata.
        """
        selected_table = self.window.dv_table_combo_box.currentText()
        selected_rows = self.window.table_view.get_selected_rows_data()
        
        if not selected_rows:
            self._show_warning("No Selection", "Please select at least one record to delete.")
            return
        
        # Determine what we're deleting
        if selected_table == "Download Configurations":
            ids = [row['id'] for row in selected_rows]
            names = [row.get('name', f"ID {row['id']}") for row in selected_rows]
            item_type = "configuration"
            warning_text = "This action removes configuration entries."
        elif selected_table == "Downloaded Data":
            ids = [row['id'] for row in selected_rows]
            names = [f"{row.get('symbol', 'Unknown')} ({row.get('timeframe', 'Unknown')})" for row in selected_rows]
            item_type = "data record"
            warning_text = "This will also delete associated Parquet files."
        elif selected_table == "Backtest Configurations":
            ids = [row['id'] for row in selected_rows]
            names = [row.get('name', f"ID {row['id']}") for row in selected_rows]
            item_type = "backtest configuration"
            warning_text = "This action removes backtest configuration entries."
        else:
            return
        
        # Confirmation dialog
        count = len(ids)
        names_preview = ", ".join(names[:3])
        if count > 3:
            names_preview += f" and {count - 3} more"
        
        reply = QMessageBox.question(
            self.window,
            "Confirm Deletion",
            f"Are you sure you want to delete {count} {item_type}(s)?\n\n{names_preview}\n\n{warning_text}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Send appropriate delete request
            if selected_table == "Download Configurations":
                self.window.network_client.delete_download_configurations(ids)
            elif selected_table == "Downloaded Data":
                self.window.network_client.delete_downloaded_data(ids)
            elif selected_table == "Backtest Configurations":
                self.window.network_client.delete_backtest_configurations(ids)
    
    # ======================= NETWORK RESPONSE HANDLERS =======================================
    
    @Slot(QJsonDocument)
    def on_dv_configs_listed(self, data: QJsonDocument) -> None:
        """Populate download configurations table rows.

        Args:
            data: JSON payload emitted by the list endpoint.
        """
        data_list: list = data.toVariant()
        
        column_order = ["id", "name", "source", "symbol", "timeframe", "from_date", "to_date"]
        self._load_table_or_notify(data_list, column_order, "No download configurations found")
    
    @Slot(QJsonDocument)
    def on_dv_data_listed(self, data: QJsonDocument) -> None:
        """Populate downloaded data table rows.

        Args:
            data: JSON payload emitted by the list endpoint.
        """
        data_list: list = data.toVariant()
        
        column_order = [
            "id",
            "symbol",
            "source",
            "asset_type",
            "timeframe",
            "from_date",
            "to_date",
        ]
        self._load_table_or_notify(data_list, column_order, "No downloaded data information found")

    @Slot(QJsonDocument)
    def on_bt_configs_listed(self, data: QJsonDocument) -> None:
        """Handle backtest configuration listings for database viewer page."""
        data_list: list = data.toVariant()

        column_order = [
            "id",
            "name",
            "source",
            "symbol",
            "timeframe",
            "from_date",
            "to_date",
            "asset_type",
            "strat_params",
        ]
        self._load_table_or_notify(data_list, column_order, "No backtest configurations found")
    
    @Slot(QJsonDocument)
    def on_dv_configs_deleted(self, data: QJsonDocument) -> None:
        """Show confirmation after download configurations are deleted.

        Args:
            data: JSON payload containing deletion counts.
        """
        result: dict = data.toVariant()
        deleted_count = result.get('deleted_count', 0)
        
        self._show_info("Deletion Complete", f"Successfully deleted {deleted_count} configuration(s)")
        
        # Reload the table to reflect changes
        self.window.network_client.list_download_configurations(tag="dv_table")
        self.window.network_client.list_download_configurations(tag="dl_combo_box")

    @Slot(QJsonDocument)
    def on_dv_data_deleted(self, data: QJsonDocument) -> None:
        """Show confirmation after downloaded data rows (and files) are deleted.

        Args:
            data: JSON payload containing deletion counts.
        """
        result: dict = data.toVariant()
        deleted_count = result.get('deleted_count', 0)
        files_deleted = result.get('files_deleted', 0)
        
        self._show_info(
            "Deletion Complete",
            f"Successfully deleted {deleted_count} data record(s) and {files_deleted} file(s)"
        )
        
        # Reload the table to reflect changes
        self.window.network_client.list_downloaded_data()

    @Slot(QJsonDocument)
    def on_bt_configs_deleted(self, data: QJsonDocument) -> None:
        """Handle successful deletion of backtest configurations."""
        result: dict = data.toVariant()
        deleted_count = result.get('deleted_count', 0)

        self._show_info(
            "Deletion Complete",
            f"Successfully deleted {deleted_count} backtest configuration(s)"
        )

        self.window.network_client.list_backtest_configurations(tag="dv_table")
        self.window.network_client.list_backtest_configurations(tag="bt_combo_box")

    @Slot(QJsonDocument)
    def on_bt_results_listed(self, data: QJsonDocument) -> None:
        """Handle listing of persisted backtest results."""
        data_list: list = data.toVariant()

        column_order = [
            "id",
            "name",
            "strategy",
            "source",
            "symbol",
            "timeframe",
            "from_date",
            "to_date",
            "asset_type",
            "execution_time_seconds",
            "started_at",
            "completed_at",
            "return",
            "cagr",
            "sharpe_ratio",
            "max_drawdown",
            "number_of_trades",
            "winrate",
            "profit_factor",
            "plot",
            "results_json",
        ]
        self._load_table_or_notify(data_list, column_order, "No backtest results found")
