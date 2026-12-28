from pathlib import Path
from typing import Any
import uuid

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
    delete_chat
)

from .brain import get_reply, analyze_diagnostics
from .erp_diagnostics import diagnose_oracle_error
from .data_analyzer import analyze_data
from .file_analyzer import analyze_file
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
        "file_too_large": "Размер файла не должен превышать 20 МБ"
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
        "file_too_large": "The file must not exceed 20 MB"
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
        "file_too_large": "Faylın ölçüsü 20 MB-dan çox olmamalıdır"
    }
}


# Создание приложения
app = FastAPI(
    title="DataSelf AI",
    version="1.0.0"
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
        "version": "1.0.0",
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

        if diagnostic is None:
            raise HTTPException(
                status_code=404,
                detail="Diagnostic not found"
            )

        selected_diagnostics = diagnostic.get("data")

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
