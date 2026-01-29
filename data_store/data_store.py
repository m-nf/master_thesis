from __future__ import annotations

from pathlib import Path
from typing import Any, Optional, Protocol, runtime_checkable

import polars as pl

import config
from utils.datetime_utils import parse_datetime_string


FILE_EXTENSION = ".parquet"


@runtime_checkable
class DataStoreInterface(Protocol):
    """Protocol describing the persisted dataset operations a Parquet store must support."""

    root: Path

    def save(self, key: str, df: pl.DataFrame) -> None:
        """Persist a dataframe under the given key."""
        ...

    def read(self, key: str, columns: Optional[list[str]] = None, **kwargs: Any) -> pl.DataFrame:
        """Load a dataframe previously stored under ``key``."""
        ...

    def delete(self, key: str) -> None:
        """Remove the stored dataset referenced by ``key`` if it exists."""
        ...

    def list(self, prefix: Optional[str] = None) -> list[str]:
        """Return dataset keys available in the store, optionally filtered by prefix."""
        ...

    @staticmethod
    def build_data_path(
        source: str,
        symbol: str,
        timeframe: str,
        from_date: str,
        to_date: str,
        asset_type: Optional[str] = None,
    ) -> Path:
        """Construct the canonical on-disk path for a dataset."""
        ...

    @staticmethod
    def delete_data_file(
        source: str,
        symbol: str,
        timeframe: str,
        from_date: str,
        to_date: str,
        asset_type: Optional[str] = None,
    ) -> bool:
        """Delete the dataset resolved by :meth:`build_data_path`."""
        ...

    @staticmethod
    def read_file(path: Path, columns: Optional[list[str]] = None) -> pl.DataFrame:
        """Load a Parquet dataset located at ``path`` into a Polars dataframe."""
        ...


class ParquetDataStore(DataStoreInterface):
    """Filesystem-backed dataset store that persists data using Parquet via Polars."""

    FILE_EXTENSION = FILE_EXTENSION

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def _path_for(self, key: str) -> Path:
        """Get the full path for a given dataset key (relative path or name)."""
        return self.root / f"{key}{self.FILE_EXTENSION}"

    def save(self, key: str, df: pl.DataFrame) -> None:
        path = self._path_for(key)
        tmp_path = path.with_suffix(f"{self.FILE_EXTENSION}.tmp")
        df.write_parquet(
            tmp_path,
            compression="zstd",
            use_pyarrow=False,
        )
        tmp_path.replace(path)

    def read(self, key: str, columns: Optional[list[str]] = None, **_: Any) -> pl.DataFrame:
        path = self._path_for(key)
        if not path.exists():
            raise FileNotFoundError(f"No such dataset: {key}")
        return self.read_file(path, columns=columns)

    def delete(self, key: str) -> None:
        path = self._path_for(key)
        if path.exists():
            path.unlink()

    def list(self, prefix: Optional[str] = None) -> list[str]:
        files = self.root.glob(f"*{self.FILE_EXTENSION}")
        keys = [f.stem for f in files]
        if prefix:
            keys = [k for k in keys if k.startswith(prefix)]
        return keys

    @staticmethod
    def read_file(path: Path, columns: Optional[list[str]] = None) -> pl.DataFrame:
        """Read a Parquet dataset from ``path`` into a Polars DataFrame."""
        if not path.exists():
            raise FileNotFoundError(f"Dataset not found at {path}")
        return pl.read_parquet(
            path,
            columns=columns,
            use_pyarrow=False,
        )

    @staticmethod
    def build_data_path(
        source: str,
        symbol: str,
        timeframe: str,
        from_date: str,
        to_date: str,
        asset_type: Optional[str] = None,
    ) -> Path:
        """
        Construct the full file path for saving Parquet data according to the structure:
        data_folder_path/source[/asset_type]/symbol/timeframe/fromDate-toDate.parquet
        Dates are formatted as ddMMyyyyhhmm.
        Symbol is sanitized: '/' and ':' -> '_', ' ' -> '_'
        No parameter validation or existence checks are performed.
        data_folder_path is taken from config.py
        """

        def fmt(dt: str) -> str:
            # Accepts canonical or legacy formats, returns ddMMyyyyhhmm
            d = parse_datetime_string(dt)
            return d.strftime("%d%m%Y%H%M")

        def sanitize(s: str) -> str:
            # Replace filesystem-unsafe chars with underscore
            return s.replace("/", "_").replace(":", "_").replace(" ", "_")

        data_folder_path = config.get_settings().data_folder_path
        fname = f"{fmt(from_date)}-{fmt(to_date)}{FILE_EXTENSION}"

        if asset_type is not None:
            return (
                Path(data_folder_path)
                / sanitize(source)
                / sanitize(asset_type.lower())
                / sanitize(symbol)
                / sanitize(timeframe)
                / fname
            )
        else:
            return (
                Path(data_folder_path)
                / sanitize(source)
                / sanitize(symbol)
                / sanitize(timeframe)
                / fname
            )

    @staticmethod
    def delete_data_file(
        source: str,
        symbol: str,
        timeframe: str,
        from_date: str,
        to_date: str,
        asset_type: Optional[str] = None,
    ) -> bool:
        """
        Delete a Parquet data file by reconstructing its path.

        Returns:
            True if file was deleted, False if file didn't exist
        """
        file_path = ParquetDataStore.build_data_path(
            source,
            symbol,
            timeframe,
            from_date,
            to_date,
            asset_type=asset_type,
        )
        if file_path.exists():
            file_path.unlink()
            return True
        return False