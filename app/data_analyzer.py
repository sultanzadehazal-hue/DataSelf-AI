
ERROR_MESSAGES = {
    "ru": {
        "empty": "Таблица пустая"
    },
    "en": {
        "empty": "The table is empty"
    },
    "az": {
        "empty": "Cədvəl boşdur"
    }
}


def analyze_data(rows, language="ru"):

    language = language if language in ERROR_MESSAGES else "ru"
    messages = ERROR_MESSAGES[language]

    if not rows:
        return {
            "status": "error",
            "message": messages["empty"]
        }

    # 1. Собираем названия всех колонок
    columns = list(dict.fromkeys(
        column
        for row in rows
        for column in row.keys()
    ))

    total_rows = len(rows)

    # 2. Проверяем пустые значения
    empty_values = {}

    for column in columns:
        empty_count = 0

        for row in rows:
            value = row.get(column)

            if value is None or str(value).strip() == "":
                empty_count += 1

        empty_values[column] = empty_count

    # 3. Ищем дубликаты строк
    seen_rows = set()
    duplicate_count = 0

    for row in rows:
        row_key = tuple(
            str(row.get(column)) for column in columns
        )

        if row_key in seen_rows:
            duplicate_count += 1
        else:
            seen_rows.add(row_key)

    # 4. Проверяем структуру строк
    inconsistent_rows = []

    for index, row in enumerate(rows, start=1):
        missing_columns = [
            column for column in columns
            if column not in row
        ]

        if missing_columns:
            inconsistent_rows.append({
                "row": index,
                "missing_columns": missing_columns
            })

    # 5. Проверяем отрицательные значения
    non_negative_fields = [
        "salary", "amount", "price",
        "quantity", "age", "balance"
    ]

    negative_values = {}

    for column in columns:
        if column.lower() not in non_negative_fields:
            continue

        problems = []

        for index, row in enumerate(rows, start=1):
            value = row.get(column)

            try:
                if value is not None and str(value).strip() != "":
                    number = float(value)

                    if number < 0:
                        problems.append({
                            "row": index,
                            "value": value
                        })

            except (ValueError, TypeError):
                continue

        if problems:
            negative_values[column] = problems

    # 6. Определяем числовые колонки
    numeric_columns = []

    for column in columns:
        values = [
            row.get(column)
            for row in rows
            if row.get(column) is not None
            and str(row.get(column)).strip() != ""
        ]

        if values:
            try:
                for value in values:
                    float(value)

                numeric_columns.append(column)

            except (ValueError, TypeError):
                pass

    # 7. Проверяем нулевые суммы
    zero_values = {}

    for column in columns:
        if column.lower() != "amount":
            continue

        problems = []

        for index, row in enumerate(rows, start=1):
            value = row.get(column)

            try:
                if value is not None and str(value).strip() != "":
                    number = float(value)

                    if number == 0:
                        problems.append({
                            "row": index,
                            "value": value
                        })

            except (ValueError, TypeError):
                continue

        if problems:
            zero_values[column] = problems

    # 8. Возвращаем результаты анализа
    return {
        "status": "success",
        "total_rows": total_rows,
        "total_columns": len(columns),
        "columns": columns,
        "empty_values": empty_values,
        "duplicate_rows": duplicate_count,
        "inconsistent_rows": inconsistent_rows,
        "negative_values": negative_values,
        "numeric_columns": numeric_columns,
        "zero_values": zero_values
    }
