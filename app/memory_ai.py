from .memory import save_memory, get_memories

def is_important(text):
    keywords = [
        "мой проект",
        "я работаю",
        "я изучаю",
        "моя цель",
        "запомни",
        "в будущем",
        "я планирую"
    ]

    text = text.lower()

    for keyword in keywords:
        if keyword in text:
            return True

    return False

def remember_if_important(text):
    if is_important(text):
        memories = get_memories("important")

        for item in memories:
            if item["content"].strip().lower() == text.strip().lower():
                return False

        save_memory("important", text)
        return True

    return False