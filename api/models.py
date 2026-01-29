"""
Pydantic models for API request/response validation.

All API endpoints use these models for automatic validation,
serialization, and OpenAPI documentation.
"""

from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional, List, Dict, Any

from utils.datetime_utils import format_datetime_string
import constants


INVALID_DATE_FORMAT_MSG = "Invalid date format (expected 'dd/MM/yyyy hh:mm:ss' in UTC): {value}"


def _normalize_datetime_field(value: str) -> str:
    """Convert any datetime-like string to the canonical format used by the app."""

    try:
        return format_datetime_string(value)
    except ValueError as exc:
        raise ValueError(INVALID_DATE_FORMAT_MSG.format(value=value)) from exc


def _strip_or_none(value: Optional[str]) -> Optional[str]:
    """Trim whitespace and convert empty strings to None."""

    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _clean_string_list(values: Optional[List[str]]) -> Optional[List[str]]:
    """Normalize optional lists by stripping entries and dropping empties."""

    if not values:
        return None
    cleaned = []
    for entry in values:
        trimmed = entry.strip()
        if trimmed:
            cleaned.append(trimmed)
    return cleaned or None


# ======================= Database Router Models =======================

class DownloadConfigurationBase(BaseModel):
    """Base model for download configuration."""
    name: str = Field(..., min_length=1, description="Configuration name")
    source: str = Field(..., min_length=1, description="Data source (e.g., binance, yahoo)")
    symbol: str = Field(..., min_length=1, description="Trading pair or ticker")
    timeframe: str = Field(..., min_length=1, description="Timeframe (e.g., 1d, 1h)")
    from_date: str = Field(..., description="Start date in ISO format")
    to_date: str = Field(..., description="End date in ISO format")
    asset_type: Optional[str] = Field(None, description="Optional asset type (required for some sources)")

    @field_validator('from_date', 'to_date')
    @classmethod
    def validate_date_format(cls, v: str) -> str:
        """Validate the shared UTC datetime format and normalize input."""
        return _normalize_datetime_field(v)

    @field_validator('name', 'source', 'symbol', 'timeframe')
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        """Strip whitespace from string fields."""
        return v.strip()

    @field_validator('asset_type')
    @classmethod
    def normalize_asset_type(cls, v: Optional[str]) -> Optional[str]:
        """Ensure asset_type is consistently stored as None or a trimmed string."""
        return _strip_or_none(v)


class DownloadConfigurationCreate(DownloadConfigurationBase):
    """Model for creating a new download configuration."""
    pass


class DownloadConfigurationResponse(DownloadConfigurationBase):
    """Model for download configuration response."""
    id: int = Field(..., description="Configuration ID")

    model_config = ConfigDict(from_attributes=True)


class BacktestConfigurationBase(DownloadConfigurationBase):
    """Base model for backtest configuration."""
    strat_params: Dict[str, Any] = Field(..., description="Strategy parameters as JSON")
    strategy: str = Field(..., description="Strategy identifier from STRATEGY_LIST")

    @field_validator('strategy')
    @classmethod
    def validate_strategy(cls, v: str) -> str:
        normalized = v.strip()
        if normalized not in constants.STRATEGY_LIST:
            raise ValueError(
                f"Unknown strategy '{v}'. Must be one of: {', '.join(constants.STRATEGY_LIST)}"
            )
        return normalized


class BacktestConfigurationCreate(BacktestConfigurationBase):
    """Model for creating a new backtest configuration."""
    pass


class BacktestConfigurationResponse(BacktestConfigurationBase):
    """Model for backtest configuration response."""
    id: int = Field(..., description="Configuration ID")

    model_config = ConfigDict(from_attributes=True)


class BacktestResultResponse(BaseModel):
    """Model for persisted backtest execution results."""
    id: int
    name: str
    source: str
    asset_type: Optional[str]
    symbol: str
    timeframe: str
    from_date: str
    to_date: str
    strategy: str
    strat_params: Dict[str, Any]
    results_json: Optional[Dict[str, Any]]
    return_value: Optional[float] = Field(None, serialization_alias="return")
    cagr: Optional[float]
    sharpe_ratio: Optional[float]
    max_drawdown: Optional[float]
    number_of_trades: Optional[int]
    winrate: Optional[float]
    profit_factor: Optional[float]
    plot: Optional[str]
    execution_time_seconds: Optional[float]
    started_at: Optional[str]
    completed_at: Optional[str]

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class BacktestResultsQuery(BaseModel):
    """Filter payload for querying backtest results."""

    symbols: Optional[List[str]] = None
    strategies: Optional[List[str]] = None
    timeframes: Optional[List[str]] = None

    @field_validator("symbols", "strategies", "timeframes")
    @classmethod
    def normalize_lists(cls, value: Optional[List[str]]) -> Optional[List[str]]:
        return _clean_string_list(value)


class DeleteBacktestResultsRequest(BaseModel):
    """Request model for deleting backtest results."""

    result_ids: List[int] = Field(..., min_length=1, description="List of backtest result IDs")


class DeleteBacktestResultsResponse(BaseModel):
    """Response payload summarizing deleted backtest results."""

    deleted_count: int
    result_ids: List[int]


class DeleteDownloadConfigurationsRequest(BaseModel):
    """Request model for deleting download configurations."""
    config_ids: List[int] = Field(..., min_length=1, description="List of configuration IDs to delete")


class DeleteDownloadConfigurationsResponse(BaseModel):
    """Response model for delete operation."""
    deleted_count: int = Field(..., description="Number of configurations deleted")
    config_ids: List[int] = Field(..., description="IDs that were deleted")


class DeleteBacktestConfigurationsRequest(BaseModel):
    """Request model for deleting backtest configurations."""
    config_ids: List[int] = Field(..., min_length=1, description="List of configuration IDs to delete")


class DeleteBacktestConfigurationsResponse(BaseModel):
    """Response model for delete backtest configuration operation."""
    deleted_count: int = Field(..., description="Number of configurations deleted")
    config_ids: List[int] = Field(..., description="IDs that were deleted")


class DeleteDownloadedDataRequest(BaseModel):
    """Request model for deleting downloaded data records."""
    data_ids: List[int] = Field(..., min_length=1, description="List of downloaded data IDs to delete")


class DeleteDownloadedDataResponse(BaseModel):
    """Response model for delete downloaded data operation."""
    deleted_count: int = Field(..., description="Number of data records deleted")
    data_ids: List[int] = Field(..., description="IDs that were deleted")
    files_deleted: int = Field(..., description="Number of Parquet files deleted")


class DownloadedDataResponse(BaseModel):
    """Model for downloaded data record response."""
    id: int
    symbol: str
    source: str
    asset_type: Optional[str]
    timeframe: str
    from_date: str
    to_date: str

    model_config = ConfigDict(from_attributes=True)


class ReloadDatabaseResponse(BaseModel):
    """Database reload response."""
    status: str
    message: str
    config: dict


# ======================= Download Router Models =======================

class DownloadDataRequest(BaseModel):
    """Request model for data download."""
    source: str = Field(..., min_length=1, description="Data source")
    symbols: List[str] = Field(..., min_length=1, description="List of trading pairs or tickers")
    timeframes: List[str] = Field(..., min_length=1, description="List of timeframes")
    from_date: str = Field(..., description="Start date in ISO format")
    to_date: str = Field(..., description="End date in ISO format")
    asset_type: Optional[str] = Field(None, description="Optional asset type")

    @field_validator('from_date', 'to_date')
    @classmethod
    def validate_date_format(cls, v: str) -> str:
        """Validate the shared UTC datetime format and normalize input."""
        return _normalize_datetime_field(v)

    @field_validator('source')
    @classmethod
    def strip_source(cls, v: str) -> str:
        """Strip whitespace and validate non-empty."""
        stripped = v.strip()
        if not stripped:
            raise ValueError("Field cannot be empty or whitespace")
        return stripped

    @field_validator('symbols', 'timeframes')
    @classmethod
    def validate_non_empty_list(cls, v: List[str]) -> List[str]:
        """Ensure lists are non-empty and values trimmed."""
        if not v:
            raise ValueError("List cannot be empty")
        cleaned = []
        for entry in v:
            trimmed = entry.strip()
            if not trimmed:
                continue
            if len(trimmed) > 255:
                raise ValueError("Entries must be 255 characters or less")
            cleaned.append(trimmed)
        if not cleaned:
            raise ValueError("List cannot contain only empty values")
        return cleaned

    @field_validator('asset_type')
    @classmethod
    def strip_asset_type(cls, v: Optional[str]) -> Optional[str]:
        """Strip whitespace from asset_type, return None if empty."""
        return _strip_or_none(v)


class DownloadDataResponse(BaseModel):
    """Response model for download initiation."""
    task_id: str = Field(..., description="Task ID for status tracking")
    status: str = Field(..., description="Initial status (accepted)")
    message: str = Field(..., description="Human-readable message")
    source: str
    symbols: List[str]
    timeframes: List[str]
    from_date: str
    to_date: str


class DownloadStatusResponse(BaseModel):
    """Response model for download status."""
    task_id: str
    status: str
    progress_message: Optional[str] = None
    rows_fetched: Optional[int] = None
    batches_completed: Optional[int] = None
    error_message: Optional[str] = None
    result: Optional[dict] = None


# ======================= Backtest Router Models =======================

class BacktestRunRequest(BaseModel):
    """Request model for triggering a backtest run."""
    source: str = Field(..., min_length=1)
    symbols: List[str] = Field(..., min_length=1)
    timeframes: List[str] = Field(..., min_length=1)
    from_date: str = Field(...)
    to_date: str = Field(...)
    strategy: str = Field(...)
    strat_params: Dict[str, Any] = Field(default_factory=dict)
    asset_type: Optional[str] = None

    @field_validator('from_date', 'to_date')
    @classmethod
    def validate_dates(cls, value: str) -> str:
        return _normalize_datetime_field(value)

    @field_validator('symbols', 'timeframes')
    @classmethod
    def non_empty_list(cls, items: List[str]) -> List[str]:
        if not items:
            raise ValueError("List cannot be empty")
        cleaned = [entry.strip() for entry in items if entry.strip()]
        if not cleaned:
            raise ValueError("List cannot contain only blank entries")
        return cleaned

    @field_validator('strategy')
    @classmethod
    def validate_strategy(cls, value: str) -> str:
        normalized = value.strip()
        if normalized not in constants.STRATEGY_LIST:
            raise ValueError(
                f"Unknown strategy '{value}'. Must be one of: {', '.join(constants.STRATEGY_LIST)}"
            )
        return normalized

    @field_validator('asset_type')
    @classmethod
    def normalize_asset_type(cls, value: Optional[str]) -> Optional[str]:
        return _strip_or_none(value)


class BacktestRunResponse(BaseModel):
    """Response after accepting a backtest run request."""
    task_id: str
    status: str
    message: str
    strategy: str
    symbols: List[str]
    timeframes: List[str]
    from_date: str
    to_date: str


class BacktestStatusResponse(BaseModel):
    """Task status payload for backtests."""
    task_id: str
    status: str
    progress_message: Optional[str] = None
    error_message: Optional[str] = None
    result: Optional[dict] = None


# ======================= Status Router Models =======================

class TaskOverviewResponse(BaseModel):
    """Model for task overview (can be extended as needed)."""
    pass  # Returns raw dict from task_manager for now


class TaskDetailResponse(BaseModel):
    """Model for single task detail (can be extended as needed)."""
    pass  # Returns raw dict from task_manager for now
