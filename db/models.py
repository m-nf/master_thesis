"""
SQLAlchemy ORM models for backtesting application.

Defines database schema for:
- Backtest configurations
- Execution logs
- Results storage
- Data source metadata
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import String, Integer, Float, DateTime, Text, Boolean, JSON
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Common SQLAlchemy declarative base for all ORM entities."""

    pass

class DownloadedData(Base):
    """Metadata describing a downloaded dataset stored on disk.

    Each row captures the market symbol, timeframe, and raw date span so the
    GUI can list what has already been collected and avoid redundant jobs.
    """
    __tablename__ = "downloaded_data"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(50), nullable=False, index=True) # e.g., "AAPL", "BTC/USD"
    source: Mapped[str] = mapped_column(String(255), nullable=False)  # e.g., "Yahoo Finance", "Investing.com"
    asset_type: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # e.g., "stock", "crypto", blank for non-Investing sources
    timeframe: Mapped[str] = mapped_column(String(20), nullable=False, index=True)  # e.g., "1d", "1h"
    from_date: Mapped[str] = mapped_column(String(255), nullable=False)
    to_date: Mapped[str] = mapped_column(String(255), nullable=False)
    
    #last_updated: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    #file_path: Mapped[str] = mapped_column(String(500), nullable=False)  # Path to Parquet file
    #row_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    def __repr__(self) -> str:
        return f"<DownloadedData(id={self.id}, symbol='{self.symbol}')>"

class DownloadConfiguration(Base):
    """Reusable template describing how to download a dataset.

    The task manager reads from this table to enqueue downloads with the same
    parameters (source, timeframe, symbol, and dates) on demand.
    """
    __tablename__ = "download_configuration"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    source: Mapped[str] = mapped_column(String(255), nullable=False)
    asset_type: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # e.g., "stock", "crypto", blank for non-Investing sources
    symbol: Mapped[str] = mapped_column(String(255), nullable=False) # e.g., "AAPL", "BTC/USD"
    timeframe: Mapped[str] = mapped_column(String(255), nullable=False)  # e.g., "1d", "1h"
    from_date: Mapped[str] = mapped_column(String(255), nullable=False)
    to_date: Mapped[str] = mapped_column(String(255), nullable=False)
    
    def __repr__(self) -> str:
        return f"<DownloadConfiguration(id={self.id}, name='{self.name}')>"

class BacktestConfiguration(Base):
    """Persisted blueprint for running a backtest strategy.

    Couples the market selection with the strategy identifier and JSON
    parameters, enabling reproducible experiments directly from the GUI.
    """
    __tablename__ = "backtest_configuration"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    source: Mapped[str] = mapped_column(String(255), nullable=False)
    asset_type: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # e.g., "stock", "crypto", blank for non-Investing sources
    symbol: Mapped[str] = mapped_column(String(255), nullable=False) # e.g., "AAPL", "BTC/USD"
    timeframe: Mapped[str] = mapped_column(String(255), nullable=False)  # e.g., "1d", "1h"
    from_date: Mapped[str] = mapped_column(String(255), nullable=False)
    to_date: Mapped[str] = mapped_column(String(255), nullable=False)
    strategy: Mapped[str] = mapped_column(String(255), nullable=False)
    strat_params: Mapped[dict] = mapped_column(JSON, nullable=False)
    
    def __repr__(self) -> str:
        return f"<BacktestConfiguration(id={self.id}, name='{self.name}')>"


class BacktestResult(Base):
    """Outcome entry summarizing a finished backtest run."""

    __tablename__ = "backtest_results"    
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    source: Mapped[str] = mapped_column(String(255), nullable=False)
    asset_type: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)  # e.g., "stock", "crypto", blank for non-Investing sources
    symbol: Mapped[str] = mapped_column(String(255), nullable=False) # e.g., "AAPL", "BTC/USD"
    timeframe: Mapped[str] = mapped_column(String(255), nullable=False)  # e.g., "1d", "1h"
    from_date: Mapped[str] = mapped_column(String(255), nullable=False)
    to_date: Mapped[str] = mapped_column(String(255), nullable=False)
    strategy: Mapped[str] = mapped_column(String(255), nullable=False)
    strat_params: Mapped[dict] = mapped_column(JSON, nullable=False)
    results_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    return_value: Mapped[Optional[float]] = mapped_column("return", Float, nullable=True)
    cagr: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    sharpe_ratio: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    max_drawdown: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    number_of_trades: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    winrate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    profit_factor: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    plot: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    execution_time_seconds: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    def __repr__(self) -> str:
        return f"<BacktestResult(id={self.id}, config_id={self.id}, status='{self.name}')>"

"""
class ExecutionLog(Base):
    __tablename__ = "execution_logs"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    level: Mapped[str] = mapped_column(String(20), nullable=False)  # INFO, WARNING, ERROR, etc.
    message: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Optional context
    module: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    function: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    extra_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Timestamp
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    def __repr__(self) -> str:
        return f"<ExecutionLog(id={self.id}, level='{self.level}', message='{self.message[:50]}...')>"
"""