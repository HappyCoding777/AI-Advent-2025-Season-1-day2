import requests
import json
import re

API_KEY = "KEY_HERE"  # Вставь сюда свой ключ OpenRouter API
MODEL = "deepseek-chat"  # Для чата

def try_fix_json(text):
    try:
        match = re.search(r"\{[\s\S]*\}", text)
        if match:
            return json.loads(match.group())
    except json.JSONDecodeError:
        return None
    return None

def get_json_from_llm(user_prompt):
    prompt = f"""
Ты — AI-агент.  
Всегда отвечай строго в формате JSON, без лишнего текста.

Структура ответа:

{{
  "title": "string",
  "items": [
    {{
      "name": "string",
      "description": "string",
      "score": number
    }},
    ...
  ]
}}

Заполни поля для темы: "{user_prompt}"
    """

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0
    }

    response = requests.post(
        "https://api.deepseek.com/v1/chat/completions",
        headers=headers,
        json=payload
    )

    if response.status_code != 200:
        print(f"Ошибка {response.status_code} от DeepSeek API:")
        print(response.text)
        return None

    data = response.json()

    if "choices" not in data:
        print("Неверный формат ответа API:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return None

    content = data["choices"][0]["message"]["content"]

    # Попытка распарсить JSON из ответа
    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        parsed = try_fix_json(content)

    return parsed

if __name__ == "__main__":
    user_prompt = input("Введите тему или задание для LLM: ")
    result = get_json_from_llm(user_prompt)

    if result:
        print("\n✅ Полученный JSON:")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("\n🚫 Не удалось получить корректный JSON из ответа")
