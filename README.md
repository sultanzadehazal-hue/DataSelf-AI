# DataSelf AI v1.0

A local web application for CSV/XLSX data analysis, data-quality checks, ERP invoice rules, diagnostic history, and an optional cloud-powered AI Analyst.

## Features

- CSV and XLSX file analysis (up to 20 MB)
- Detection of missing values, exact duplicate rows, negative and zero amounts
- Invoice checks using `supplier_id`, `invoice_number`, and `amount`
- Local diagnostic history and chat storage in SQLite
- Russian, English, and Azerbaijani interface/response localization
- Optional AI Analyst through an OpenAI-compatible API endpoint

## Scope and limitations

This is a local analytics prototype. Version 1.0 does **not** connect directly to Oracle or SAP databases, write changes to ERP systems, automatically repair data, or guarantee detection of every business issue. It analyzes uploaded files using available columns and implemented rules. Review results before making business decisions.

## Requirements

- Python 3.10 or newer
- Internet connection for installing dependencies
- Optional API key for cloud AI features

## Run on Windows 10/11

1. Install Python 3.10 or newer and enable **Add Python to PATH**.
2. Extract the project folder.
3. Double-click `START_DATASELF_AI.bat`.
4. On first launch, the script creates `.venv` and installs packages from `requirements.txt`.
5. The app opens at http://127.0.0.1:8000. Keep the terminal window open while using it.
6. Press `Ctrl+C` in the terminal to stop the server.

## Configure AI Analyst (optional)

1. Copy `.env.example` to a new file named `.env` in the project root.
2. Add your own API key to `AI_API_KEY`.
3. Save the file and restart the app.

Never commit or share `.env`, API keys, database files, or confidential business data. The `.gitignore` excludes `.env`, `.db`, virtual environments, and temporary uploads.

## Data storage

The app creates `dataself.db` in the project root to store local chats, messages, memory, and diagnostic history. Back it up before moving or reinstalling the project if you want to preserve this information.

## Tests

After installing dependencies, run from the project root:

```bash
python -m unittest -v
python -m compileall -q app run.py
```

## Project structure

- `app/main.py` — API and application entry point
- `app/db.py` — SQLite storage and schema migrations
- `app/file_analyzer.py` — CSV/XLSX loading
- `app/data_analyzer.py` — data profiling and checks
- `app/diagnostic_engine.py` — diagnostic findings
- `app/erp_business_rules.py` — invoice business rules
- `app/erp_diagnostics.py` — Oracle error reference
- `app/brain.py` — optional cloud AI integration
- `app/static/` — web interface

For Russian instructions, see [README_RU.md](README_RU.md).
