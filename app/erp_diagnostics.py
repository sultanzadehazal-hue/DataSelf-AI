
import re


ERRORS = {
    "ORA-00942": {
        "ru": {
            "meaning": "Таблица или представление не найдены",
            "possible_causes": [
                "Неправильное имя таблицы",
                "Таблица находится в другой схеме",
                "Недостаточно прав доступа"
            ],
            "recommended_checks": [
                "Проверить имя таблицы",
                "Проверить схему владельца таблицы",
                "Проверить права пользователя"
            ]
        },
        "en": {
            "meaning": "Table or view does not exist",
            "possible_causes": [
                "Incorrect table name",
                "Table belongs to another schema",
                "Insufficient access privileges"
            ],
            "recommended_checks": [
                "Check the table name",
                "Check the table owner schema",
                "Check user privileges"
            ]
        },
        "az": {
            "meaning": "Cədvəl və ya görünüş tapılmadı",
            "possible_causes": [
                "Cədvəlin adı yanlışdır",
                "Cədvəl başqa sxemdə yerləşir",
                "İstifadəçinin giriş icazəsi kifayət deyil"
            ],
            "recommended_checks": [
                "Cədvəlin adını yoxlayın",
                "Cədvəlin sahib olduğu sxemi yoxlayın",
                "İstifadəçi icazələrini yoxlayın"
            ]
        }
    },

    "ORA-00904": {
        "ru": {
            "meaning": "Недопустимый идентификатор",
            "possible_causes": [
                "Неправильное имя столбца",
                "Столбец отсутствует в таблице",
                "Ошибка в написании имени"
            ],
            "recommended_checks": [
                "Проверить название столбца",
                "Проверить структуру таблицы",
                "Проверить SQL-запрос"
            ]
        },
        "en": {
            "meaning": "Invalid identifier",
            "possible_causes": [
                "Incorrect column name",
                "Column does not exist in the table",
                "Typographical error in the identifier"
            ],
            "recommended_checks": [
                "Check the column name",
                "Check the table structure",
                "Check the SQL query"
            ]
        },
        "az": {
            "meaning": "Yanlış identifikator",
            "possible_causes": [
                "Sütunun adı yanlışdır",
                "Sütun cədvəldə mövcud deyil",
                "Adın yazılışında səhv var"
            ],
            "recommended_checks": [
                "Sütunun adını yoxlayın",
                "Cədvəlin strukturunu yoxlayın",
                "SQL sorğusunu yoxlayın"
            ]
        }
    },

    "ORA-00001": {
        "ru": {
            "meaning": "Нарушено ограничение уникальности",
            "possible_causes": [
                "Добавляется уже существующая запись",
                "Повторяется значение уникального ключа"
            ],
            "recommended_checks": [
                "Проверить существование записи",
                "Проверить уникальный ключ",
                "Проверить логику INSERT или UPDATE"
            ]
        },
        "en": {
            "meaning": "Unique constraint violated",
            "possible_causes": [
                "An existing record is being inserted again",
                "A unique key value is duplicated"
            ],
            "recommended_checks": [
                "Check whether the record already exists",
                "Check the unique key",
                "Check the INSERT or UPDATE logic"
            ]
        },
        "az": {
            "meaning": "Unikallıq məhdudiyyəti pozulub",
            "possible_causes": [
                "Mövcud qeyd yenidən əlavə edilir",
                "Unikal açarın dəyəri təkrarlanır"
            ],
            "recommended_checks": [
                "Qeydin artıq mövcud olub-olmadığını yoxlayın",
                "Unikal açarı yoxlayın",
                "INSERT və ya UPDATE məntiqini yoxlayın"
            ]
        }
    },

    "ORA-01400": {
        "ru": {
            "meaning": "Нельзя вставить NULL в обязательный столбец",
            "possible_causes": [
                "Не передано обязательное значение",
                "Поле не имеет значения по умолчанию"
            ],
            "recommended_checks": [
                "Проверить обязательные поля",
                "Проверить входные данные",
                "Проверить ограничения таблицы"
            ]
        },
        "en": {
            "meaning": "Cannot insert NULL into a required column",
            "possible_causes": [
                "A required value was not provided",
                "The field has no default value"
            ],
            "recommended_checks": [
                "Check required fields",
                "Check input data",
                "Check table constraints"
            ]
        },
        "az": {
            "meaning": "Məcburi sütuna NULL daxil etmək mümkün deyil",
            "possible_causes": [
                "Məcburi dəyər göndərilməyib",
                "Sahənin standart dəyəri yoxdur"
            ],
            "recommended_checks": [
                "Məcburi sahələri yoxlayın",
                "Daxil edilən məlumatları yoxlayın",
                "Cədvəl məhdudiyyətlərini yoxlayın"
            ]
        }
    },

    "ORA-02291": {
        "ru": {
            "meaning": "Нарушено ограничение внешнего ключа",
            "possible_causes": [
                "Родительская запись не существует",
                "Указан неправильный внешний ключ"
            ],
            "recommended_checks": [
                "Проверить наличие родительской записи",
                "Проверить значение внешнего ключа",
                "Проверить связь между таблицами"
            ]
        },
        "en": {
            "meaning": "Foreign key constraint violated",
            "possible_causes": [
                "The parent record does not exist",
                "An incorrect foreign key was provided"
            ],
            "recommended_checks": [
                "Check whether the parent record exists",
                "Check the foreign key value",
                "Check the relationship between tables"
            ]
        },
        "az": {
            "meaning": "Xarici açar məhdudiyyəti pozulub",
            "possible_causes": [
                "Əsas cədvəldə uyğun qeyd mövcud deyil",
                "Yanlış xarici açar göstərilib"
            ],
            "recommended_checks": [
                "Əsas qeydin mövcudluğunu yoxlayın",
                "Xarici açarın dəyərini yoxlayın",
                "Cədvəllər arasındakı əlaqəni yoxlayın"
            ]
        }
    },

    "ORA-01722": {
        "ru": {
            "meaning": "Недопустимое числовое значение",
            "possible_causes": [
                "Вместо числа передан текст",
                "Неправильный формат числа",
                "Ошибка преобразования типов"
            ],
            "recommended_checks": [
                "Проверить входное значение",
                "Проверить TO_NUMBER",
                "Проверить тип данных столбца"
            ]
        },
        "en": {
            "meaning": "Invalid number",
            "possible_causes": [
                "Text was provided instead of a number",
                "Incorrect number format",
                "Data type conversion error"
            ],
            "recommended_checks": [
                "Check the input value",
                "Check TO_NUMBER",
                "Check the column data type"
            ]
        },
        "az": {
            "meaning": "Yanlış ədədi dəyər",
            "possible_causes": [
                "Ədəd əvəzinə mətn göndərilib",
                "Ədəd formatı yanlışdır",
                "Məlumat tipinin çevrilməsində xəta var"
            ],
            "recommended_checks": [
                "Daxil edilən dəyəri yoxlayın",
                "TO_NUMBER funksiyasını yoxlayın",
                "Sütunun məlumat tipini yoxlayın"
            ]
        }
    },

    "ORA-01861": {
        "ru": {
            "meaning": "Строка не соответствует формату даты",
            "possible_causes": [
                "Неправильный формат даты",
                "Формат строки не совпадает с форматом преобразования"
            ],
            "recommended_checks": [
                "Проверить формат даты",
                "Проверить маску TO_DATE",
                "Проверить исходное значение"
            ]
        },
        "en": {
            "meaning": "Literal does not match format string",
            "possible_causes": [
                "Incorrect date format",
                "The string format does not match the conversion format"
            ],
            "recommended_checks": [
                "Check the date format",
                "Check the TO_DATE format mask",
                "Check the original value"
            ]
        },
        "az": {
            "meaning": "Mətn göstərilən formata uyğun deyil",
            "possible_causes": [
                "Tarix formatı yanlışdır",
                "Mətnin formatı çevirmə formatına uyğun deyil"
            ],
            "recommended_checks": [
                "Tarix formatını yoxlayın",
                "TO_DATE format maskasını yoxlayın",
                "İlkin dəyəri yoxlayın"
            ]
        }
    }
}


UNKNOWN_MESSAGES = {
    "ru": {
        "meaning": "Ошибка пока отсутствует в базе диагностики",
        "recommended_checks": [
            "Проверить код ошибки Oracle",
            "Добавить описание ошибки в базу диагностики"
        ]
    },
    "en": {
        "meaning": "This error is not yet included in the diagnostic database",
        "recommended_checks": [
            "Check the Oracle error code",
            "Add the error description to the diagnostic database"
        ]
    },
    "az": {
        "meaning": "Bu xəta hələ diaqnostika bazasına daxil edilməyib",
        "recommended_checks": [
            "Oracle xəta kodunu yoxlayın",
            "Xətanın təsvirini diaqnostika bazasına əlavə edin"
        ]
    }
}


def diagnose_oracle_error(error_code, language="ru"):
    language = language if language in ("ru", "en", "az") else "ru"

    if not isinstance(error_code, str) or not error_code.strip():
        error_code = "UNKNOWN"
    else:
        error_code = error_code.strip().upper()

    # Позволяет извлекать код из полного сообщения Oracle
    match = re.search(r"ORA-\d{5}", error_code)

    if match:
        error_code = match.group(0)

    if error_code in ERRORS:
        return {
            "error": error_code,
            **ERRORS[error_code][language]
        }

    unknown = UNKNOWN_MESSAGES[language]

    return {
        "error": error_code,
        "meaning": unknown["meaning"],
        "possible_causes": [],
        "recommended_checks": unknown["recommended_checks"]
    }
