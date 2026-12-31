"""Rule-based financial audit checks for exported ERP transactions.

This module flags records for human review; it never changes source data or
executes payments/journals. It is deliberately deterministic and explainable.
"""
from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

ALIASES = {
    "invoice": ["invoice_number", "invoice_no", "invoice", "document_number", "doc_number", "номер_счета", "номер счета", "счет", "счёт"],
    "transaction": ["transaction_id", "transaction_number", "payment_id", "reference", "reference_number", "id_операции", "номер_операции"],
    "vendor": ["vendor", "supplier", "supplier_name", "vendor_name", "поставщик"],
    "customer": ["customer", "customer_name", "client", "клиент", "покупатель"],
    "amount": ["amount", "invoice_amount", "payment_amount", "total", "value", "сумма", "сумма платежа", "сумма счета"],
    "due_date": ["due_date", "payment_due_date", "дата_оплаты", "срок оплаты"],
    "status": ["status", "payment_status", "invoice_status", "статус", "статус оплаты"],
    "currency": ["currency", "валюта"],
}

MESSAGES = {
 "ru": {"empty":"Файл не содержит финансовых записей.","title":"Финансовый аудит завершён","none":"Проверки не выявили проблем по поддерживаемым правилам.","duplicate_invoice":"Повторяющийся номер счёта","duplicate_tx":"Повторяющийся идентификатор операции","zero":"Нулевая сумма операции","negative":"Отрицательная сумма операции","overdue":"Возможная просроченная задолженность","bad_amount":"Некорректный формат суммы","missing":"Не найдена колонка суммы; часть проверок пропущена.","evidence":"Строки","recommend":"Сверить исходные документы и историю операций перед исправлением.","critical":"Критично","warning":"Предупреждение","info":"Информация","summary":"Проверено записей"},
 "en": {"empty":"The file contains no financial records.","title":"Financial audit completed","none":"No issues were found by the supported rules.","duplicate_invoice":"Duplicate invoice number","duplicate_tx":"Duplicate transaction identifier","zero":"Zero-value transaction","negative":"Negative transaction amount","overdue":"Potential overdue receivable/payable","bad_amount":"Invalid amount format","missing":"Amount column not found; some checks were skipped.","evidence":"Rows","recommend":"Verify source documents and transaction history before making corrections.","critical":"Critical","warning":"Warning","info":"Information","summary":"Records checked"},
 "az": {"empty":"Faylda maliyyə qeydləri yoxdur.","title":"Maliyyə auditi tamamlandı","none":"Dəstəklənən qaydalar üzrə problem aşkarlanmadı.","duplicate_invoice":"Təkrarlanan hesab-faktura nömrəsi","duplicate_tx":"Təkrarlanan əməliyyat identifikatoru","zero":"Sıfır məbləğli əməliyyat","negative":"Mənfi əməliyyat məbləği","overdue":"Mümkün gecikmiş debitor/kreditor borcu","bad_amount":"Məbləğin formatı yanlışdır","missing":"Məbləğ sütunu tapılmadı; bəzi yoxlamalar ötürüldü.","evidence":"Sətirlər","recommend":"Düzəliş etməzdən əvvəl ilkin sənədləri və əməliyyat tarixçəsini yoxlayın.","critical":"Kritik","warning":"Xəbərdarlıq","info":"Məlumat","summary":"Yoxlanılmış qeydlər"}
}

def _column(columns, key):
    normalized = {str(c).strip().lower(): c for c in columns}
    for alias in ALIASES[key]:
        if alias in normalized:
            return normalized[alias]
    return None

def _amount(value):
    if value is None or str(value).strip() == "":
        raise InvalidOperation
    cleaned = str(value).strip().replace(" ", "").replace(",", ".")
    return Decimal(cleaned)

def _date(value):
    if value is None or str(value).strip() == "": return None
    raw = str(value).strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%m/%d/%Y", "%Y-%m-%d %H:%M:%S"):
        try: return datetime.strptime(raw[:19], fmt).date()
        except ValueError: pass
    try: return datetime.fromisoformat(raw.replace("Z", "+00:00")).date()
    except ValueError: return None

def audit_financial_data(rows, language="ru", today=None):
    lang = language if language in MESSAGES else "ru"
    m = MESSAGES[lang]
    if not rows:
        return {"status":"error", "message":m["empty"]}
    columns = list(dict.fromkeys(k for row in rows for k in row.keys()))
    invoice_col = _column(columns, "invoice")
    tx_col = _column(columns, "transaction")
    amount_col = _column(columns, "amount")
    due_col = _column(columns, "due_date")
    status_col = _column(columns, "status")
    findings = []

    def add(rule, severity, indexes, details=None):
        findings.append({"rule":rule, "title":m[rule], "severity":severity,
                         "rows":indexes, "row_count":len(indexes),
                         "details":details or m["recommend"]})

    for col, rule in ((invoice_col,"duplicate_invoice"),(tx_col,"duplicate_tx")):
        if col:
            seen = defaultdict(list)
            for i, row in enumerate(rows, 1):
                value = row.get(col)
                if value is not None and str(value).strip(): seen[str(value).strip().casefold()].append(i)
            dupes = sorted(i for group in seen.values() if len(group)>1 for i in group)
            if dupes: add(rule,"critical",dupes)

    if amount_col:
        zeros, negatives, invalid = [], [], []
        for i, row in enumerate(rows, 1):
            value = row.get(amount_col)
            if value is None or str(value).strip()=="": continue
            try:
                number = _amount(value)
                if number == 0: zeros.append(i)
                elif number < 0: negatives.append(i)
            except (InvalidOperation, ValueError): invalid.append(i)
        if zeros: add("zero","warning",zeros)
        if negatives: add("negative","critical",negatives)
        if invalid: add("bad_amount","warning",invalid)
    else:
        findings.append({"rule":"missing_amount","title":m["missing"],"severity":"info","rows":[],"row_count":0,"details":m["recommend"]})

    if due_col:
        today = today or date.today()
        overdue=[]
        for i,row in enumerate(rows,1):
            due=_date(row.get(due_col))
            status=str(row.get(status_col,"" )).strip().lower() if status_col else ""
            if due and due < today and status not in {"paid","closed","settled","оплачено","закрыт","ödənilib","bagli","bağlı"}:
                overdue.append(i)
        if overdue: add("overdue","warning",overdue)

    severity_order={"critical":0,"warning":1,"info":2}
    findings.sort(key=lambda x:(severity_order.get(x["severity"],3), x["title"]))
    counts={"critical":sum(x["severity"]=="critical" for x in findings),"warning":sum(x["severity"]=="warning" for x in findings),"info":sum(x["severity"]=="info" for x in findings)}
    return {"status":"success","title":m["title"],"total_rows":len(rows),"findings_count":len(findings),"severity_counts":counts,"findings":findings,"message":m["none"] if not findings else None,"disclaimer":m["recommend"],"columns_used":{"invoice":invoice_col,"transaction":tx_col,"amount":amount_col,"due_date":due_col,"status":status_col}}
