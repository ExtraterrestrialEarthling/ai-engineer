# NER Extractor (Structured Outputs) 📄🔍

![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green) ![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-black) ![Pydantic](https://img.shields.io/badge/Pydantic-v2-red)

Микросервис для автоматизированного извлечения именованных сущностей (NER) из неструктурированных документов.
Использует самую свежую технологию **OpenAI Structured Outputs** (`client.beta.chat.completions.parse`) для гарантии 100% валидности получаемого JSON.

## Особенности проекта
1. **Strict Mode**: Благодаря `response_format` модель никогда не выдумывает поля (галлюцинации схемы) и строго соблюдает заданные типы (включая AnyOf/Union для разных сущностей).
2. **Pydantic Validation**: Схемы сущностей `Address`, `Person` и `Event` описаны на Pydantic v2. Это позволяет автоматически генерировать JSON Schema для OpenAI.
3. **Готовность к Production**: Легко масштабируется, содержит Dependency Injection для моков/тестов.

## Запуск проекта

1. Перейдите в папку проекта: `cd ner_extractor`
2. Создайте виртуальное окружение: `python -m venv venv`
3. Установите зависимости: `pip install -r requirements.txt`
4. Скопируйте `.env.example` в `.env` и вставьте ваш OpenAI API Key.
5. Запустите сервер (используется порт 8001): `uvicorn src.api.main:app --reload --port 8001`

## API Reference
**POST** `/entities`
Тело запроса:
```json
{
  "document_text": "Вчера, 12 октября 2024 года в 15:00, состоялось собрание. Присутствовал Иванов Иван Иванович, возраст 45 лет, должность 'начальник'. Встреча прошла по адресу: Россия, г. Москва, ул. Тверская, д. 1."
}
```

Модель гарантированно вернет массив `entities` с валидной структурой.
