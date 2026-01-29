from PySide6.QtCore import Qt, Slot, QJsonDocument
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox
import constants
from services.task_manager import ServerStatus

from gui.ui_main_window import Ui_MainWindow

from client.network_client import NetworkClient
from gui.main_window_pages.download_page import DownloadPageHandler
from gui.main_window_pages.dbviewer_page import DbViewerPageHandler
from gui.main_window_pages.settings_page import SettingsPageHandler
from gui.main_window_pages.backtest_page import BacktestPageHandler
from gui.main_window_pages.results_page import ResultsPageHandler


class MainWindow(QMainWindow, Ui_MainWindow):
    """Main application window with stacked page navigation."""

    def __init__(self, app: QApplication, network_client: NetworkClient):
        """Instantiate the main window, page handlers, and network wiring.

        Args:
            app: Top-level QApplication shared by the GUI process.
            network_client: HTTP client used for server communication.
        """
        super().__init__()
        self.setupUi(self)  # Set up the UI components

        self.app = app
        self.network_client = network_client
        
        # Initialize page handlers, it setups elements within the page
        self.download_page = DownloadPageHandler(self)
        self.dbviewer_page = DbViewerPageHandler(self)
        self.results_page = ResultsPageHandler(self)
        self.settings_page = SettingsPageHandler(self)
        self.backtest_page = BacktestPageHandler(self)
        
        self.setup_gui_elements()
        self.connect_buttons_to_actions()
        self.connect_network_signals()

        self._fetch_server_status()

    def setup_gui_elements(self):
        """Configure application-level styles and set the initial page."""
        self.app.setStyle('Fusion')  # Set the application style
        self._apply_light_palette()
        self.app.setEffectEnabled(Qt.UIEffect.UI_AnimateTooltip, False) # make tooltips appear instantly (no delay)
        self.stacked_widget.setCurrentWidget(self.download_page_widget)
        
        # Visual tweaks
        self.imenu_widget.setHidden(True)
        self.setStyleSheet("""
            QTextEdit, QPlainTextEdit, QLineEdit, QTableWidget  {
                border: 1px solid #cccccc;
                border-radius: 3px;
                padding: 2px;
            }
            
            QTextEdit:focus, QPlainTextEdit:focus, QLineEdit:focus, QDateTimeEdit:focus {
                border: 1px solid rgb(0, 154, 0);
            }
            
            /* Fix combo box dropdown items visibility */
            QComboBox QAbstractItemView {
                background-color: white;
                selection-background-color: rgb(221, 240, 160);
                selection-color: black;
                color: black;
                border: 1px solid rgb(0, 154, 0);
            }
            
            QComboBox QAbstractItemView::item {
                padding: 4px;
                min-height: 20px;
            }
            
            QComboBox QAbstractItemView::item:hover {
                background-color: rgb(221, 240, 160);
                color: black;
            }
        """)   

    def _apply_light_palette(self) -> None:
        """Ensure readable text/colors on platforms that default to dark Fusion palettes."""
        palette = self.app.style().standardPalette()

        base = QColor(255, 255, 255)
        alt_base = QColor(245, 245, 245)
        text = QColor(0, 0, 0)
        placeholder = QColor(90, 90, 90)

        palette.setColor(QPalette.ColorRole.Window, base)
        palette.setColor(QPalette.ColorRole.Base, base)
        palette.setColor(QPalette.ColorRole.AlternateBase, alt_base)
        palette.setColor(QPalette.ColorRole.Button, base)
        palette.setColor(QPalette.ColorRole.Light, base)
        palette.setColor(QPalette.ColorRole.Midlight, alt_base)
        palette.setColor(QPalette.ColorRole.Dark, QColor(200, 200, 200))
        palette.setColor(QPalette.ColorRole.Shadow, QColor(140, 140, 140))

        palette.setColor(QPalette.ColorRole.Text, text)
        palette.setColor(QPalette.ColorRole.WindowText, text)
        palette.setColor(QPalette.ColorRole.ButtonText, text)
        palette.setColor(QPalette.ColorRole.ToolTipText, text)
        palette.setColor(QPalette.ColorRole.PlaceholderText, placeholder)

        palette.setColor(QPalette.ColorRole.Highlight, QColor(0, 154, 0))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(255, 255, 255))

        self.app.setPalette(palette)

    def connect_buttons_to_actions(self):        
        """Wire top/bottom menu buttons to their respective handlers."""
        # Menu buttons connections
        self.imenu_download_button.clicked.connect(self.imenu_download_button_clicked)
        self.tmenu_download_button.clicked.connect(self.tmenu_download_button_clicked)
        self.imenu_backtest_button.clicked.connect(self.imenu_backtest_button_clicked)
        self.tmenu_backtest_button.clicked.connect(self.tmenu_backtest_button_clicked)
        self.imenu_dbviewer_button.clicked.connect(self.imenu_dbviewer_button_clicked)
        self.tmenu_dbviewer_button.clicked.connect(self.tmenu_dbviewer_button_clicked)
        self.imenu_analysis_button.clicked.connect(self.imenu_analysis_button_clicked)
        self.tmenu_analysis_button.clicked.connect(self.tmenu_analysis_button_clicked)
        self.imenu_settings_button.clicked.connect(self.imenu_settings_button_clicked)
        self.tmenu_settings_button.clicked.connect(self.tmenu_settings_button_clicked)

        # Download page buttons - delegate to handler
        self.dl_load_button.clicked.connect(self.download_page.dl_load_button_clicked)
        self.dl_save_conf_button.clicked.connect(self.download_page.dl_save_conf_button_clicked)
        self.dl_dwnl_button.clicked.connect(self.download_page.dl_dwnl_button_clicked)
        
        # Backtest page buttons - delegate to handler
        self.bt_load_button.clicked.connect(self.backtest_page.bt_load_button_clicked)
        self.bt_save_conf_button.clicked.connect(self.backtest_page.bt_save_conf_button_clicked)
        self.bt_run_bt_button.clicked.connect(self.backtest_page.bt_run_backtest_button_clicked)

        # Database Viewer page buttons - delegate to handler
        self.dv_load_button.clicked.connect(self.dbviewer_page.dv_load_button_clicked)
        self.dv_delete_button.clicked.connect(self.dbviewer_page.dv_delete_button_clicked)
        
        # Results page buttons - delegate to handler
        self.results_load_results_button.clicked.connect(self.results_page.results_load_results_button_clicked)
        self.results_delete_button.clicked.connect(self.results_page.results_delete_button_clicked)
        self.results_show_button.clicked.connect(self.results_page.results_show_button_clicked)

        # Settings page buttons - delegate to handler
        self.st_browse_db_button.clicked.connect(self.settings_page.st_browse_db_button_clicked)
        self.st_browse_data_button.clicked.connect(self.settings_page.st_browse_data_button_clicked)
        self.st_save_button.clicked.connect(self.settings_page.st_save_button_clicked)

    def connect_network_signals(self):		
        """Connect network client signals to page handler slots."""
        # Download page signals - delegate to handler
        self.network_client.server_status_received.connect(self.on_server_status)
        self.network_client.server_tasks_overview_received.connect(self.on_server_tasks_overview)
        self.network_client.dl_config_saved.connect(self.download_page.on_dl_config_saved)
        self.network_client.dl_config_loaded.connect(self.download_page.on_dl_config_loaded)
        self.network_client.dl_configs_listed_for_combo.connect(self.download_page.on_dl_configs_listed)
        self.network_client.dl_download_progress.connect(self.download_page.on_dl_download_progress)
        self.network_client.dl_download_completed.connect(self.download_page.on_dl_download_completed)
        self.network_client.dl_download_failed.connect(self.download_page.on_dl_download_failed)
        
        # Database Viewer page signals - delegate to handler
        self.network_client.dv_configs_listed_for_table.connect(self.dbviewer_page.on_dv_configs_listed)
        self.network_client.dv_data_listed_for_table.connect(self.dbviewer_page.on_dv_data_listed)
        self.network_client.dv_configs_deleted.connect(self.dbviewer_page.on_dv_configs_deleted)
        self.network_client.dv_data_deleted.connect(self.dbviewer_page.on_dv_data_deleted)
        self.network_client.bt_configs_listed_for_table.connect(self.dbviewer_page.on_bt_configs_listed)
        self.network_client.bt_configs_deleted.connect(self.dbviewer_page.on_bt_configs_deleted)
        self.network_client.bt_results_listed_for_table.connect(self.dbviewer_page.on_bt_results_listed)
        self.network_client.results_results_listed.connect(self.results_page.on_results_listed)
        self.network_client.results_results_deleted.connect(self.results_page.on_results_deleted)

        # Backtest page signals
        self.network_client.bt_config_saved.connect(self.backtest_page.on_bt_config_saved)
        self.network_client.bt_configs_listed_for_combo.connect(self.backtest_page.on_bt_configs_listed)
        self.network_client.bt_config_loaded.connect(self.backtest_page.on_bt_config_loaded)
        self.network_client.bt_backtest_progress.connect(self.backtest_page.on_bt_backtest_progress)
        self.network_client.bt_backtest_completed.connect(self.backtest_page.on_bt_backtest_completed)
        self.network_client.bt_backtest_failed.connect(self.backtest_page.on_bt_backtest_failed)
        
        # Settings page signals - delegate to handler
        self.network_client.database_reloaded.connect(self.settings_page.on_database_reloaded)
        
        # General error handling
        self.network_client.error_occurred.connect(self.on_error)

    def _fetch_server_tasks_overview(self) -> None:
        """Fetch the initial server tasks overview for the GUI to use."""
        self.network_client.get_server_tasks_overview()

    def _fetch_server_status(self) -> None:
        """Fetch the initial server status for the GUI to use."""
        self.network_client.get_server_status()

    @Slot(str)
    def on_error(self, error_message: str) -> None:
        """Display error dialogs for network failures.

        Args:
            error_message: Message emitted by ``NetworkClient``.
        """
        QMessageBox.critical(self, "Network Error", error_message)
    
    @Slot(QJsonDocument)
    def on_server_status(self, data: QJsonDocument) -> None:
        """React to server status events and block pages when busy.

        Args:
            data: JSON payload produced by ``NetworkClient``.
        """
        # stat_dict: dict = data.toVariant()
        status = data.toVariant().get("status")
        if status is None:
            QMessageBox.warning(self, "Error", "Server does not respond.")
            return
        elif status == ServerStatus.DOWNLOADING:
            self.download_page.block_gui_before_download()
        elif status == ServerStatus.BACKTESTING:
            # future TODO
            pass
        else: # normal option
            return

    @Slot(QJsonDocument)
    def on_server_tasks_overview(self, data: QJsonDocument) -> None:
        """Handle server tasks overview. Integrate with GUI as needed."""
        pass

# ======================= MENU NAVIGATION HANDLERS ==================================================

    def _activate_page(self, title: str, page_widget, tmenu_button, imenu_button) -> None:
        """Synchronize toggle buttons and show the requested page."""

        tmenu_button.setChecked(True)
        imenu_button.setChecked(True)
        self.page_title_label.setText(title)
        self.stacked_widget.setCurrentWidget(page_widget)
    
    def imenu_download_button_clicked(self):
        self._activate_page(
            "Download",
            self.download_page_widget,
            self.tmenu_download_button,
            self.imenu_download_button,
        )

    def tmenu_download_button_clicked(self):
        self._activate_page(
            "Download",
            self.download_page_widget,
            self.tmenu_download_button,
            self.imenu_download_button,
        )
    
    def imenu_backtest_button_clicked(self):
        self._activate_page(
            "Backtest",
            self.backtest_page_widget,
            self.tmenu_backtest_button,
            self.imenu_backtest_button,
        )

    def tmenu_backtest_button_clicked(self):
        self._activate_page(
            "Backtest",
            self.backtest_page_widget,
            self.tmenu_backtest_button,
            self.imenu_backtest_button,
        )

    def imenu_dbviewer_button_clicked(self):
        self._activate_page(
            "Database Viewer",
            self.dbviewer_page_widget,
            self.tmenu_dbviewer_button,
            self.imenu_dbviewer_button,
        )
    
    def tmenu_dbviewer_button_clicked(self):
        self._activate_page(
            "Database Viewer",
            self.dbviewer_page_widget,
            self.tmenu_dbviewer_button,
            self.imenu_dbviewer_button,
        )

    def imenu_analysis_button_clicked(self):
        self._activate_page(
            "Results Analysis",
            self.results_page_widget,
            self.tmenu_analysis_button,
            self.imenu_analysis_button,
        )

    def tmenu_analysis_button_clicked(self):
        self._activate_page(
            "Results Analysis",
            self.results_page_widget,
            self.tmenu_analysis_button,
            self.imenu_analysis_button,
        )

    def imenu_settings_button_clicked(self):
        self._activate_page(
            "Settings",
            self.settings_page_widget,
            self.tmenu_settings_button,
            self.imenu_settings_button,
        )
    
    def tmenu_settings_button_clicked(self):
        self._activate_page(
            "Settings",
            self.settings_page_widget,
            self.tmenu_settings_button,
            self.imenu_settings_button,
        )
    
