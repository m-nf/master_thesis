# Application for backtesting algorithmic strategies with GUI
This application offers creating, backtesting of trading strategies and data download. All funcionality is available via GUI, except strategy creation. Results of backtesting and user configurations  are saved to local database. Historical data is saved in file system in parquet format.

The application uses project Backtesting.py (https://github.com/kernc/backtesting.py) as backtesting engine.

Technologies used : PySide6, FastAPI, Pydantic, Polars, Pandas, PyArrow, SQLAlchemy, Parquet, SQLite

Whole thesis: https://vskp.vse.cz/english/98736

## Features
- Data download
- Backtesting
- Saving results to database
- Results analysis
- GUI
- Client-server architecture

## Project Structure
<img width="921" height="1211" alt="Component_diagram_final_version" src="https://github.com/user-attachments/assets/d2d49514-2992-442b-ac84-3dd69e73def7" />

## GUI Example
<img width="1289" height="746" alt="gui_main_download" src="https://github.com/user-attachments/assets/c1c6410e-afba-49ff-8981-9a80c9c7a85e" />
<img width="1289" height="747" alt="gui_main_backtest" src="https://github.com/user-attachments/assets/3b099534-51b2-463f-a37c-6e0c6e986d8b" />
<img width="1289" height="747" alt="gui_main_results" src="https://github.com/user-attachments/assets/dd3e6a94-4a8d-49fb-960f-f24f36fc4fc0" />
