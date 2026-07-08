# IDENTITY AI

Telegram-бот для генерации AI-образов с вашим лицом.

**Стек:** aiogram 3 · Gemini 1.5 Flash · Pollinations (Flux) · InsightFace Face Swap · SQLite/PostgreSQL

---

## Возможности

- Регистрация по 3–5 селфи с биометрической валидацией
- Генерация образов по текстовой идее (RU/EN)
- Автоматическая подмена лица (Face Swap)
- Галерея и inline-режим для шаринга
- Очередь задач, кэш промптов, fallback провайдеров
- Webhook + health check для Railway

---

## Локальный запуск

```bash
git clone <repo>
cd identity_ai
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy env.example .env
```

Заполните в `.env`:
```
TELEGRAM_BOT_TOKEN=...
GEMINI_API_KEY=...
ADMIN_USER_IDS=ваш_telegram_id
BOT_MODE=polling
```

```bash
python bot.py
```

Модель `inswapper_128.onnx` скачается автоматически (~500 MB) при первом запуске.

---

## Деплой на Railway

### 1. Создайте проект

1. [railway.app](https://railway.app) → New Project → Deploy from GitHub
2. Добавьте **Volume** → Mount Path: `/data`
3. (Опционально) Добавьте **PostgreSQL** — скопируйте `DATABASE_URL`
4. (Опционально) Добавьте **Redis** — скопируйте `REDIS_URL`

### 2. Переменные окружения

| Переменная | Значение |
|------------|----------|
| `BOT_MODE` | `webhook` |
| `WEBHOOK_URL` | `https://ваш-проект.up.railway.app` |
| `TELEGRAM_BOT_TOKEN` | от @BotFather |
| `GEMINI_API_KEY` | от Google AI Studio |
| `ADMIN_USER_IDS` | ваш Telegram user ID |
| `DATA_ROOT` | `/data` |
| `AUTO_DOWNLOAD_MODELS` | `true` |
| `DATABASE_URL` | (если PostgreSQL addon) |

Railway автоматически задаёт `PORT` — не меняйте.

### 3. BotFather

- `/setcommands` — start, help
- Включите **Inline Mode** для шаринга образов

### 4. Проверка

```
https://ваш-проект.up.railway.app/health
→ {"status":"ok","service":"identity-ai",...}
```

В Telegram: `/start` → загрузите 3 селфи → «Сгенерировать образ»

Админ-команды (только `ADMIN_USER_IDS`):
- `/stats` — статистика
- `/ping` — проверка живости

---

## Структура хранения (Volume `/data`)

```
/data/
├── identity.db      # SQLite (если без PostgreSQL)
├── models/
│   └── inswapper_128.onnx
└── temp/
    ├── user_123/    # селфи
    └── gallery/     # сгенерированные образы
```

Без Volume файлы пропадут при пересоздании контейнера.

---

## Тесты

```bash
python -m pytest tests/ -v
```

---

## Переменные окружения

См. `env.example` — полный список с комментариями.

| Переменная | По умолчанию | Описание |
|------------|--------------|----------|
| `DAILY_GENERATION_LIMIT` | 30 | Лимит генераций в день на пользователя |
| `GENERATION_TIMEOUT` | 120 | Таймаут запроса к Pollinations (сек) |
| `MAX_CONCURRENT_TASKS` | 1 | Параллельных генераций |
| `DATA_ROOT` | `data` | Корень persistent storage |

---

## Архитектура

```
bot.py
├── core/runner.py          polling | webhook
├── handlers/               Telegram UI
├── services/               бизнес-логика
├── repositories/           доступ к БД
├── db/client.py            SQLite + PostgreSQL
└── queue_manager/          очередь генераций
```

Пайплайн генерации:
```
Идея → Gemini (промпт) → Flux/Turbo (картинка) → Face Swap → галерея
```

---

## Troubleshooting

| Проблема | Решение |
|----------|---------|
| Бот не отвечает на Railway | Проверьте `WEBHOOK_URL`, `/health`, логи |
| Face Swap не работает | Дождитесь загрузки модели; проверьте `MODELS_PATH` |
| Генерация падает | Pollinations может быть недоступен — бот пробует 3 провайдера |
| Селфи не принимаются | Нужно чёткое фото, 1 лицо, без сильного наклона |
| FSM сбрасывается | Подключите Redis (`REDIS_URL`) |

---

## Лицензия

Private / personal use.
