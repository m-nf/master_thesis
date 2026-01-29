"""Convenient exports for the Parquet-backed data store package."""

from __future__ import annotations

import config as _config

from .data_store import DataStoreInterface, ParquetDataStore

# Backwards compatibility: code and tests can still reference ``parquet_store.config``.
config = _config

# Alias retaining the historic ParquetStore name for older imports.
ParquetStore = ParquetDataStore

__all__ = ["DataStoreInterface", "ParquetDataStore", "ParquetStore", "config"]
