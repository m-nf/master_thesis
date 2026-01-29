"""
Reusable file and folder browser dialogs.

Provides consistent file/folder selection dialogs across the application.
"""
from PySide6.QtWidgets import QFileDialog, QWidget
from pathlib import Path
from typing import Optional


def browse_database_file(parent: QWidget, current_path: str = "") -> Optional[str]:
    """Launch a save-style dialog for choosing a SQLite database path.

    Args:
        parent: Owning widget so the dialog stays centered on the correct
            window.
        current_path: Pre-populated path that helps users overwrite an existing
            database or quickly navigate to the last directory.

    Returns:
        Optional[str]: Absolute path selected by the user, or ``None`` if they
        cancel the dialog.
    """
    if current_path:
        start_path = current_path
    else:
        start_path = str(Path.home() / "app.db")
    
    chosen, _ = QFileDialog.getSaveFileName(
        parent,
        "Select Database File",
        start_path,
        "SQLite DB (*.db);;All Files (*)",
    )
    
    return chosen if chosen else None


def browse_data_folder(parent: QWidget, current_path: str = "") -> Optional[str]:
    """Launch a directory picker for choosing the data storage folder.

    Args:
        parent: Owning widget so the dialog remains modal to the main window.
        current_path: Initial directory presented to the user. Falls back to
            the user's home directory when blank.

    Returns:
        Optional[str]: Absolute path the user selected, or ``None`` when the
        dialog is cancelled.
    """
    start_dir = current_path if current_path else str(Path.home())
    
    chosen = QFileDialog.getExistingDirectory(
        parent,
        "Select Data Folder",
        start_dir,
        QFileDialog.Option.ShowDirsOnly | QFileDialog.Option.DontResolveSymlinks,
    )
    
    return chosen if chosen else None
