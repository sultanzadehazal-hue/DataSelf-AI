"""Deterministic, no-key assistant fallback for DataSelf AI.

This is a local rule/knowledge assistant, not a local generative LLM.
It explains supported ERP concepts and supplied diagnostic findings without
calling external services or modifying business data.
"""
import json
import re

TEXT = {
    "ru": {
        "mode": "Локальный режим DataSelf AI (без API-ключа)",
        "greeting": "Здравствуйте! Я могу объяснять работу DataSelf AI, ERP/Oracle/SAP, SQL и результаты диагностики.",
        "help": "В локальном режиме доступны объяснения ERP/P2P, AP, AR, GL, финансовых проверок, дубликатов, сумм, просрочки и результатов загруженной диагностики. Для свободного диалога и сложных вопросов требуется подключённая языковая модель.",
        "no_diag": "Сохранённых результатов диагностики для этого чата нет. Загрузите CSV или Excel и запустите диагностику — тогда я смогу объяснить найденные замечания.",
        "diag_title": "Сводка последней диагностики",
        "total": "Проверено записей",
        "issues": "Найдено замечаний",
        "none": "По переданным результатам замечаний нет.",
        "next": "Рекомендую проверить исходные документы и историю операций. Не меняйте суммы, статусы или проводки без подтверждающих документов.",
        "unknown": "Я работаю без облачной нейросети, поэтому мой локальный режим ограничен встроенными правилами. Могу помочь с ERP/P2P, AP, AR, GL, финансовым аудитом, дубликатами, некорректными суммами и объяснением результатов диагностики. Сформулируйте вопрос в одной из этих областей или подключите API-модель для свободных ответов.",
        "p2p": "P2P (Procure-to-Pay) — процесс закупки и оплаты поставщику: заявка → согласование → выбор поставщика/котировка → Purchase Order → приёмка → счёт поставщика (AP Invoice) → проверка и учёт → платёж. Контрольные точки: полномочия согласования, соответствие PO/приёмки/счёта, дубликаты счетов, корректный период и статус оплаты.",
        "ap": "AP (Accounts Payable) — кредиторская задолженность: счета поставщиков, проверка счетов, учёт обязательств и платежи. Типовые проверки: дубликаты invoice, соответствие заказу и приёмке, срок оплаты, статус и корректность суммы.",
        "ar": "AR (Accounts Receivable) — дебиторская задолженность: выставление счетов клиентам, поступления, распределение платежей и контроль просрочки. Проверяйте клиента, номер и дату счёта, сумму, срок оплаты и статус закрытия.",
        "gl": "GL (General Ledger) — главная книга, где отражаются бухгалтерские проводки и формируются финансовые остатки. Перед закрытием периода сверяют субкниги AP/AR/FA/CM с GL, проверяют незавершённые учётные операции и корректность периода.",
        "duplicates": "Дубликат счёта или операции — повторяющийся идентификатор, который может привести к двойному учёту или оплате. Сначала сравните поставщика/клиента, номер, дату, сумму, валюту и статус. Совпадение номера само по себе ещё не доказывает ошибку; решение принимает ответственный сотрудник по первичным документам.",
        "amount": "Нулевая, отрицательная или некорректно записанная сумма требует проверки первичного документа, валюты, знака операции и формата числа. DataSelf AI не должен угадывать правильную сумму и не меняет финансовые значения автоматически.",
        "overdue": "Возможная просрочка определяется по сроку оплаты и статусу. Проверьте дату due date, фактический статус оплаты, дату платежа и условия договора. Закрытые/оплаченные документы не следует считать просроченными.",
        "sql": "SQL — язык запросов к реляционным базам данных. SELECT выбирает данные, FROM задаёт таблицу, WHERE фильтрует строки, GROUP BY группирует, HAVING фильтрует группы, ORDER BY сортирует. Для Oracle также важны NVL/COALESCE, JOIN и оконные функции.",
    },
    "en": {
        "mode": "DataSelf AI local mode (no API key)",
        "greeting": "Hello! I can explain DataSelf AI, ERP/Oracle/SAP, SQL, and diagnostic findings.",
        "help": "The local mode supports explanations of ERP/P2P, AP, AR, GL, financial checks, duplicates, amounts, overdue items, and uploaded diagnostic results. A connected language model is needed for unrestricted conversation and complex open-ended questions.",
        "no_diag": "There are no saved diagnostic results for this chat. Upload a CSV or Excel file and run diagnostics so I can explain the findings.",
        "diag_title": "Latest diagnostic summary",
        "total": "Records checked",
        "issues": "Findings",
        "none": "No findings were present in the supplied diagnostic results.",
        "next": "Verify source documents and transaction history. Do not change amounts, statuses, or journal entries without supporting evidence.",
        "unknown": "I am running without a cloud language model, so this local mode is limited to built-in rules. I can help with ERP/P2P, AP, AR, GL, financial audits, duplicates, invalid amounts, and diagnostic explanations. Ask within these areas or connect an API model for open-ended answers.",
        "p2p": "P2P (Procure-to-Pay) is the purchasing and supplier-payment process: requisition → approval → supplier selection/quotation → Purchase Order → receipt → AP invoice → validation and accounting → payment. Key controls include approval authority, PO/receipt/invoice matching, duplicate invoices, open periods, and payment status.",
        "ap": "AP (Accounts Payable) covers supplier invoices, validation, liability accounting, and payments. Common checks include duplicate invoices, PO/receipt matching, due dates, status, and amount validity.",
        "ar": "AR (Accounts Receivable) covers customer billing, incoming receipts, payment application, and overdue monitoring. Check the customer, invoice number/date, amount, due date, and settlement status.",
        "gl": "GL (General Ledger) is the main accounting ledger containing journal entries and financial balances. Before period close, reconcile AP/AR/FA/CM subledgers to GL and review pending accounting and period status.",
        "duplicates": "A duplicate invoice or transaction identifier may cause duplicate accounting or payment. Compare supplier/customer, number, date, amount, currency, and status. A repeated number alone does not prove an error; a responsible reviewer must verify source documents.",
        "amount": "A zero, negative, or invalidly formatted amount requires checking the source document, currency, transaction sign, and numeric format. DataSelf AI must not guess the correct amount or automatically change financial values.",
        "overdue": "Potential overdue items are identified using due date and status. Verify the due date, actual payment status, payment date, and contract terms. Paid or closed documents should not be treated as overdue.",
        "sql": "SQL is the language used to query relational databases. SELECT chooses data, FROM identifies the table, WHERE filters rows, GROUP BY groups rows, HAVING filters groups, and ORDER BY sorts results. Oracle users should also know NVL/COALESCE, JOINs, and analytic functions.",
    },
    "az": {
        "mode": "DataSelf AI lokal rejimi (API açarı olmadan)",
        "greeting": "Salam! DataSelf AI, ERP/Oracle/SAP, SQL və diaqnostika nəticələrini izah edə bilərəm.",
        "help": "Lokal rejim ERP/P2P, AP, AR, GL, maliyyə yoxlamaları, dublikatlar, məbləğlər, gecikmələr və yüklənmiş diaqnostika nəticələrinin izahını dəstəkləyir. Sərbəst və mürəkkəb suallar üçün qoşulmuş dil modeli lazımdır.",
        "no_diag": "Bu söhbət üçün saxlanılmış diaqnostika nəticəsi yoxdur. CSV və ya Excel faylını yükləyin və diaqnostikanı başladın.",
        "diag_title": "Son diaqnostikanın xülasəsi",
        "total": "Yoxlanılmış qeydlər",
        "issues": "Aşkarlanmış qeydlər",
        "none": "Təqdim edilmiş diaqnostika nəticələrində problem yoxdur.",
        "next": "İlkin sənədləri və əməliyyat tarixçəsini yoxlayın. Təsdiqedici sənəd olmadan məbləğləri, statusları və mühasibat yazılışlarını dəyişməyin.",
        "unknown": "Bulud dil modeli olmadan işləyirəm, buna görə lokal rejim daxili qaydalarla məhdudlaşır. ERP/P2P, AP, AR, GL, maliyyə auditi, dublikatlar, yanlış məbləğlər və diaqnostika nəticələri barədə kömək edə bilərəm. Sərbəst cavablar üçün API modeli qoşun.",
        "p2p": "P2P (Procure-to-Pay) satınalma və təchizatçıya ödəniş prosesidir: sorğu → təsdiq → təchizatçı seçimi/təklif → Purchase Order → qəbul → AP Invoice → yoxlama və uçot → ödəniş. Əsas nəzarətlər: təsdiq səlahiyyəti, PO/qəbul/faktura uyğunluğu və dublikat fakturalar.",
        "ap": "AP (Accounts Payable) təchizatçı fakturalarını, öhdəliklərin uçotunu və ödənişləri əhatə edir. Dublikat fakturaları, PO və qəbul uyğunluğunu, son ödəniş tarixini, statusu və məbləği yoxlayın.",
        "ar": "AR (Accounts Receivable) müştəri fakturalarını, daxilolmaları, ödənişlərin bölüşdürülməsini və gecikmiş borcların izlənməsini əhatə edir. Müştərini, faktura nömrəsini/tarixini, məbləği, son tarixi və statusu yoxlayın.",
        "gl": "GL (General Ledger) mühasibat yazılışlarının və maliyyə qalıqlarının əks olunduğu baş kitabdır. Dövr bağlanmazdan əvvəl AP/AR/FA/CM alt kitablarını GL ilə tutuşdurun və açıq uçot əməliyyatlarını yoxlayın.",
        "duplicates": "Dublikat faktura və ya əməliyyat identifikatoru ikiqat uçot və ya ödəniş riski yarada bilər. Təchizatçını/müştərini, nömrəni, tarixi, məbləği, valyutanı və statusu müqayisə edin. Yekun qərar ilkin sənədlər əsasında verilməlidir.",
        "amount": "Sıfır, mənfi və ya yanlış formatlı məbləğ ilkin sənəd, valyuta, əməliyyat işarəsi və rəqəm formatı ilə yoxlanmalıdır. DataSelf AI düzgün məbləği təxmin etməməli və maliyyə dəyərlərini avtomatik dəyişməməlidir.",
        "overdue": "Mümkün gecikmə son ödəniş tarixi və status əsasında müəyyən edilir. Son tarixi, faktiki ödəniş statusunu, ödəniş tarixini və müqavilə şərtlərini yoxlayın.",
        "sql": "SQL əlaqəli verilənlər bazalarına sorğu dilidir. SELECT məlumatı seçir, FROM cədvəli göstərir, WHERE sətirləri süzür, GROUP BY qruplaşdırır, HAVING qrupları süzür, ORDER BY sıralayır. Oracle üçün NVL/COALESCE, JOIN və analitik funksiyalar da vacibdir.",
    },
}


def _contains_any(text, terms):
    return any(term in text for term in terms)


def _has_token(text, token):
    return re.search(r"(?<![a-z0-9_])" + re.escape(token) + r"(?![a-z0-9_])", text) is not None


def _diagnostic_summary(diagnostics, language):
    t = TEXT[language]
    if not diagnostics:
        return t["no_diag"]
    if isinstance(diagnostics, str):
        try:
            diagnostics = json.loads(diagnostics)
        except (TypeError, ValueError):
            return t["no_diag"]
    if isinstance(diagnostics, list):
        findings = diagnostics
        total = "—"
    elif isinstance(diagnostics, dict):
        findings = diagnostics.get("findings") or diagnostics.get("issues") or diagnostics.get("diagnostics") or []
        total = diagnostics.get("total_rows", diagnostics.get("rows_checked", "—"))
    else:
        return t["no_diag"]
    lines = [t["diag_title"], f"{t['total']}: {total}", f"{t['issues']}: {len(findings)}"]
    if not findings:
        lines.append(t["none"])
    else:
        for item in findings[:12]:
            if not isinstance(item, dict):
                continue
            title = item.get("title") or item.get("message") or item.get("rule") or "Finding"
            count = item.get("row_count", item.get("count"))
            rows = item.get("rows") or ([item.get("row")] if item.get("row") else [])
            suffix = f" — {count}" if count is not None else (f" — строки {', '.join(map(str, rows[:15]))}" if rows else "")
            lines.append(f"• {title}{suffix}")
    lines.append(t["next"])
    return "\n".join(lines)


def offline_reply(history, language="ru", diagnostics=None):
    language = language if language in TEXT else "ru"
    t = TEXT[language]
    message = ""
    for item in reversed(history or []):
        if item.get("role") == "user":
            message = str(item.get("content", "")).strip().lower()
            break
    if not message:
        answer = t["greeting"]
    elif _contains_any(message, ["привет", "здравств", "добрый", "hello", "hi", "salam", "salamlar"]):
        answer = t["greeting"]
    elif _contains_any(message, ["помощ", "что ты умеешь", "help", "what can you do", "kömək", "nə edə bilərsən"]):
        answer = t["help"]
    elif _contains_any(message, ["диагност", "аудит", "результат", "ошибк", "findings", "audit", "diagnostic", "nəticə", "xəta"]):
        answer = _diagnostic_summary(diagnostics, language)
    elif _contains_any(message, ["p2p", "procure", "закуп", "закупк", "satınalma"]):
        answer = t["p2p"]
    elif _contains_any(message, ["accounts payable", "кредитор", "поставщик", "оплате поставщ"]) or _has_token(message, "ap"):
        answer = t["ap"]
    elif _contains_any(message, ["accounts receivable", "дебитор", "клиентск"]) or _has_token(message, "ar"):
        answer = t["ar"]
    elif _contains_any(message, ["general ledger", "главная книга", "главную книгу"]) or _has_token(message, "gl"):
        answer = t["gl"]
    elif _contains_any(message, ["дублик", "duplicate", "təkrar"]):
        answer = t["duplicates"]
    elif _contains_any(message, ["сумм", "amount", "negative", "нулев", "отрицатель", "məbləğ"]):
        answer = t["amount"]
    elif _contains_any(message, ["просроч", "overdue", "gecik"]):
        answer = t["overdue"]
    elif _contains_any(message, ["sql", "select", "join", "oracle sql"]):
        answer = t["sql"]
    else:
        answer = t["unknown"]
    return f"[{t['mode']}]\n\n{answer}"
