"""
Pydantic validation models for GUI forms.

Separate validation logic from UI code for better testability and reuse.
"""
from pydantic import BaseModel, field_validator
from typing import Literal, Optional, List
import re

from utils.datetime_utils import format_datetime_string, parse_datetime_string


# ======================= SETUP FORM MODELS ====================================================================

class LocalModeForm(BaseModel):
    """Validation schema for running server and GUI on the same machine.

    The model ensures that the host, port, and filesystem paths captured by
    the setup wizard meet basic formatting requirements before the application
    writes them to ``config.py``.
    """
    
    mode: Literal["both"] = "both"
    server_host: str
    server_port: int
    local_database_path: str
    data_folder_path: str
    
    @field_validator("server_host")
    @classmethod
    def validate_host(cls, v: str) -> str:
        """Ensure the host resembles a hostname or IP address.

        Args:
            v: Raw host string provided by the user.

        Returns:
            str: Trimmed host string that may include ``localhost`` or a domain name.

        Raises:
            ValueError: If the field is empty or does not match the relaxed
            hostname/IP regex.
        """
        v = v.strip()
        if not v:
            raise ValueError("Host cannot be empty")
        
        # Simple hostname/IP pattern - allows localhost, IPs, domains
        # More permissive to allow development scenarios
        if not re.match(r'^[a-zA-Z0-9]([a-zA-Z0-9\-\.]*[a-zA-Z0-9])?$', v):
            raise ValueError("Invalid host format (use IP address or hostname)")
        
        return v
    
    @field_validator("server_port")
    @classmethod
    def validate_port(cls, v: int) -> int:
        """Ensure the port falls inside the TCP range.

        Args:
            v: Numeric port value submitted by the user.

        Returns:
            int: Unmodified port when it lies between 1 and 65535.

        Raises:
            ValueError: If the port number falls outside the inclusive range.
        """
        if not (1 <= v <= 65535):
            raise ValueError("Port must be between 1 and 65535")
        return v
    
    @field_validator("local_database_path")
    @classmethod
    def validate_db_path(cls, v: str) -> str:
        """Ensure the database path is not blank.

        Args:
            v: Raw filesystem path string captured from the wizard.

        Returns:
            str: Trimmed non-empty path.

        Raises:
            ValueError: If the user leaves the field empty.
        """
        v = v.strip()
        if not v:
            raise ValueError("Database path cannot be empty")
        # Could add path format validation here
        return v
    
    @field_validator("data_folder_path")
    @classmethod
    def validate_data_path(cls, v: str) -> str:
        """Ensure the download folder path is not blank.

        Args:
            v: Raw filesystem path string captured from the wizard.

        Returns:
            str: Trimmed non-empty path.

        Raises:
            ValueError: If the user leaves the field empty.
        """
        v = v.strip()
        if not v:
            raise ValueError("Data folder path cannot be empty")
        # Could add path format validation here
        return v


class RemoteModeForm(BaseModel):
    """Validation schema for GUI-only mode connecting to a remote server."""
    
    mode: Literal["gui"] = "gui"
    server_host: str
    server_port: int
    auth_token: str
    
    @field_validator("server_host")
    @classmethod
    def validate_host(cls, v: str) -> str:
        """Ensure the host resembles a hostname or IP address.

        Args:
            v: Raw host string provided by the user.

        Returns:
            str: Trimmed host string suitable for TCP connections.

        Raises:
            ValueError: If empty or malformed.
        """
        v = v.strip()
        if not v:
            raise ValueError("Host cannot be empty")
        
        # Simple hostname/IP pattern
        if not re.match(r'^[a-zA-Z0-9]([a-zA-Z0-9\-\.]*[a-zA-Z0-9])?$', v):
            raise ValueError("Invalid host format (use IP address or hostname)")
        
        return v
    
    @field_validator("server_port")
    @classmethod
    def validate_port(cls, v: int) -> int:
        """Ensure the port falls inside the TCP range.

        Args:
            v: Numeric port value submitted by the user.

        Returns:
            int: Unmodified port when it lies between 1 and 65535.

        Raises:
            ValueError: If the port number falls outside the inclusive range.
        """
        if not (1 <= v <= 65535):
            raise ValueError("Port must be between 1 and 65535")
        return v
    
    @field_validator("auth_token")
    @classmethod
    def validate_token(cls, v: str) -> str:
        """Ensure the remote authorization token is provided.

        Args:
            v: Token string copied from the remote server.

        Returns:
            str: Trimmed token.

        Raises:
            ValueError: If the user forgets to input a token.
        """
        v = v.strip()
        if not v:
            raise ValueError("Authorization token is required for remote mode")
        return v


# ======================= DOWNLOAD PAGE MODELS ================================================================

MULTI_ENTRY_SEPARATOR = re.compile(r"[\n,;]+")


class DownloadConfigForm(BaseModel):
    """Validation schema shared by save/download flows on the GUI.

    Field constraints mirror ``DownloadConfiguration`` so that invalid data is
    caught before the API call is issued.
    """
    
    source: str
    symbol: str
    timeframe: str
    from_date: str  # ISO format datetime string
    to_date: str    # ISO format datetime string
    asset_type: Optional[str] = None  # Optional, required for Investing.com
    
    @field_validator("source")
    @classmethod
    def validate_source(cls, v: str) -> str:
        """Ensure the data source fits database constraints.

        Args:
            v: User-provided data source string.

        Returns:
            str: Sanitized data source string ready for persistence.

        Raises:
            ValueError: If empty or longer than 255 characters.
        """
        v = v.strip()
        if not v:
            raise ValueError("Data source cannot be empty")
        if len(v) > 255:
            raise ValueError("Data source must be 255 characters or less")
        return v
    
    @field_validator("symbol")
    @classmethod
    def validate_symbol(cls, v: str) -> str:
        """Ensure the trading pair fits database constraints.

        Args:
            v: User-provided symbol string.

        Returns:
            str: Sanitized symbol string ready for persistence.

        Raises:
            ValueError: If empty or longer than 255 characters.
        """
        v = v.strip()
        if not v:
            raise ValueError("Symbol/trading pair cannot be empty")
        if len(v) > 255:
            raise ValueError("Symbol must be 255 characters or less")
        return v
    
    @field_validator("timeframe")
    @classmethod
    def validate_timeframe(cls, v: str) -> str:
        """Ensure the timeframe fits database constraints.

        Args:
            v: User-provided timeframe string.

        Returns:
            str: Sanitized timeframe string ready for persistence.

        Raises:
            ValueError: If empty or longer than 255 characters.
        """
        v = v.strip()
        if not v:
            raise ValueError("Timeframe cannot be empty")
        if len(v) > 255:
            raise ValueError("Timeframe must be 255 characters or less")
        return v
    
    @field_validator("asset_type")
    @classmethod
    def validate_asset_type(cls, v: Optional[str]) -> Optional[str]:
        """Ensure the optional asset type respects DB length limits.

        Args:
            v: Optional asset type string such as ``stocks`` or ``forex``.

        Returns:
            Optional[str]: ``None`` when blank, otherwise the trimmed value.

        Raises:
            ValueError: If the trimmed value exceeds 255 characters.
        """
        if v is None:
            return None
        v = v.strip()
        if not v:  # Empty string becomes None
            return None
        if len(v) > 255:
            raise ValueError("Asset type must be 255 characters or less")
        return v
    
    @field_validator("from_date", "to_date")
    @classmethod
    def validate_dates(cls, v: str) -> str:
        """Normalize and validate the ISO-style date inputs.

        Args:
            v: Date string in ``dd/MM/yyyy hh:mm:ss`` format (UTC).

        Returns:
            str: Normalized ISO string returned by ``format_datetime_string``.

        Raises:
            ValueError: If empty, longer than 255 characters, or fails parsing.
        """
        v = v.strip()
        if not v:
            raise ValueError("Date cannot be empty")
        if len(v) > 255:
            raise ValueError("Date must be 255 characters or less")
        try:
            return format_datetime_string(v)
        except ValueError as exc:
            raise ValueError(
                "Invalid date format (expected 'dd/MM/yyyy hh:mm:ss' in UTC)"
            ) from exc
    
    def validate_date_range(self) -> None:
        """Ensure ``from_date`` precedes ``to_date``.

        Raises:
            ValueError: If the chronological order is invalid.
        """
        from_dt = parse_datetime_string(self.from_date)
        to_dt = parse_datetime_string(self.to_date)
        if from_dt >= to_dt:
            raise ValueError("From date must be before To date")
    
    def validate_asset_type_for_source(self) -> None:
        """Enforce provider-specific requirements for ``asset_type``.

        Raises:
            ValueError: If Investing.com/DukasCopy requires an asset type and
            it is missing, or if a value is provided for sources that forbid it.
        """
        is_type_needed = "investing" in self.source.lower() or "dukascopy" in self.source.lower()
        
        if is_type_needed:
            if not self.asset_type:
                raise ValueError("Asset type is required when using Investing.com, DukasCopy Bank as data source")
        else:
            if self.asset_type:
                raise ValueError(f"Asset type must be empty for {self.source} data source")

    def parse_symbol_entries(self) -> List[str]:
        """Split multi-line/multi-delimiter symbol input into a list.

        Returns:
            list[str]: Sanitized entries suitable for API payloads.
        """
        return self._parse_multi_entries(self.symbol, "symbol")

    def parse_timeframe_entries(self) -> List[str]:
        """Split multi-line/multi-delimiter timeframe input into a list.

        Returns:
            list[str]: Sanitized entries suitable for API payloads.
        """
        return self._parse_multi_entries(self.timeframe, "timeframe")

    @staticmethod
    def _parse_multi_entries(raw_value: str, field_name: str) -> List[str]:
        """Helper for parsing newline/comma separated entries.

        Args:
            raw_value: Raw string typed by the user.
            field_name: Label used in error messages.

        Returns:
            list[str]: Sanitized entries.

        Raises:
            ValueError: If no entries remain after trimming.
        """
        entries = [part.strip() for part in MULTI_ENTRY_SEPARATOR.split(raw_value) if part.strip()]
        if not entries:
            raise ValueError(
                f"{field_name}: Please provide at least one value (separate by newline, comma, or semicolon)."
            )
        return entries


def validate_config_name(name: str) -> str:
    """Validate dialog-provided configuration names.

    Args:
        name: Raw string captured from the dialog prompt.

    Returns:
        str: Trimmed configuration name accepted by the database.

    Raises:
        ValueError: If the name is empty or longer than 255 characters.
    """
    name = name.strip()
    if not name:
        raise ValueError("Configuration name cannot be empty")
    if len(name) > 255:
        raise ValueError("Configuration name must be 255 characters or less")
    return name
