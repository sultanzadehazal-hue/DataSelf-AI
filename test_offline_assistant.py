from app.offline_assistant import offline_reply


def test_offline_assistant_answers_without_api_key_in_russian():
    answer = offline_reply([{"role": "user", "content": "Объясни процесс P2P"}], "ru")
    assert "без API-ключа" in answer
    assert "Procure-to-Pay" in answer


def test_offline_assistant_answers_in_english():
    answer = offline_reply([{"role": "user", "content": "Explain accounts payable"}], "en")
    assert "no API key" in answer
    assert "Accounts Payable" in answer


def test_offline_assistant_summarizes_diagnostics():
    diagnostics = {
        "total_rows": 10,
        "findings": [
            {"title": "Duplicate invoice", "row_count": 2, "rows": [1, 4]}
        ],
    }
    answer = offline_reply(
        [{"role": "user", "content": "Покажи результаты диагностики"}],
        "ru",
        diagnostics,
    )
    assert "Проверено записей: 10" in answer
    assert "Duplicate invoice" in answer


def test_offline_assistant_does_not_claim_to_fix_financial_data():
    answer = offline_reply([{"role": "user", "content": "Что делать с отрицательной суммой?"}], "ru")
    assert "не должен угадывать" in answer


def test_offline_assistant_understands_short_erp_module_question():
    answer = offline_reply([{"role": "user", "content": "Что такое AP?"}], "ru")
    assert "Accounts Payable" in answer


def test_offline_assistant_reads_saved_diagnostic_list():
    diagnostics = [
        {"type": "duplicate_invoice", "message": "Повторяющийся номер счёта", "row": 2},
        {"type": "negative_value", "message": "Отрицательная сумма", "row": 5},
    ]
    answer = offline_reply(
        [{"role": "user", "content": "Объясни результаты диагностики"}],
        "ru",
        diagnostics,
    )
    assert "Найдено замечаний: 2" in answer
    assert "Повторяющийся номер счёта" in answer
