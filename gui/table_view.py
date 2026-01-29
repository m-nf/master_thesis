"""
Reusable table view helper for displaying database viewer results.

Can either manage its own internal QTableWidget or wrap an existing one
provided by the UI. Provides convenient load/clear/select APIs and emits
signals on selection changes.
"""
from PySide6.QtWidgets import QWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QHeaderView
from PySide6.QtCore import Qt, Signal
from typing import List, Dict, Any, Optional, Set


class TableView(QWidget):
    """Controller widget that standardizes how tables display server data.

    The helper can either wrap a Designer-created ``QTableWidget`` or build its
    own instance, ensuring that selection behavior, alternating colors, and
    read-only settings remain consistent throughout the GUI.  Widgets interact
    with this controller instead of manipulating ``QTableWidget`` directly so
    the data loading and selection logic stays in one place.
    """

    def __init__(self, parent=None, table_widget: QTableWidget | None = None):
        """Wire up the managed ``QTableWidget`` and layout scaffold.

        Args:
            parent: Optional parent widget for standard Qt ownership.
            table_widget: Existing ``QTableWidget`` designed in Qt Designer. If
                omitted, the controller creates its own table and places it in a
                zero-margin ``QVBoxLayout``.
        """
        super().__init__(parent)

        # If an external table is provided, wrap it; otherwise create our own table
        if table_widget is not None:
            self.table = table_widget
            self._owns_table = False
        else:
            self.table = QTableWidget()
            self._owns_table = True

        # Configure table defaults
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)  # Read-only
        # Respect selection settings from Designer when wrapping an existing table
        if self._owns_table:
            # Only force defaults when we own the table widget
            self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)  # Select full rows
            self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)  # Single row at a time
        # Always keep a consistent look
        self.table.setAlternatingRowColors(True)  # Zebra striping

        # Only add a layout if we created our own table
        if self._owns_table:
            layout = QVBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.addWidget(self.table)

        # Sorting configuration
        self._sorting_enabled = False
        self._numeric_columns: Set[str] = set()

        # Store current data
        self._data: List[Dict[str, Any]] = []
        self._column_names: List[str] = []

    def configure_sorting(self, enabled: bool, numeric_columns: Optional[Set[str]] = None) -> None:
        """Enable/disable sorting and configure numeric column handling."""

        self._sorting_enabled = enabled
        self._numeric_columns = set(numeric_columns or [])
        self.table.setSortingEnabled(enabled)

    @staticmethod
    def _coerce_float(value: Any) -> Optional[float]:
        try:
            if value is None:
                return None
            coerced = float(value)
        except (TypeError, ValueError):
            return None
        if coerced != coerced:  # NaN check
            return None
        return coerced
    
    def load_data(self, data: List[Dict[str, Any]], column_order: List[str] | None = None):
        """Populate the managed table with row dictionaries.

        Args:
            data: Sequence of dictionaries representing rows. Keys map to
                column identifiers.
            column_order: Explicit ordering of keys. When ``None``, keys from
                the first row determine both ordering and visibility.

        Notes:
            Values are coerced to strings before insertion so that Qt can
            render arbitrary Python types without custom delegates.
        """
        self._data = data
        
        if not data:
            self.table.clear()
            self.table.setRowCount(0)
            self.table.setColumnCount(0)
            return
        
        # Determine columns
        if column_order:
            self._column_names = column_order
        else:
            # Use keys from first row
            self._column_names = list(data[0].keys())
        
        if self._sorting_enabled:
            self.table.setSortingEnabled(False)

        # Set up table dimensions
        self.table.setRowCount(len(data))
        self.table.setColumnCount(len(self._column_names))
        
        # Set headers
        self.table.setHorizontalHeaderLabels([col.replace('_', ' ').title() for col in self._column_names])
        
        # Populate data
        for row_idx, row_data in enumerate(data):
            for col_idx, col_name in enumerate(self._column_names):
                value = row_data.get(col_name, "")
                item = QTableWidgetItem()
                if col_name in self._numeric_columns:
                    numeric_value = self._coerce_float(value)
                    if numeric_value is not None:
                        item.setData(Qt.ItemDataRole.DisplayRole, numeric_value)
                    else:
                        item.setText(str(value) if value is not None else "")
                else:
                    item.setText(str(value) if value is not None else "")
                item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                self.table.setItem(row_idx, col_idx, item)
        
        # Auto-resize columns to content
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        # Last column stretches to fill space
        if len(self._column_names) > 0:
            self.table.horizontalHeader().setSectionResizeMode(
                len(self._column_names) - 1, 
                QHeaderView.ResizeMode.Stretch
            )

        if self._sorting_enabled:
            self.table.setSortingEnabled(True)
    
    def clear(self):
        """Remove every row, header, and cached dataset from the view."""
        self._data = []
        self._column_names = []
        self.table.clear()
        self.table.setRowCount(0)
        self.table.setColumnCount(0)
    
    def get_selected_rows_data(self) -> List[Dict[str, Any]]:
        """Return the backing dictionaries for every selected row.

        Returns:
            list[dict[str, Any]]: Deep copies are not produced; the returned
            dictionaries reference the internally stored data.
        """
        selected_rows = self.table.selectionModel().selectedRows()
        result = []
        for model_index in selected_rows:
            row_idx = model_index.row()
            if 0 <= row_idx < len(self._data):
                result.append(self._data[row_idx])
        return result
