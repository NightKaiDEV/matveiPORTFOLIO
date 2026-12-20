# 🌙 Night Kai Portfolio

Telegram-портфолио Матвея (Night Kai) на Python, pyTelegramBotAPI и SQLite.

## Возможности

- 🌙 Тёмный стиль сообщений и меню
- 👤 Информация обо мне
- 📁 Карточки проектов с описанием, статусом, технологиями и GitHub-ссылкой
- ⭐ Отзывы с оценкой 1–5 и страницами
- 💎 Раздел поддержки через TON
- 🌐 Русский и английский языки
- 🛠 Админ-панель для Telegram ID `8782288682`
- 📊 Статистика, добавление и удаление проектов

## Установка

```bash
git clone -b night-kai-v2 https://github.com/NightKaiDEV/matveiPORTFOLIO.git
cd matveiPORTFOLIO
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Для Windows активируй окружение командой `.venv\\Scripts\\activate`.

## Настройка

Открой `config.py` и укажи токен BotFather:

```python
token = "ТОКЕН_БОТА"
DATABASE = "portfolio_db"
TON_WALLET = ""
```

Если TON-кошелёк не нужен, оставь `TON_WALLET` пустым.

## Запуск

```bash
python bot.py
```

При первом запуске база и таблицы создаются автоматически, проекты добавляются без дубликатов.

## Команды

- `/start` — открыть меню
- `/menu` — открыть меню
- `/about` — обо мне
- `/projects` — проекты
- `/reviews` — отзывы
- `/donate` — поддержать
- `/info` — справка
- `/admin` — админ-панель

## Файлы

- `bot.py` — Telegram-бот и интерфейс
- `db_manager.py` — SQLite и данные
- `config.py` — настройки и токен
