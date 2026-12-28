from pathlib import Path

import pandas as pd

from .data_analyzer import analyze_data
from .diagnostic_engine import generate_diagnostics


ERROR_MESSAGES = {
    "ru": {
        "not_found": "Файл не найден",
        "unsupported": "Поддерживаются только XLSX и CSV",
        "empty": "Файл пустой",
        "read_error": "Не удалось прочитать файл. Проверь формат и содержимое.",
    },
    "en": {
        "not_found": "File not found",
        "unsupported": "Only XLSX and CSV files are supported",
        "empty": "The file is empty",
        "read_error": "Unable to read the file. Check its format and contents.",
    },
    "az": {
        "not_found": "Fayl tapılmadı",
        "unsupported": "Yalnız XLSX və CSV faylları dəstəklənir",
        "empty": "Fayl boşdur",
        "read_error": "Faylı oxumaq mümkün olmadı. Formatı və məzmunu yoxlayın.",
    },
}


def _read_csv(path: Path) -> pd.DataFrame:
    """Read common CSV encodings and let pandas detect comma/semicolon tabs."""
    last_error = None
    for encoding in ("utf-8-sig", "cp1251", "latin-1"):
        try:
            return pd.read_csv(path, sep=None, engine="python", encoding=encoding)
        except UnicodeDecodeError as exc:
            last_error = exc
    if last_error:
        raise last_error
    raise ValueError("CSV could not be decoded")


def analyze_file(file_path, language="ru"):
    language = language if language in ERROR_MESSAGES else "ru"
    messages = ERROR_MESSAGES[language]
    path = Path(file_path)

    if not path.is_file():
        return {"status": "error", "message": messages["not_found"]}

    extension = path.suffix.lower()
    if extension not in {".xlsx", ".csv"}:
        return {"status": "error", "message": messages["unsupported"]}

    try:
        df = pd.read_excel(path, engine="openpyxl") if extension == ".xlsx" else _read_csv(path)
        if df.empty or len(df.columns) == 0:
            return {"status": "error", "message": messages["empty"]}

        # Normalize column labels so diagnostics can safely process them.
        df.columns = [str(column).strip() for column in df.columns]

        # Convert pandas NaN/NaT values to JSON-safe None values.
        df = df.astype(object).where(pd.notna(df), None)
        rows = df.to_dict(orient="records")
        if not rows:
            return {"status": "error", "message": messages["empty"]}

        analysis = analyze_data(rows, language=language)
        if analysis.get("status") != "success":
            return {"status": "error", "message": analysis.get("message", messages["read_error"])}

        diagnostics = generate_diagnostics(analysis, rows, language=language)
        return {
            "status": "success",
            "file_name": path.name,
            "analysis": analysis,
            "diagnostics": diagnostics,
        }
    except Exception:
        return {"status": "error", "message": messages["read_error"]}
