from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QMessageBox,
)
from pathlib import Path
from dotenv import set_key
from pydantic import ValidationError
import config
from gui.ui_form_setup_window import Ui_FormSetupWindow
from gui.input_validation import LocalModeForm, RemoteModeForm
from gui.file_dialogs import browse_database_file, browse_data_folder


class FormSetupWindow(QMainWindow, Ui_FormSetupWindow):

    def __init__(self, app: QApplication):
        """
        Initializes the main window of the application.

        :param app: The QApplication instance for the application.
        """
        super().__init__()
        self.setupUi(self)  # Set up the UI components

        self.app = app
        self.was_cancelled = False  # set True when user closes the window via X
        self.app.setStyle("Fusion")
        self._apply_light_palette()
        
        self.fill_elements()
        self.edit_gui_elements()

        self.lm_rad_button.clicked.connect(self.lm_rad_button_clicked)
        self.rm_rad_button.clicked.connect(self.rm_rad_button_clicked)
        self.continue_button.clicked.connect(self.continue_button_clicked)
        
        # Connect browse buttons
        self.lm_browse_data_button.clicked.connect(self._browse_data_folder)
        self.lm_browse_db_button.clicked.connect(self._browse_database_file)
    
    def fill_elements(self):
        """Populate all inputs from current settings and set mode radios.

        - Sets TEXT (not placeholder) for all line edits
        - Selects the correct radio button and stacked page based on settings.mode
        """
        settings = config.get_settings()  # Load settings from .env

        # Local mode fields
        self.lm_port_line_edit.setText(str(settings.server_port))
        self.lm_db_path_line_edit.setText(str(settings.local_database_path))
        self.lm_data_path_line_edit.setText(str(settings.data_folder_path))

        # Remote mode fields
        self.rm_host_line_edit.setText(str(settings.server_host))
        self.rm_port_line_edit.setText(str(settings.server_port))
        self.rm_db_path_line_edit.setText(str(settings.auth_token))

        # Radio buttons and page selection based on configured mode
        mode = (settings.mode or "both").lower()
        if mode == "gui":
            # Remote GUI connecting to remote server
            self.rm_rad_button.setChecked(True)
            self.stacked_widget.setCurrentWidget(self.remote_page_widget)
        else:
            # Default to local mode for "both"
            self.lm_rad_button.setChecked(True)
            self.stacked_widget.setCurrentWidget(self.local_page_widget)

    
    def continue_button_clicked(self):
        """Save inputs to .env based on selected mode, refresh settings, then close.

        Local mode (left page): writes MODE=both, SERVER_HOST, SERVER_PORT, LOCAL_DATABASE_PATH, DATA_FOLDER_PATH.
        Remote mode (right page): writes MODE=gui, SERVER_HOST, SERVER_PORT, AUTH_TOKEN.
        
        Validates all inputs using Pydantic models before saving.
        """
        # Determine mode and collect values from the active page
        try:
            if self.lm_rad_button.isChecked():
                # Local mode           
                form_data = LocalModeForm(      # validate inputs with LocalModeForm
                    mode="both",
                    server_host=self.lm_host_line_edit.text().strip(),
                    server_port=int(self.lm_port_line_edit.text().strip()),
                    local_database_path=self.lm_db_path_line_edit.text().strip(),
                    data_folder_path=self.lm_data_path_line_edit.text().strip(),
                )
                updates = {
                    "MODE": form_data.mode,
                    "SERVER_HOST": form_data.server_host,
                    "SERVER_PORT": str(form_data.server_port),
                    "LOCAL_DATABASE_PATH": form_data.local_database_path,
                    "DATA_FOLDER_PATH": form_data.data_folder_path,
                }
            else:
                # Remote mode
                form_data = RemoteModeForm(     # validate inputs with RemoteModeForm
                    mode="gui",
                    server_host=self.rm_host_line_edit.text().strip(),
                    server_port=int(self.rm_port_line_edit.text().strip()),
                    auth_token=self.rm_db_path_line_edit.text().strip(),
                )
                updates = {
                    "MODE": form_data.mode,
                    "SERVER_HOST": form_data.server_host,
                    "SERVER_PORT": str(form_data.server_port),
                    "AUTH_TOKEN": form_data.auth_token,
                }
        except ValidationError as e:
            # Handle Pydantic validation errors
            errors = []
            for error in e.errors():
                field = error['loc'][0] if error['loc'] else 'unknown'
                msg = error['msg']
                errors.append(f"{field}: {msg}")
            error_text = "\n".join(errors)
            QMessageBox.warning(self, "Validation Error", f"Please fix the following errors:\n\n{error_text}")
            return
        except ValueError as e:
            # Handle conversion errors (e.g., port not an integer)
            QMessageBox.warning(self, "Validation Error", f"Invalid input: {e}")
            return

        # Write updates into existing .env at project root using python-dotenv
        try:
            project_root = Path(__file__).resolve().parents[1]
            env_path = project_root / ".env"
            if not env_path.exists():
                QMessageBox.critical(self, "Save Error", ".env file not found at project root.")
                return
            env_file = str(env_path)
            for k, v in updates.items():
                set_key(env_file, k, v)
        except Exception as e:
            QMessageBox.critical(self, "Save Error", f"Failed to write .env: {e}")
            return

        # Refresh settings so the rest of the app sees new values
        try:
            config.refresh_settings()
        except Exception as e:
            QMessageBox.warning(self, "Settings", f"Settings reloaded with warnings: {e}")

        # Mark as not cancelled (user proceeded) and close setup window
        self.was_cancelled = False
        self._closed_via_continue = True
        # Close setup window and end this event loop (if running in a separate exec)
        self.close()
        try:
            self.app.exit(0)
        except Exception:
            pass

    def lm_rad_button_clicked(self):
        self.stacked_widget.setCurrentWidget(self.local_page_widget)
    
    def rm_rad_button_clicked(self):
        self.stacked_widget.setCurrentWidget(self.remote_page_widget)

    def edit_gui_elements(self):
        self.setStyleSheet("""
            QWidget {
                color: black;
            }

            QWidget:disabled {
                color: rgb(130, 130, 130);
            }

            QLineEdit  {
                border: 1px solid #cccccc;
                border-radius: 3px;
                padding: 2px;
            }
            
            QLineEdit:focus{
                border: 1px solid rgb(0, 154, 0);
            }
        """)

    # ----------------------------- Browse button handlers for paths -----------------------------
    def _browse_data_folder(self) -> None:
        """Open a directory picker for the data folder path and set the line edit if chosen."""
        current = self.lm_data_path_line_edit.text().strip()
        chosen = browse_data_folder(self, current)
        if chosen:
            self.lm_data_path_line_edit.setText(chosen)

    def _browse_database_file(self) -> None:
        """Open a file picker for the local database file and set the line edit if chosen.

        Uses 'Save' dialog semantics so creating a new SQLite file is easy too.
        """
        current = self.lm_db_path_line_edit.text().strip()
        chosen = browse_database_file(self, current)
        if chosen:
            self.lm_db_path_line_edit.setText(chosen)

    def closeEvent(self, event):
        """Ensure the entire application terminates when this window is closed.
        CloseEvent function is a virtual method defined on QWidget (is overridden here).

        This is specifically to handle the user clicking the window's corner close (X).
        """
        try:
            if not getattr(self, "_closed_via_continue", False):
                # User cancelled via window manager: mark as cancelled and quit app
                self.was_cancelled = True
                # Prefer the app instance provided, fall back to global instance
                if hasattr(self, 'app') and isinstance(self.app, QApplication):
                    self.app.quit()
                else:
                    inst = QApplication.instance()
                    if inst is not None:
                        inst.quit()
            # If closed via Continue button, do not flip was_cancelled and do not quit here
        except Exception:
            # As a last resort, accept the event (window will close) and let the process end naturally
            pass
        finally:
            event.accept()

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

