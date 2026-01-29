"""
GUI logging helpers for download/backtest pages.
Each function logs to a specific QTextBrowser widget.
"""
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QTextBrowser


def _append_message(status_browser: QTextBrowser, message: str, *, blank_line: bool = False) -> None:
	"""Append a formatted message to the provided status browser widget."""

	if blank_line:
		status_browser.append("")
	status_browser.append(message)


def log_error_to_status_browser(status_browser: QTextBrowser, message: str) -> None:
	"""Add an error message separated by a blank line for emphasis."""

	_append_message(status_browser, message, blank_line=True)


def log_info_to_status_browser(status_browser: QTextBrowser, message: str) -> None:
	"""Add an informational message to the download status browser."""

	_append_message(status_browser, message)


def log_action_to_status_browser(status_browser: QTextBrowser, message: str) -> None:
	"""Append a user or system action description to the status widget."""

	_append_message(status_browser, message)


def log_success_to_status_browser(status_browser: QTextBrowser, message: str) -> None:
	"""Append a success message without additional spacing."""

	_append_message(status_browser, message)


def log_progress_to_status_browser(
		status_browser: QTextBrowser,
		progress_text: str,
		last_log_type: list
	) -> None:
	"""Render incremental progress updates using a single mutable line."""

	# last_log_type: a mutable single-item list to track last type between calls
	if last_log_type[0] == "progress":
		cursor = status_browser.textCursor()
		cursor.movePosition(QTextCursor.MoveOperation.End)
		cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock, QTextCursor.MoveMode.MoveAnchor)
		cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
		cursor.insertText(f"Progress: {progress_text}")
		cursor.movePosition(QTextCursor.MoveOperation.End)
		status_browser.setTextCursor(cursor)
	else:
		if status_browser.toPlainText():
			status_browser.append("")
		status_browser.append(f"Progress: {progress_text}")
	last_log_type[0] = "progress"


def log_to_help_browser(
	type_browser: QTextBrowser,
	source: str,
	timeframes_supported: list[str],
	message: str = "",
	date_format: str = "MM:dd:YYYY hh:mm",
) -> None:
	"""Show supported symbols/timeframes guidance in the help browser widget."""

	prefix = f"{message}\n" if message else ""
	type_browser.setText(
		f"{prefix}Symbols and timeframes must be comma-separated.\n"
		"White characters allowed.\n"
		f"Supported timeframes for {source}:\n {', '.join(timeframes_supported)}\n"
		f"Date format:\n{date_format}\n"
	)
