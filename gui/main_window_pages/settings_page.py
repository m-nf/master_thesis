"""
Settings page handlers for main window.

Handles all settings page functionality including loading settings from .env,
browsing for paths, and saving validated settings back to .env.
"""
from PySide6.QtWidgets import QMessageBox
from PySide6.QtCore import Slot, QJsonDocument
from pathlib import Path
from dotenv import set_key
from pydantic import ValidationError

import config
from gui.input_validation import LocalModeForm
from gui.file_dialogs import browse_database_file, browse_data_folder

class SettingsPageHandler:
    """Handler for settings page UI interactions."""
    
    def __init__(self, main_window):
        """Initialize the handler and load persisted settings.

        Args:
            main_window: Main window instance exposing the settings widgets and
                shared services.
        """
        self.window = main_window
        self.populate_settings_from_env() # Refresh values from current .env when opening settings
    
    # ======================= PAGE POPULATION =================================================
    
    def populate_settings_from_env(self) -> None:
        """Fill the settings form with the latest values from `.env`.

        This keeps the GUI synchronized with whatever state the FastAPI server would
        read on startup, preventing users from editing stale paths or hostnames.
        """
        settings = config.get_settings()
        self.window.st_host_line_edit.setText(str(settings.server_host))
        self.window.st_port_line_edit.setText(str(settings.server_port))
        self.window.st_db_line_edit.setText(str(settings.local_database_path))
        self.window.st_data_line_edit.setText(str(settings.data_folder_path))
        self.window.st_token_line_edit.setText(str(settings.auth_token or ""))
    
    # ======================= BUTTON CLICK HANDLERS ===========================================
    
    def st_browse_db_button_clicked(self) -> None:
        """Show a file dialog and apply the selected database path.

        By seeding the dialog with the current value we minimize navigation friction
        and help users quickly correct typos without re-browsing from the filesystem
        root.
        """
        current = self.window.st_db_line_edit.text().strip()
        chosen = browse_database_file(self.window, current)
        if chosen:
            self.window.st_db_line_edit.setText(chosen)

    def st_browse_data_button_clicked(self) -> None:
        """Show a directory dialog and apply the chosen data folder.

        The path is used by the download service to store Parquet files, so keeping it
        correct is critical; the helper centralizes validation and assignment.
        """
        current = self.window.st_data_line_edit.text().strip()
        chosen = browse_data_folder(self.window, current)
        if chosen:
            self.window.st_data_line_edit.setText(chosen)

    def st_save_button_clicked(self) -> None:
        """Validate inputs, persist them to `.env`, and refresh runtime state.

        The method collects user input, reuses the `LocalModeForm` validator to catch
        port/path mistakes, writes the sanitized values back to the repository-level
        `.env`, refreshes the in-memory settings cache, and finally cascades the
        changes by calling :meth:`apply_settings_changes`.
        """
        host = self.window.st_host_line_edit.text().strip()
        port_text = self.window.st_port_line_edit.text().strip()
        db_path = self.window.st_db_line_edit.text().strip()
        data_path = self.window.st_data_line_edit.text().strip()
        token = self.window.st_token_line_edit.text().strip()

        # Validate
        try:
            form = LocalModeForm(
                mode="both",
                server_host=host,
                server_port=int(port_text),
                local_database_path=db_path,
                data_folder_path=data_path,
            )
        except ValidationError as e:
            errors = []
            for error in e.errors():
                field = error['loc'][0] if error['loc'] else 'unknown'
                msg = error['msg']
                errors.append(f"{field}: {msg}")
            error_text = "\n".join(errors)
            QMessageBox.warning(
                self.window, 
                "Validation Error", 
                f"Please fix the following errors:\n\n{error_text}"
            )
            return
        except ValueError as e:
            QMessageBox.warning(self.window, "Validation Error", f"Invalid input: {e}")
            return

        # Prepare updates (.env keys use uppercase)
        updates = {
            "SERVER_HOST": form.server_host,
            "SERVER_PORT": str(form.server_port),
            "LOCAL_DATABASE_PATH": form.local_database_path,
            "DATA_FOLDER_PATH": form.data_folder_path,
            "AUTH_TOKEN": token,  # allow empty to clear token
        }

        # Write to .env at project root
        try:
            project_root = Path(__file__).resolve().parents[2]
            env_path = project_root / ".env"
            if not env_path.exists():
                QMessageBox.critical(
                    self.window, 
                    "Save Error", 
                    ".env file not found at project root."
                )
                return
            env_file = str(env_path)
            for k, v in updates.items():
                set_key(env_file, k, v)
        except Exception as e:
            QMessageBox.critical(self.window, "Save Error", f"Failed to write .env: {e}")
            return

        # Refresh runtime settings
        try:
            config.refresh_settings()
        except Exception as e:
            QMessageBox.warning(
                self.window, 
                "Settings", 
                f"Settings reloaded with warnings: {e}"
            )

        QMessageBox.information(self.window, "Settings", "Settings have been saved to .env.")
        
        # Apply settings changes to network client and database
        self.apply_settings_changes()

    def apply_settings_changes(self) -> None:
        """Propagate freshly saved settings to runtime services.

        Updates the network client's base URL and authentication token, then asks
        the server to rebuild its database engine so the new path takes effect. This
        ensures the GUI and server stay in lockstep without requiring a restart.
        """
        settings = config.get_settings()
        
        # Update network client connection settings
        self.window.network_client.base_url = f"http://{settings.server_host}:{settings.server_port}"
        self.window.network_client.auth_token = settings.auth_token
        
        # Trigger database reinitialization on server
        # This recreates the database engine with new local_database_path
        self.window.network_client.reload_database()
    
    # ======================= NETWORK RESPONSE HANDLERS =======================================
    
    @Slot(QJsonDocument)
    def on_database_reloaded(self, data: QJsonDocument) -> None:
        """React to the server response after requesting a database reload.

        Args:
            data: JSON payload describing the reload `status` and any message.

        Depending on whether the reload succeeded, the handler surfaces an info or
        warning dialog so users immediately know if the new paths were adopted.
        """
        data_dict: dict = data.toVariant()
        status = data_dict.get("status", "unknown")
        message = data_dict.get("message", "Database reloaded")
        
        if status == "success":
            QMessageBox.information(
                self.window,
                "Settings Applied",
                f"Settings have been applied successfully.\n\n"
            )
        else:
            QMessageBox.warning(
                self.window,
                "Settings Applied",
                f"Settings applied with status: {status}\n{message}"
            )
