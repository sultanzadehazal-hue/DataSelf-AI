
import httpx
import json

from .config import (
    AI_BASE_URL,
    AI_API_KEY,
    AI_MODEL,
    cloud_ai_configured
)
from .memory import get_memories
from .offline_assistant import offline_reply


LANGUAGES = {
    "ru": {
        "name": "русском языке",
        "no_cloud": "Облачная модель не настроена.",
        "api_error": "Ошибка API",
        "analyst_error": "Ошибка AI Analyst",
        "error_details": "Подробности",
        "server_busy": "Сервис искусственного интеллекта временно перегружен. Попробуйте позже.",
        "server_error": "Сервис искусственного интеллекта временно недоступен.",
        "connection_error": "Не удалось подключиться к сервису искусственного интеллекта.",
        "unexpected_error": "Произошла непредвиденная ошибка."
    },
    "en": {
        "name": "English",
        "no_cloud": "The cloud AI model is not configured.",
        "api_error": "API error",
        "analyst_error": "AI Analyst error",
        "error_details": "Details",
        "server_busy": "The AI service is temporarily overloaded. Please try again later.",
        "server_error": "The AI service is temporarily unavailable.",
        "connection_error": "Could not connect to the AI service.",
        "unexpected_error": "An unexpected error occurred."
    },
    "az": {
        "name": "Azərbaycan dilində",
        "no_cloud": "Bulud AI modeli konfiqurasiya edilməyib.",
        "api_error": "API xətası",
        "analyst_error": "AI Analyst xətası",
        "error_details": "Ətraflı məlumat",
        "server_busy": "Süni intellekt xidməti hazırda həddindən artıq yüklənib. Bir qədər sonra yenidən cəhd edin.",
        "server_error": "Süni intellekt xidməti müvəqqəti olaraq əlçatan deyil.",
        "connection_error": "Süni intellekt xidmətinə qoşulmaq mümkün olmadı.",
        "unexpected_error": "Gözlənilməz xəta baş verdi."
    }
}


def get_language(language):
    return LANGUAGES.get(language, LANGUAGES["ru"])


SYSTEM_PROMPT = (
    "Ты — DataSelf AI, интеллектуальный ассистент "
    "для анализа корпоративных данных Oracle ERP и SAP. "
    "Будь точным, профессиональным и понятным. "
    "Не утверждай, что выполнил действие, "
    "если оно фактически не выполнялось. "
    "Не выдумывай данные, результаты и факты."
)


def build_language_instruction(language):
    selected = get_language(language)

    return (
        f"\n\nОБЯЗАТЕЛЬНОЕ ПРАВИЛО ЯЗЫКА: "
        f"Отвечай исключительно на {selected['name']}. "
        "Не смешивай языки. "
        "Не используй русский текст, если выбран другой язык. "
        "Технические названия Oracle, SAP, SQL, ERP, "
        "названия таблиц и коды ошибок оставляй без изменений. "
        "Объяснения, заголовки, причины и рекомендации "
        "формулируй на выбранном языке."
    )


async def send_ai_request(payload, language="ru"):
    selected = get_language(language)

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{AI_BASE_URL}/chat/completions",
                json=payload,
                headers={
                    "Authorization": f"Bearer {AI_API_KEY}"
                }
            )

            response.raise_for_status()

            return response.json()["choices"][0]["message"]["content"]

    except httpx.HTTPStatusError as exc:
        status_code = exc.response.status_code

        if status_code == 503 or status_code == 429:
            message = selected["server_busy"]
        else:
            message = selected["server_error"]

        return f"{selected['api_error']}: HTTP {status_code}\n{message}"

    except httpx.RequestError:
        return (
            f"{selected['api_error']}: "
            f"{selected['connection_error']}"
        )

    except Exception:
        return (
            f"{selected['api_error']}: "
            f"{selected['unexpected_error']}"
        )


async def get_reply(history, language="ru", diagnostics=None):

    selected = get_language(language)

    if not cloud_ai_configured():
        return offline_reply(history, language, diagnostics)

    system_message = (
        SYSTEM_PROMPT
        + build_language_instruction(language)
    )

    memories = get_memories()

    memory_context = "\n".join(
        f"- [{item['category']}] {item['content']}"
        for item in memories
    )

    if memory_context:
        system_message += (
            "\n\nСОХРАНЁННАЯ ПАМЯТЬ:\n"
            + memory_context
            + "\nИспользуй эти сведения, когда они относятся к вопросу."
        )

    if diagnostics is not None:
        diagnostics_json = json.dumps(
            diagnostics,
            ensure_ascii=False,
            indent=2
        )

        system_message += (
            "\n\nПОСЛЕДНЯЯ СОХРАНЁННАЯ ДИАГНОСТИКА:\n"
            + diagnostics_json
            + "\n\nВАЖНЫЕ ИНСТРУКЦИИ:"
            "\n1. Используй результаты, когда пользователь "
            "спрашивает о диагностике или загруженном файле."
            "\n2. Объясняй конкретные найденные ошибки."
            "\n3. Указывай возможные финансовые и операционные риски."
            "\n4. Предлагай последовательность проверки и исправления."
            "\n5. Не выдумывай отсутствующие данные."
            "\n6. Не утверждай, что ошибки уже исправлены."
            "\n7. Не говори, что файл не прикреплён, если результаты "
            "диагностики доступны в этом контексте."
        )
    else:
        system_message += (
            "\n\nПоследняя диагностика не сохранена. "
            "Если пользователь спрашивает о результатах файла, "
            "объясни на выбранном языке, что сначала нужно загрузить Excel или CSV."
        )

    payload = {
        "model": AI_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_message
            }
        ] + [
            {
                "role": message["role"],
                "content": message["content"]
            }
            for message in history[-20:]
        ],
        "temperature": 0.3
    }

    cloud_reply = await send_ai_request(payload, language)
    if cloud_reply.startswith(selected["api_error"]):
        return offline_reply(history, language, diagnostics)
    return cloud_reply


async def analyze_diagnostics(diagnostics, language="ru"):

    selected = get_language(language)

    if not cloud_ai_configured():
        return offline_reply([{"role": "user", "content": "diagnostic audit results"}], language, diagnostics)

    diagnostics_json = json.dumps(
        diagnostics,
        ensure_ascii=False,
        indent=2
    )

    system_message = (
        "Ты — AI Analyst системы DataSelf AI. "
        "Анализируй результаты ERP-диагностики. "
        "Объясняй найденные проблемы, возможные причины, "
        "риски для бизнеса и рекомендуемые действия. "
        "Не выдумывай данные и не утверждай, "
        "что исправил ошибки. "
        + build_language_instruction(language)
    )

    payload = {
        "model": AI_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_message
            },
            {
                "role": "user",
                "content": (
                    "Проанализируй результаты диагностики:\n"
                    + diagnostics_json
                )
            }
        ],
        "temperature": 0.2
    }

    try:
        result = await send_ai_request(payload, language)

        if result.startswith(selected["api_error"]):
            return offline_reply([{"role": "user", "content": "diagnostic audit results"}], language, diagnostics)

        return result

    except Exception:
        return offline_reply([{"role": "user", "content": "diagnostic audit results"}], language, diagnostics)
