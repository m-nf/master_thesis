import sys
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Optional, Tuple, cast

from PySide6.QtWidgets import QApplication
from gui.main_window import MainWindow
from gui.form_setup_window import FormSetupWindow
from client.network_client import NetworkClient

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routers import download, database, status, backtest
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import config, utils.utils as utils

def setup_gui(host: str, port: int, auth_token: str) -> None:
    """Start the PySide6 GUI (blocks until GUI exits). Reuses existing QApplication if present."""
    qt_app = cast(QApplication, QApplication.instance() or QApplication(sys.argv))
    network_client = NetworkClient(host, port, auth_token)

    window = MainWindow(qt_app, network_client)
    window.show()
    qt_app.exec()

def run_setup_form() -> bool:
    """Run initial setup form. Reuses existing QApplication if present.

    Returns None if the user cancels (closes the window), signaling caller to terminate.
    """
    fm_app = cast(QApplication, QApplication.instance() or QApplication(sys.argv))
    form_window = FormSetupWindow(fm_app)
    form_window.show()
    fm_app.exec()
    # If user closed the setup window via X, terminate by returning None
    return getattr(form_window, "was_cancelled", False)

def create_server_app() -> FastAPI:
    """Create FastAPI app with lifespan and routers."""
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Startup: initialize resources (DB, caches, background tasks, etc.)
        from db.database import init_db, close_db
        
        print("Initializing database...")
        await init_db()
        print("Database initialized successfully")
        
        yield
        
        # Shutdown: cleanup resources
        print("Closing database connections...")
        await close_db()
        print("Database connections closed")

    app = FastAPI(title="Backtesting Server", version="0.1.0", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.get_settings().allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Token verification dependency using config-based token
    security = HTTPBearer()

    def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> None:
        """Verify bearer token against the configured whitelist (single-token)."""
        settings = config.get_settings()
        valid_token = settings.auth_token
        if not valid_token or credentials.credentials != valid_token:
            raise HTTPException(status_code=403, detail="Invalid or missing token")

    # Protect all API routes with token verification dependency
    app.include_router(
        download.router,
        prefix="/api/download",
        tags=["download"],
        dependencies=[Depends(verify_token)],
    )
    app.include_router(
        database.router,
        prefix="/api/database",
        tags=["database"],
        dependencies=[Depends(verify_token)],
    )

    app.include_router(
        status.router,
        prefix="/api/status",
        tags=["status"],
        dependencies=[Depends(verify_token)],
    )

    app.include_router(
        backtest.router,
        prefix="/api/backtest",
        tags=["backtest"],
        dependencies=[Depends(verify_token)],
    )

    return app

def _start_uvicorn_in_thread(asgi_app: FastAPI, host: str, port: int) -> Tuple[Any, threading.Thread]:
    """
    Start uvicorn Server in background thread and return (server_obj, thread).
    server_obj.should_exit = True can be set to request shutdown.
    """
    try:
        from uvicorn import Config, Server
    except Exception as exc:
        raise RuntimeError("uvicorn is required to run the embedded server. Install with: pip install 'uvicorn[standard]'") from exc

    config = Config(app=asgi_app, host=host, port=port, log_level="info", loop="asyncio")
    server: Any = Server(config=config)

    thread = threading.Thread(target=server.run, daemon=True, name="uvicorn-thread")
    thread.start()
    return server, thread

def _run_uvicorn_blocking(asgi_app: FastAPI, host: str, port: int) -> None:
    """Run uvicorn in the current thread (server-only mode)."""
    try:
        import uvicorn
    except Exception as exc:
        raise RuntimeError("uvicorn is required to run the server. Install with: pip install 'uvicorn[standard]'") from exc

    uvicorn.run(asgi_app, host=host, port=port, log_level="info")

def env_file_check(is_from_console: bool):
    """Check if .env file exists, if not --> terminate program."""
    env_path = Path(".env")
    if not env_path.is_file():
        if is_from_console:
            print(".env file not found. Create .env in root folder.", file=sys.stderr)
        else:
            utils.popup_missing_env_warning()
        sys.exit(1)
   
def main(argv: Optional[list] = None) -> int:
    is_from_console = utils.launched_from_console()
    env_file_check(is_from_console)
           
    args = utils.parse_args(argv)
    if not is_from_console:
        terminate = run_setup_form() # inputs go into .env file
        print(f"Setup form terminated with: {terminate}")
        if terminate:
            return 0
        mode = config.get_settings().mode
    else:
        mode = args.mode or "both"
        if mode != "server":
            terminate = run_setup_form() # inputs go into .env file
            if terminate:
                return 0

    settings = config.get_settings()
    host = settings.server_host
    port = settings.server_port
    auth_token = settings.auth_token

    # Decide behavior based on mode
    if mode == "server":
        # Server-only (blocking). Useful when running on remote machine.
        try:
            _run_uvicorn_blocking(app, host, port)
        except KeyboardInterrupt:
            # graceful exit on Ctrl+C
            return 0
        except Exception as exc:
            print(f"Server failed to start: {exc}", file=sys.stderr)
            return 2
        return 0

    if mode == "gui":
        # GUI-only (client connecting to remote server)
        setup_gui(host, port, auth_token)
        return 0

    if mode == "both":
        # start server in background and run GUI in foreground
        try:
            server_obj, server_thread = _start_uvicorn_in_thread(app, host, port)
        except Exception as exc:
            print(f"Failed to start embedded server: {exc}", file=sys.stderr)
            return 3

        try:
            setup_gui(host, port, auth_token)
        finally:
            # When GUI exits, request server shutdown and wait a bit.
            try:
                server_obj.should_exit = True
                server_thread.join(timeout=5)
            except Exception:
                pass

    return 0

app = create_server_app()  # Exposed for uvicorn: `uvicorn main:app`
if __name__ == "__main__":
    raise SystemExit(main())
    raise SystemExit(main())












