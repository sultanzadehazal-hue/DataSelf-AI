
from pathlib import Path
from typing import Any
import uuid
import json
from datetime import datetime
from decimal import Decimal, InvalidOperation

from fastapi import (
    FastAPI,
    HTTPException,
    UploadFile,
    File,
    Form
)
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .db import (
    init_db,
    add_message,
    get_messages,
    clear_messages,
    save_latest_diagnostics,
    get_latest_diagnostics,
    save_diagnostic,
    get_diagnostics_history,
    get_diagnostic,
    create_chat,
    get_chats,
    get_chat,
    update_chat_title,
    delete_chat,
    save_financial_audit,
    get_financial_audit_history,
    get_financial_audit
)

from .brain import get_reply, analyze_diagnostics
from .erp_diagnostics import diagnose_oracle_error
from .data_analyzer import analyze_data
from .file_analyzer import analyze_file
from .financial_auditor import audit_financial_data
from .financial_corrections import build_correction_proposals
from .memory_ai import remember_if_important
from .config import cloud_ai_configured

from .memory import (
    get_memories,
    search_memory,
    delete_memory,
    update_memory
)


# Путь к папке app
BASE = Path(__file__).resolve().parent


# Поддерживаемые языки
SUPPORTED_LANGUAGES = {"ru", "en", "az"}

API_MESSAGES = {
    "ru": {
        "unsupported_language": "Неподдерживаемый язык. Используйте ru, en или az.",
        "chat_empty": "Сообщение не может быть пустым",
        "chat_not_found": "Чат не найден",
        "chat_title_empty": "Название чата не может быть пустым",
        "default_chat_delete": "Основной чат нельзя удалить",
        "chat_deleted": "Чат удалён",
        "memory_not_found": "Запись памяти не найдена",
        "diagnostic_not_found": "Диагностика не найдена",
        "file_unsupported": "Поддерживаются только файлы XLSX и CSV",
        "file_empty": "Файл пустой",
        "file_too_large": "Размер файла не должен превышать 20 МБ",
        "audit_error": "Не удалось выполнить финансовый аудит. Проверьте структуру файла и повторите попытку."
    },
    "en": {
        "unsupported_language": "Unsupported language. Use ru, en or az.",
        "chat_empty": "Message cannot be empty",
        "chat_not_found": "Chat not found",
        "chat_title_empty": "Chat title cannot be empty",
        "default_chat_delete": "The default chat cannot be deleted",
        "chat_deleted": "Chat deleted",
        "memory_not_found": "Memory entry not found",
        "diagnostic_not_found": "Diagnostic not found",
        "file_unsupported": "Only XLSX and CSV files are supported",
        "file_empty": "The file is empty",
        "file_too_large": "The file must not exceed 20 MB",
        "audit_error": "The financial audit could not be completed. Check the file structure and try again."
    },
    "az": {
        "unsupported_language": "Dəstəklənməyən dil. ru, en və ya az istifadə edin.",
        "chat_empty": "Mesaj boş ola bilməz",
        "chat_not_found": "Söhbət tapılmadı",
        "chat_title_empty": "Söhbətin adı boş ola bilməz",
        "default_chat_delete": "Əsas söhbəti silmək mümkün deyil",
        "chat_deleted": "Söhbət silindi",
        "memory_not_found": "Yaddaş qeydi tapılmadı",
        "diagnostic_not_found": "Diaqnostika tapılmadı",
        "file_unsupported": "Yalnız XLSX və CSV faylları dəstəklənir",
        "file_empty": "Fayl boşdur",
        "file_too_large": "Faylın ölçüsü 20 MB-dan çox olmamalıdır",
        "audit_error": "Maliyyə auditini tamamlamaq mümkün olmadı. Faylın strukturunu yoxlayın və yenidən cəhd edin."
    }
}


# Создание приложения
app = FastAPI(
    title="DataSelf AI",
    version="1.3.3"
)


# Подключение статических файлов
app.mount(
    "/static",
    StaticFiles(directory=BASE / "static"),
    name="static"
)


# ------------------------------
# МОДЕЛИ ЗАПРОСОВ
# ------------------------------

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    language: str = Field(default="ru", pattern="^(ru|en|az)$")
    chat_id: str = "default"
    diagnostic_id: int | None = None


class ChatCreateRequest(BaseModel):
    title: str = Field(
        default="Новый диалог",
        min_length=1,
        max_length=100
    )


class ChatRenameRequest(BaseModel):
    title: str = Field(min_length=1, max_length=100)


class DataAnalysisRequest(BaseModel):
    rows: list[dict[str, Any]]
    language: str = Field(default="ru", pattern="^(ru|en|az)$")


# ------------------------------
# ПРОВЕРКА ЯЗЫКА
# ------------------------------

def validate_language(language: str) -> str:
    language = language.lower().strip()

    if language not in SUPPORTED_LANGUAGES:
        raise HTTPException(
            status_code=422,
            detail=API_MESSAGES.get(language, API_MESSAGES["en"])["unsupported_language"]
        )

    return language


# ------------------------------
# ИНИЦИАЛИЗАЦИЯ
# ------------------------------

@app.on_event("startup")
def startup():
    init_db()


# ------------------------------
# ГЛАВНАЯ СТРАНИЦА
# ------------------------------

@app.get("/")
def home():
    return FileResponse(BASE / "static" / "index.html")


# ------------------------------
# СТАТУС СИСТЕМЫ
# ------------------------------

@app.get("/api/status")
def status():
    return {
        "version": "1.3.3",
        "cloud_ai_configured": cloud_ai_configured(),
        "memory": "SQLite local"
    }


# ------------------------------
# УПРАВЛЕНИЕ ЧАТАМИ
# ------------------------------

@app.get("/api/chats")
def chats_list():
    return {
        "chats": get_chats()
    }


@app.post("/api/chats")
def chats_create(request: ChatCreateRequest):
    title = request.title.strip()

    if not title:
        raise HTTPException(
            status_code=422,
            detail="Chat title cannot be empty"
        )

    chat_id = create_chat(title)

    return {
        "ok": True,
        "chat_id": chat_id,
        "title": title
    }


@app.get("/api/chats/{chat_id}/messages")
def chat_messages(chat_id: str):
    chat = get_chat(chat_id)

    if chat is None:
        raise HTTPException(
            status_code=404,
            detail=API_MESSAGES["en"]["chat_not_found"]
        )

    return {
        "chat_id": chat_id,
        "messages": get_messages(chat_id=chat_id)
    }


@app.patch("/api/chats/{chat_id}")
def chat_rename(
    chat_id: str,
    request: ChatRenameRequest
):
    chat = get_chat(chat_id)

    if chat is None:
        raise HTTPException(
            status_code=404,
            detail=API_MESSAGES["en"]["chat_not_found"]
        )

    title = request.title.strip()

    if not title:
        raise HTTPException(
            status_code=422,
            detail="Chat title cannot be empty"
        )

    update_chat_title(chat_id, title)

    return {
        "ok": True,
        "chat_id": chat_id,
        "title": title
    }


@app.delete("/api/chats/{chat_id}")
def chat_delete(chat_id: str):
    if chat_id == "default":
        raise HTTPException(
            status_code=400,
            detail="The default chat cannot be deleted"
        )

    chat = get_chat(chat_id)

    if chat is None:
        raise HTTPException(
            status_code=404,
            detail=API_MESSAGES["en"]["chat_not_found"]
        )

    delete_chat(chat_id)

    return {
        "ok": True,
        "message": "Chat deleted"
    }


# ------------------------------
# СТАРАЯ ИСТОРИЯ ЧАТА
# ------------------------------

@app.get("/api/history")
def history():
    return {
        "messages": get_messages()
    }


@app.delete("/api/history")
def delete_history():
    clear_messages()

    return {
        "ok": True
    }


# ------------------------------
# ПАМЯТЬ AI
# ------------------------------

@app.get("/api/memories")
def memories():
    return {
        "memories": get_memories()
    }


@app.get("/api/memories/search")
def memories_search(keyword: str):
    return {
        "memories": search_memory(keyword)
    }


@app.put("/api/memories/{memory_id}")
def edit_memory(
    memory_id: int,
    content: str
):
    existing = [
        memory for memory in get_memories()
        if memory["id"] == memory_id
    ]

    if not existing:
        raise HTTPException(
            status_code=404,
            detail="Memory not found"
        )

    update_memory(memory_id, content)

    return {
        "ok": True,
        "message": "Memory updated"
    }


@app.delete("/api/memories/{memory_id}")
def remove_memory(memory_id: int):
    existing = [
        memory for memory in get_memories()
        if memory["id"] == memory_id
    ]

    if not existing:
        raise HTTPException(
            status_code=404,
            detail="Memory not found"
        )

    delete_memory(memory_id)

    return {
        "ok": True,
        "message": "Memory deleted"
    }


# ------------------------------

# ------------------------------
# ДИАГНОСТИКА ORACLE
# ------------------------------

@app.get("/api/diagnostics/oracle/{error_code}")
def oracle_diagnostic(error_code: str, language: str = "ru"):
    language = validate_language(language)

    return diagnose_oracle_error(
        error_code,
        language=language
    )



# ------------------------------
# ИСТОРИЯ ДИАГНОСТИК
# ------------------------------

@app.get("/api/diagnostics/history")
def diagnostics_history():
    return {
        "diagnostics": get_diagnostics_history()
    }


@app.get("/api/diagnostics/history/{diagnostic_id}")
async def diagnostic_detail(diagnostic_id: int, language: str = "ru"):
    language = validate_language(language)
    diagnostic = get_diagnostic(diagnostic_id)

    if diagnostic is None:
        raise HTTPException(
            status_code=404,
            detail=API_MESSAGES[language]["diagnostic_not_found"]
        )

    # Historical diagnostic records keep their original structured findings.
    # Rebuild the AI explanation for the currently selected language instead
    # of returning a report that may have been generated in another language.
    findings = diagnostic.get("data") or []
    diagnostic["ai_analysis"] = await analyze_diagnostics(
        findings,
        language=language
    )
    diagnostic["language"] = language
    return diagnostic


# ------------------------------
# АНАЛИЗ EXCEL И CSV
# ------------------------------

@app.post("/api/diagnostics/file")
async def analyze_uploaded_file(
    file: UploadFile = File(...),
    language: str = Form("ru")
):
    # Проверяем выбранный язык
    language = validate_language(language)

    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if extension not in [".xlsx", ".csv"]:
        raise HTTPException(
            status_code=400,
            detail=API_MESSAGES[language]["file_unsupported"]
        )

    max_file_size = 20 * 1024 * 1024
    content = await file.read(max_file_size + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail=API_MESSAGES[language]["file_empty"]
        )

    if len(content) > max_file_size:
        raise HTTPException(
            status_code=413,
            detail=API_MESSAGES[language]["file_too_large"]
        )

    upload_dir = BASE / "uploads"
    upload_dir.mkdir(exist_ok=True)

    file_path = upload_dir / f"{uuid.uuid4().hex}{extension}"

    try:
        file_path.write_bytes(content)

        # Анализ файла на выбранном языке
        result = analyze_file(
            str(file_path),
            language=language
        )

        if result.get("status") == "success":
            # Use the original uploaded filename in the UI and history.
            result["file_name"] = filename
            diagnostics = result.get("diagnostics", [])

            # AI-анализ на выбранном языке
            ai_analysis = await analyze_diagnostics(
                diagnostics,
                language=language
            )

            result["ai_analysis"] = ai_analysis

        
       
            diagnostic_id = save_diagnostic(
                filename,
                diagnostics,
                ai_analysis,
                analysis=result.get("analysis")
            )

            result["diagnostic_id"] = diagnostic_id

        return result

    finally:
        file_path.unlink(missing_ok=True)
        await file.close()


# ------------------------------
# AI FINANCIAL AUDITOR
# ------------------------------

class FinancialCorrectionApproval(BaseModel):
    audit_id: int = Field(gt=0)
    proposal_ids: list[str] = Field(min_length=1)


@app.post("/api/financial-audit/file")
async def financial_audit_file(file: UploadFile = File(...), language: str = Form("ru")):
    language = validate_language(language)
    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()
    if extension not in {".csv", ".xlsx"}:
        raise HTTPException(status_code=400, detail=API_MESSAGES[language]["file_unsupported"])
    max_file_size = 20 * 1024 * 1024
    content = await file.read(max_file_size + 1)
    if not content:
        raise HTTPException(status_code=400, detail=API_MESSAGES[language]["file_empty"])
    if len(content) > max_file_size:
        raise HTTPException(status_code=413, detail=API_MESSAGES[language]["file_too_large"])
    upload_dir = BASE / "uploads"
    upload_dir.mkdir(exist_ok=True)
    file_path = upload_dir / f"audit_{uuid.uuid4().hex}{extension}"
    try:
        file_path.write_bytes(content)
        from .file_analyzer import _read_csv
        import pandas as pd
        df = pd.read_excel(file_path, engine="openpyxl") if extension == ".xlsx" else _read_csv(file_path)
        if df.empty or len(df.columns) == 0:
            return {"status":"error", "message":API_MESSAGES[language]["file_empty"]}
        df.columns = [str(c).strip() for c in df.columns]
        df = df.astype(object).where(pd.notna(df), None)
        rows = json.loads(df.to_json(orient="records", date_format="iso", date_unit="s"))
        result = audit_financial_data(rows, language=language)
        result["file_name"] = filename
        if result.get("status") == "success":
            # Preserve the source snapshot; corrections are exported to a new file only.
            result["source_rows"] = rows
            result["correction_proposals"] = build_correction_proposals(rows, language)
            # The deterministic rules establish evidence; the LLM only explains it.
            if result.get("findings"):
                result["ai_explanation"] = await analyze_diagnostics(
                    result["findings"], language=language
                )
            else:
                result["ai_explanation"] = result.get("message")
            result["audit_id"] = save_financial_audit(filename, result)
        return result
    except Exception as exc:
        raise HTTPException(status_code=400, detail=API_MESSAGES[language]["audit_error"])
    finally:
        file_path.unlink(missing_ok=True)
        await file.close()


@app.get("/api/financial-audit/history")
def financial_audit_history():
    return {"history": get_financial_audit_history()}


@app.post("/api/financial-audit/approve-corrections")
def approve_financial_corrections(request: FinancialCorrectionApproval):
    audit = get_financial_audit(request.audit_id)
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    result = audit["result"]
    rows = result.get("source_rows")
    proposals = result.get("correction_proposals", [])
    if not isinstance(rows, list):
        raise HTTPException(status_code=409, detail="Original audit snapshot is unavailable")
    requested = set(request.proposal_ids)
    selected = {item["id"]: item for item in proposals if item.get("id") in requested}
    if len(selected) != len(requested):
        raise HTTPException(status_code=400, detail="Invalid correction proposal")
    corrected = [dict(row) for row in rows]
    for item in selected.values():
        index = int(item["row"]) - 1
        column = item["column"]
        if index < 0 or index >= len(corrected) or column not in corrected[index]:
            raise HTTPException(status_code=409, detail="Correction target is invalid")
        if str(corrected[index][column]) != str(item["old_value"]):
            raise HTTPException(status_code=409, detail="Source value mismatch; correction cancelled")
        corrected[index][column] = item["new_value"]
    # Export an XLSX workbook so Excel opens the corrected data in separate
    # columns regardless of the user's regional CSV delimiter settings.
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment

    upload_dir = BASE / "uploads"
    upload_dir.mkdir(exist_ok=True)
    output_name = f"DataSelf_AI_corrected_audit_{request.audit_id}_{uuid.uuid4().hex[:8]}.xlsx"
    output_path = upload_dir / output_name
    fieldnames = list(dict.fromkeys(key for row in corrected for key in row.keys()))

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Corrected_Data"
    sheet.append(fieldnames)
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="23395B")
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for row in corrected:
        values = []
        for column in fieldnames:
            value = row.get(column)
            # Audit snapshots serialize Excel dates as ISO strings. Restore
            # date-typed cells for columns that are clearly date fields.
            if isinstance(value, str) and ("date" in column.lower() or "дата" in column.lower()):
                try:
                    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
                    value = parsed.replace(tzinfo=None) if parsed.tzinfo else parsed
                except ValueError:
                    pass
            elif isinstance(value, str) and column.strip().lower() in {
                "amount", "invoice_amount", "payment_amount", "total", "value",
                "сумма", "сумма платежа", "сумма счета"
            }:
                # A successfully normalized amount should be a numeric Excel
                # cell, not text. Invalid or ambiguous values remain untouched.
                try:
                    value = Decimal(value.strip())
                except (InvalidOperation, ValueError):
                    pass
            values.append(value)
        sheet.append(values)

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for column_cells in sheet.columns:
        column_letter = column_cells[0].column_letter
        max_length = max(len(str(cell.value)) if cell.value is not None else 0 for cell in column_cells)
        sheet.column_dimensions[column_letter].width = min(max(max_length + 2, 12), 42)
    workbook.save(output_path)

    return FileResponse(
        output_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=output_name,
        headers={"X-Approved-Corrections": str(len(selected))}
    )


# ------------------------------
# ЧАТ С DATASELF AI
# ------------------------------

@app.post("/api/chat")
async def chat(request: ChatRequest):
    text = request.message.strip()

    language = validate_language(request.language)
    if not text:
        raise HTTPException(
            status_code=422,
            detail=API_MESSAGES[language]["chat_empty"]
        )

    # Проверяем существование чата
    selected_chat = get_chat(request.chat_id)

    if selected_chat is None:
        raise HTTPException(
            status_code=404,
            detail=API_MESSAGES["en"]["chat_not_found"]
        )

    # Проверяем выбранную диагностику
    selected_diagnostics = None

    if request.diagnostic_id is not None:
        diagnostic = get_diagnostic(request.diagnostic_id)

        # The browser may retain an old diagnostic ID after its database
        # record has been cleared or the user has moved to another project.
        # A stale optional context must never block an ordinary chat message.
        if diagnostic is not None:
            selected_diagnostics = diagnostic.get("data")
        elif request.chat_id == "default":
            selected_diagnostics = get_latest_diagnostics()

    elif request.chat_id == "default":
        selected_diagnostics = get_latest_diagnostics()

    # Сохраняем сообщение пользователя
    add_message(
        "user",
        text,
        chat_id=request.chat_id
    )

    # Запоминаем важную информацию
    remember_if_important(text)

    # Получаем историю выбранного чата
    messages = get_messages(
        chat_id=request.chat_id
    )

    # Отправляем запрос AI
    reply = await get_reply(
        messages,
        language=language,
        diagnostics=selected_diagnostics
    )

    # Сохраняем ответ AI
    add_message(
        "assistant",
        reply,
        chat_id=request.chat_id
    )

    # Автоматически называем новый чат
    if (
        request.chat_id != "default"
        and selected_chat.get("title") == "Новый диалог"
    ):
        title = text[:40]

        update_chat_title(
            request.chat_id,
            title
        )

    return {
        "reply": reply,
        "chat_id": request.chat_id
    }
