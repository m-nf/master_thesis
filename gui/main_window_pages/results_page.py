"""Results analysis page handler and detail windows."""

from __future__ import annotations

import json
from typing import Dict, List, Optional

from PySide6.QtCore import Qt, Slot, QObject, QJsonDocument
from PySide6.QtWidgets import (
     QMessageBox,
     QAbstractItemView,
     QWidget,
     QVBoxLayout,
     QTabWidget,
     QTextBrowser,
)
from PySide6.QtWebEngineWidgets import QWebEngineView  # type: ignore

from gui.table_view import TableView


class ResultDetailWindow(QWidget):
     """Detached window showing a plot and textual summary for a result row."""

     def __init__(self, record: Dict, parent: Optional[QWidget] = None):
          """Render a tabbed view containing the plot preview and metrics.

          Args:
               record: Backtest result dictionary produced by the API.
               parent: Optional parent widget (the main window) so focus and
                    lifetime are managed by Qt.
          """
          super().__init__(parent)
          self.setWindowFlag(Qt.WindowType.Window, True)
          self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
          self.setWindowTitle(
               f"{record.get('strategy', 'Strategy')} - {record.get('symbol', 'Symbol')} ({record.get('timeframe', '')})"
          )
          self.resize(900, 600)

          layout = QVBoxLayout(self)
          tabs = QTabWidget(self)
          layout.addWidget(tabs)

          # Plot tab
          plot_view = QWebEngineView(self)
          plot_html = record.get("plot")
          if plot_html:
               plot_view.setHtml(plot_html)
          else:
               plot_view.setHtml("<html><body><h3>No plot available for this result.</h3></body></html>")
          tabs.addTab(plot_view, "Plot")

          # Details tab
          details = QTextBrowser(self)
          details.setPlainText(self._build_details_text(record))
          tabs.addTab(details, "Details")

     @staticmethod
     def _pretty_json(data: Optional[Dict]) -> str:
          """Convert dictionaries to pretty-printed JSON strings.

          Args:
               data: Arbitrary JSON-serializable payload or ``None``.

          Returns:
               str: Indented JSON with UTF-8 preserved; falls back to ``str``.
          """
          if not data:
               return "{}"
          try:
               return json.dumps(data, indent=2, ensure_ascii=False)
          except TypeError:
               return str(data)

     def _build_details_text(self, record: Dict) -> str:
          """Assemble the textual summary shown in the "Details" tab.

          Args:
               record: Backtest result dictionary containing metrics and meta.

          Returns:
               str: Plain-text overview with metadata and aggregated stats.
          """
          res_measurements = record["results_json"]
          res_measurements.pop("_equity_curve")
          res_measurements.pop("_trades")
          res_measurements.pop("plot_html")
          results = self._pretty_json(res_measurements)
          results = results.removeprefix("{").removesuffix("}")         

          lines = [
               f"Strategy: {record.get('strategy', '-')}",
               f"Strategy Params: {self._pretty_json(record.get('strat_params'))}", # SlowMA=10, FastMA=25
               f"Symbol: {record.get('symbol', '-')}",
               f"Timeframe: {record.get('timeframe', '-')}",
               f"Date Range: {record.get('from_date', '-') } → {record.get('to_date', '-')}",
               f"Source: {record.get('source', '-')}",
               f"Asset Type: {record.get('asset_type') or '-'}",
               "",
               f"Results: {results}",
          ]
          return "\n".join(lines)


class ResultsPageHandler:
     """Controller for the Results Analysis page."""

     _COLUMN_ORDER = [
          "symbol",
          "strategy",
          "strat_params",
          "timeframe",
          "from_to",
          "return_value",
          "cagr",
          "sharpe_ratio",
          "max_drawdown",
          "number_of_trades",
          "winrate",
          "profit_factor",
     ]

     _NUMERIC_COLUMNS = {
          "return_value",
          "cagr",
          "sharpe_ratio",
          "max_drawdown",
          "number_of_trades",
          "winrate",
          "profit_factor",
     }

     def __init__(self, main_window):
          """Wire up widgets, default filters, and long-lived detail windows.

          Args:
               main_window: The generated Qt main window providing UI handles
                    and the shared ``NetworkClient`` instance.
          """
          self.window = main_window
          self.table_view = TableView(table_widget=self.window.results_table_widget)
          self.table_view.configure_sorting(True, self._NUMERIC_COLUMNS)
          self.window.results_table_widget.setSelectionMode(
               QAbstractItemView.SelectionMode.ExtendedSelection
          )
          self.window.results_table_widget.setSelectionBehavior(
               QAbstractItemView.SelectionBehavior.SelectRows
          )
          self._last_filters: Dict[str, Optional[List[str]]] = {
               "symbols": None,
               "strategies": None,
               "timeframes": None,
          }
          self._detail_windows: List[ResultDetailWindow] = []
          self.window.destroyed.connect(self._close_detail_windows)

     # ---------------------- Helpers ----------------------
     def _parse_filters(self) -> Dict[str, Optional[List[str]]]:
          """Read comma-separated filter widgets and normalize them.

          Returns:
               dict: Mapping of filter names to optional string lists suitable
               for ``search_backtest_results``.
          """
          return {
               "strategies": self._split_line_edit(self.window.results_strategy_line_edit.text()),
               "symbols": self._split_line_edit(self.window.results_symbol_line_edit.text()),
               "timeframes": self._split_line_edit(self.window.results_timeframe_line_edit.text()),
          }

     @staticmethod
     def _split_line_edit(text: str) -> Optional[List[str]]:
          """Convert comma-separated text into a cleaned list.

          Args:
               text: Raw text pulled from a ``QLineEdit``.

          Returns:
               list[str] | None: ``None`` when the field is empty.
          """
          if not text:
               return None
          entries = [segment.strip() for segment in text.split(",") if segment.strip()]
          return entries or None

     def _show_warning(self, title: str, message: str) -> None:
          """Display a transient warning dialog anchored to the main window.

          Args:
               title: Heading text for the message box.
               message: Body text explaining the warning.
          """
          QMessageBox.warning(self.window, title, message)

     def _show_info(self, title: str, message: str) -> None:
          """Display an informational message anchored to the main window.

          Args:
               title: Heading text for the message box.
               message: Body text explaining the status.
          """
          QMessageBox.information(self.window, title, message)

     def _transform_rows(self, records: List[Dict]) -> List[Dict]:
          """Prepare API records for the ``TableView`` consumption.

          Args:
               records: Raw dictionaries returned by the API.

          Returns:
               list[dict]: Enriched rows including formatted ranges and params.
          """
          transformed: List[Dict] = []
          for record in records:
               row = dict(record)
               row["from_to"] = f"{record.get('from_date', '-') } → {record.get('to_date', '-') }"
               row["strat_params"] = self._format_params(record.get("strat_params"))
               transformed.append(row)
          return transformed

     @staticmethod
     def _format_params(params: Optional[Dict]) -> str:
          """Convert strategy params into a stable JSON representation.

          Args:
               params: Strategy parameter dictionary or ``None``.

          Returns:
               str: JSON-encoded parameters ready for table display.
          """
          if not params:
               return "{}"
          try:
               return json.dumps(params, ensure_ascii=False)
          except TypeError:
               return str(params)

     def _close_detail_windows(self) -> None:
          """Close all child detail windows (invoked when the tab is torn down)."""
          for window in list(self._detail_windows):
               if window is not None:
                    window.close()
          self._detail_windows.clear()

     def _register_detail_window(self, window: ResultDetailWindow) -> None:
          """Track child windows so they can be closed or garbage-collected.

          Args:
               window: Newly created detail window instance.
          """
          self._detail_windows.append(window)

          def _remove_window(_: QObject | None = None) -> None:
               if window in self._detail_windows:
                    self._detail_windows.remove(window)

          window.destroyed.connect(_remove_window)

     def _refresh_after_delete(self) -> None:
          """Re-run the previous filter query to refresh the table view."""
          filters = self._last_filters
          self.window.network_client.search_backtest_results(
               symbols=filters["symbols"],
               strategies=filters["strategies"],
               timeframes=filters["timeframes"],
          )

     # ---------------------- Button handlers ----------------------
     def results_load_results_button_clicked(self) -> None:
          """Fetch filtered results when the user presses the load button.

          Notes:
               The parsed filters are stored so deletions can later refresh the
               same query without re-reading UI controls.
          """
          filters = self._parse_filters()
          self._last_filters = filters
          self.window.network_client.search_backtest_results(
               symbols=filters["symbols"],
               strategies=filters["strategies"],
               timeframes=filters["timeframes"],
          )

     def results_delete_button_clicked(self) -> None:
          """Delete the selected rows after confirming with the user.

          Notes:
               Rows must contain ``id`` values for deletion; otherwise the
               method warns the user and aborts.
          """
          selected_rows = self.table_view.get_selected_rows_data()
          if not selected_rows:
               self._show_warning("No Selection", "Select at least one row to delete.")
               return

          ids = [row.get("id") for row in selected_rows if row.get("id") is not None]
          if not ids:
               self._show_warning("Missing IDs", "Selected rows do not contain identifiers.")
               return

          reply = QMessageBox.question(
               self.window,
               "Confirm Deletion",
               f"Delete {len(ids)} result(s)? This cannot be undone.",
               QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
               QMessageBox.StandardButton.No,
          )
          if reply == QMessageBox.StandardButton.Yes:
               self.window.network_client.delete_backtest_results(ids)

     def results_show_button_clicked(self) -> None:
          """Open detail windows for every selected result row."""
          selected_rows = self.table_view.get_selected_rows_data()
          if not selected_rows:
               self._show_warning("No Selection", "Select at least one row to open.")
               return

          for record in selected_rows:
               window = ResultDetailWindow(record, parent=self.window)
               self._register_detail_window(window)
               window.show()

     # ---------------------- Network slots ----------------------
     @Slot(QJsonDocument)
     def on_results_listed(self, data: QJsonDocument) -> None:
          """Render rows returned by ``search_backtest_results`` or list all.

          Args:
               data: JSON payload emitted by ``NetworkClient``.
          """
          records: List[Dict] = data.toVariant()  # type: ignore[assignment]
          if not records:
               self.table_view.load_data([])
               self._show_info("No Results", "No backtest results match the provided filters.")
               return
          transformed = self._transform_rows(records)
          self.table_view.load_data(transformed, self._COLUMN_ORDER)

     @Slot(QJsonDocument)
     def on_results_deleted(self, data: QJsonDocument) -> None:
          """Display deletion feedback and refresh the last query.

          Args:
               data: JSON payload indicating how many rows were deleted.
          """
          payload: Dict = data.toVariant()
          deleted = payload.get("deleted_count", 0)
          self._show_info("Deletion Complete", f"Deleted {deleted} result(s).")
          self._refresh_after_delete()