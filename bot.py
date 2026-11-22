"""
🌙 Бот-визитка Night Kai (Telegram, библиотека pyTelegramBotAPI).

Что умеет бот:
  • рассказывает «Про меня» (текст из README профиля на GitHub);
  • показывает мои проекты из базы данных (описание, статус, навыки, ссылка);
  • принимает отзывы с оценкой от 1 до 5 звёзд и показывает их всем пользователям;
  • показывает кошелёк TON для пожертвований.

Два вида клавиатур:
  • inline-кнопки под сообщением (навигация по разделам);
  • reply-клавиатура внизу экрана. Она ОДНОРАЗОВАЯ: после нажатия на кнопку
    скрывается (параметр one_time_keyboard=True). Вернуть её можно командой /menu.

Структура файла:
  1. Настройки и тексты
  2. Клавиатуры
  3. Содержимое разделов
  4. Обработчики команд
  5. Обработчики текстовых сообщений
  6. Обработчик inline-кнопок
  7. Запуск
"""
import html
import telebot
from telebot import types
from config import token, DATABASE
from db_manager import DB_Manager

try:
    from config import TON_WALLET  # адрес кошелька для пожертвований (задаётся в config.py)
except ImportError:
    TON_WALLET = None

bot = telebot.TeleBot(token)
manager = DB_Manager(DATABASE)

# ═══════════════════════════ 1. НАСТРОЙКИ И ТЕКСТЫ ═══════════════════════════

# user_id, под которым в базе лежат мои проекты (см. DB_Manager.import_my_projects)
PORTFOLIO_USER_ID = 1

MAX_REVIEW_LEN = 500   # максимальная длина отзыва в символах
REVIEWS_PER_PAGE = 5   # сколько отзывов показывать на одной странице

# Состояние пользователей: user_id -> {'rating': N}.
# Если пользователь есть в словаре, то он сейчас пишет отзыв и следующее его сообщение станет текстом отзыва.
user_state = {}

# Названия кнопок reply-клавиатуры
BTN_ABOUT = '👤 Про меня'
BTN_PROJECTS = '📁 Мои проекты'
BTN_REVIEWS = '⭐ Отзывы'
BTN_DONATE = '💎 Пожертвовать'
BTN_INFO = 'ℹ️ Команды'

# Какая кнопка reply-клавиатуры открывает какой раздел
REPLY_BUTTONS = {
    BTN_ABOUT: 'about',
    BTN_PROJECTS: 'projects',
    BTN_REVIEWS: 'reviews',
    BTN_DONATE: 'donate',
    BTN_INFO: 'info',
}

# Эмодзи для статусов проектов
STATUS_EMOJI = {
    'На этапе проектирования': '📝',
    'В процессе разработки': '🚧',
    'Разработан. Готов к использованию.': '✅',
    'Обновлен': '🔄',
    'Завершен. Не поддерживается': '🏁',
}

WELCOME_TEXT = """\
🌙 <b>Привет! Я бот-визитка Матвея (Night Kai)</b>

Здесь можно:
👤 узнать, кто я
📁 посмотреть мои проекты
⭐ оставить отзыв
💎 поддержать мои проекты

Выбери раздел 👇"""

# Справка по командам. Показывается по команде /info и по кнопке «Команды».
INFO_TEXT = """\
ℹ️ <b>Вот команды, которые могут тебе помочь:</b>

/start - 🚀 запустить бота и открыть меню
/menu - 📋 показать меню и кнопки внизу экрана
/about - 👤 рассказ обо мне
/projects - 📁 список моих проектов
/reviews - ⭐ прочитать отзывы или написать свой
/donate - 💎 поддержать проекты (кошелёк TON)
/info - ℹ️ эта справка

Также ты можешь ввести название проекта (например, <code>DayPlan</code>) и узнать информацию о нём!"""

# Текст раздела «Про меня». Взят из README главного репозитория https://github.com/NightKaiDEV/NightKaiDEV
ABOUT_TEXT = """\
<b>👋 Привет, меня зовут Матвей!</b>

Я Night Kai, ночной разработчик, который каждый день продолжает учиться и расти. Лучше всего я работаю в тишине ночью, поэтому большая часть моего кода пишется после заката, с чашкой чая и большим любопытством. 🌙

Я пока не эксперт, и меня это устраивает. Каждый исправленный баг и каждый законченный проект делают меня лучше как программиста.

<b>🐍 Python</b>
Python — мой главный инструмент, чтобы быстро создавать вещи. С его помощью я:
• изучаю основы: переменные, функции, классы и модули
• пишу небольшие скрипты, автоматизирующие скучные задачи
• делаю плагины для exteraGram, настраиваемого Telegram-клиента

<b>🔌 Плагины exteraGram</b>
Мне нравится делать плагины, которые добавляют мессенджеру новые функции. Это учит меня:
• читать и понимать чужой код
• работать с API и хуками
• тестировать, отлаживать и улучшать свои проекты
• думать о людях, которые будут этим пользоваться

<b>🧱 Pascal</b>
Pascal — мой любимый язык, потому что он сложный и интересный. Его строгая структура заставляет внимательно думать о типах, логике и устройстве программы. Pascal научил меня дисциплине и сделал лучше во всех остальных языках.

<b>🎯 Над чем работаю</b>
• становлюсь сильнее в Python и Pascal
• создаю и улучшаю плагины exteraGram
• учусь чистому коду и хорошей структуре проектов
• исследую новые идеи, по одному небольшому проекту

<b>🌱 Моя философия</b>
Трудным вещам стоит учиться. Каждая ошибка — это урок. Продолжай делать, даже в 3 часа ночи.

<b>📫 Давай общаться</b>
Я рад знакомству с другими учениками, обмену идеями, отзывам и помощи с плагинами. Если тебе нравятся Python, Pascal или моды для Telegram — пиши!

Night Kai 🌙: кодим при лунном свете.

🌍 Живу в Нью-Йорке
🧠 Сейчас изучаю Rust

🔗 <a href="https://github.com/NightKaiDEV">Мой GitHub</a>
"""


# ═══════════════════════════ 2. КЛАВИАТУРЫ ═══════════════════════════

def reply_menu():
    """Reply-клавиатура внизу экрана.

    one_time_keyboard=True делает её одноразовой: после нажатия на любую кнопку
    Telegram автоматически скрывает клавиатуру (её можно снова открыть значком
    рядом с полем ввода или командой /menu).
    resize_keyboard=True подгоняет размер кнопок под их содержимое.
    """
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True, row_width=2)
    markup.add(BTN_ABOUT, BTN_PROJECTS, BTN_REVIEWS, BTN_DONATE, BTN_INFO)
    return markup


def main_menu():
    """Главное inline-меню: разделы бота."""
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton(BTN_ABOUT, callback_data='about'))
    markup.add(types.InlineKeyboardButton(BTN_PROJECTS, callback_data='projects'))
    markup.add(types.InlineKeyboardButton(BTN_REVIEWS, callback_data='reviews'))
    markup.add(types.InlineKeyboardButton(BTN_DONATE, callback_data='donate'))
    markup.add(types.InlineKeyboardButton(BTN_INFO, callback_data='info'))
    return markup


def back_menu(target='menu'):
    """Клавиатура с одной кнопкой «Назад»."""
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton('⬅️ В меню' if target == 'menu' else '⬅️ Назад',
                                          callback_data=target))
    return markup


def projects_menu():
    """Список проектов из базы данных: по кнопке на каждый проект."""
    markup = types.InlineKeyboardMarkup()
    for project in manager.get_projects(PORTFOLIO_USER_ID):
        project_id, project_name = project[0], project[2]
        markup.add(types.InlineKeyboardButton(f'📂 {project_name}', callback_data=f'project_{project_id}'))
    markup.add(types.InlineKeyboardButton('⬅️ В меню', callback_data='menu'))
    return markup


def reviews_menu():
    """Меню раздела «Отзывы»: написать или посмотреть."""
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton('✍️ Написать отзыв', callback_data='review_write'))
    markup.add(types.InlineKeyboardButton('👀 Посмотреть отзывы', callback_data='reviews_list_0'))
    markup.add(types.InlineKeyboardButton('⬅️ В меню', callback_data='menu'))
    return markup


def rating_menu():
    """Кнопки выбора оценки от 1 до 5 звёзд."""
    markup = types.InlineKeyboardMarkup(row_width=5)
    markup.add(*[types.InlineKeyboardButton(f'{i}⭐', callback_data=f'rate_{i}') for i in range(1, 6)])
    markup.add(types.InlineKeyboardButton('❌ Отмена', callback_data='reviews'))
    return markup


# ═══════════════════════════ 3. СОДЕРЖИМОЕ РАЗДЕЛОВ ═══════════════════════════
# Каждая функция возвращает пару (текст, клавиатура). Так один и тот же раздел
# можно показать и по команде, и по reply-кнопке, и по inline-кнопке.

def stars(n):
    """Рисует оценку звёздами: 3 -> ⭐⭐⭐☆☆"""
    return '⭐' * n + '☆' * (5 - n)


def author_name(user):
    """Имя автора отзыва: @username, а если его нет, то имя из Telegram."""
    return f'@{user.username}' if user.username else (user.first_name or 'Аноним')


def menu_content():
    return WELCOME_TEXT, main_menu()


def about_content():
    return ABOUT_TEXT, back_menu()


def info_content():
    return INFO_TEXT, back_menu()


def projects_content():
    return '📁 <b>Мои проекты</b>\nВыбери проект, чтобы узнать подробнее 👇', projects_menu()


def reviews_content():
    return '⭐ <b>Отзывы</b>\nВыбери действие:', reviews_menu()


def donate_content():
    """Раздел «Пожертвовать»: адрес кошелька TON и обязательное предупреждение."""
    if TON_WALLET:
        wallet = f'<code>{html.escape(TON_WALLET)}</code>\n(нажми на адрес, чтобы скопировать)'
    else:
        wallet = '<i>Адрес кошелька пока не указан.</i>'
    text = ('💎 <b>Пожертвовать</b>\n\n'
            'Спасибо, что хочешь поддержать мои проекты! 🙏\n\n'
            '⚠️ <b>ВАЖНО: отправляй только Gram (Toncoin) и USDT в сети TON!</b>\n'
            'Другие монеты или другие сети приведут к потере средств.\n\n'
            f'Кошелёк:\n{wallet}')
    return text, back_menu()


# Соответствие «ключ раздела -> функция». Ключи совпадают с callback_data inline-кнопок.
SECTIONS = {
    'menu': menu_content,
    'about': about_content,
    'info': info_content,
    'projects': projects_content,
    'reviews': reviews_content,
    'donate': donate_content,
}


def project_content(project_id):
    """Карточка одного проекта: (текст, клавиатура) или None, если проекта нет."""
    project = next((p for p in manager.get_projects(PORTFOLIO_USER_ID) if p[0] == project_id), None)
    if project is None:
        return None
    name, description, url, status = manager.get_project_info(PORTFOLIO_USER_ID, project[2])[0]
    skills = manager.get_project_skills(name)

    text = f'📂 <b>{html.escape(name)}</b>\n━━━━━━━━━━━━━━━━\n'
    if description:
        text += f'📝 {html.escape(description)}\n\n'
    text += f'📌 Статус: {STATUS_EMOJI.get(status, "•")} {html.escape(status)}\n'
    if skills:
        text += f'🛠 Навыки: {html.escape(skills)}\n'

    markup = types.InlineKeyboardMarkup()
    if url:
        markup.add(types.InlineKeyboardButton('🔗 Открыть на GitHub', url=url))
    markup.add(types.InlineKeyboardButton('⬅️ К проектам', callback_data='projects'))
    return text, markup


def find_project_id(name):
    """Ищет проект по названию (без учёта регистра). Возвращает project_id или None."""
    name = name.strip().lower()
    for project in manager.get_projects(PORTFOLIO_USER_ID):
        if project[2].lower() == name:
            return project[0]
    return None


def reviews_page(page):
    """Страница со списком отзывов: (текст, клавиатура). Сначала показываются новые."""
    total, avg = manager.get_reviews_stats()
    markup = types.InlineKeyboardMarkup()
    if total == 0:
        markup.add(types.InlineKeyboardButton('✍️ Написать отзыв', callback_data='review_write'))
        markup.add(types.InlineKeyboardButton('⬅️ Назад', callback_data='reviews'))
        return 'Пока нет отзывов. Будь первым! ✨', markup

    pages = (total + REVIEWS_PER_PAGE - 1) // REVIEWS_PER_PAGE
    page = max(0, min(page, pages - 1))  # защита от выхода за границы списка
    text = f'⭐ <b>Отзывы</b>\nСредняя оценка: <b>{avg:.1f}</b> / 5 (всего: {total})\n\n'
    for author, rating, review_text, created_at in manager.get_reviews(REVIEWS_PER_PAGE, page * REVIEWS_PER_PAGE):
        text += (f'<b>{html.escape(author)}</b> — {stars(rating)} ({rating}/5)\n'
                 f'{html.escape(review_text)}\n'
                 f'🕒 {created_at[:10]}\n\n')

    nav = []
    if page > 0:
        nav.append(types.InlineKeyboardButton('◀️', callback_data=f'reviews_list_{page - 1}'))
    nav.append(types.InlineKeyboardButton(f'{page + 1}/{pages}', callback_data=f'reviews_list_{page}'))
    if page < pages - 1:
        nav.append(types.InlineKeyboardButton('▶️', callback_data=f'reviews_list_{page + 1}'))
    markup.row(*nav)
    markup.add(types.InlineKeyboardButton('✍️ Написать отзыв', callback_data='review_write'))
    markup.add(types.InlineKeyboardButton('⬅️ Назад', callback_data='reviews'))
    return text, markup


def send(chat_id, content):
    """Отправляет раздел новым сообщением (для команд и reply-кнопок)."""
    text, markup = content
    bot.send_message(chat_id, text, reply_markup=markup, parse_mode='HTML',
                     disable_web_page_preview=True)


def show(call, text, markup):
    """Заменяет текст сообщения с inline-кнопками, не создавая новое (для inline-кнопок)."""
    try:
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                              reply_markup=markup, parse_mode='HTML',
                              disable_web_page_preview=True)
    except telebot.apihelper.ApiTelegramException:
        pass  # например, текст не изменился при повторном нажатии


# ═══════════════════════════ 4. ОБРАБОТЧИКИ КОМАНД ═══════════════════════════

def open_menu(message):
    """Показывает главное inline-меню и одноразовую reply-клавиатуру.

    Reply-клавиатура отправляется отдельным сообщением, потому что в одном
    сообщении может быть только один тип клавиатуры.
    """
    user_state.pop(message.from_user.id, None)  # незаконченный отзыв сбрасывается
    send(message.chat.id, menu_content())
    bot.send_message(message.chat.id, 'Или используй кнопки внизу 👇', reply_markup=reply_menu())


def open_section(message, key):
    """Показывает раздел key (см. SECTIONS) новым сообщением."""
    user_state.pop(message.from_user.id, None)  # незаконченный отзыв сбрасывается
    send(message.chat.id, SECTIONS[key]())


@bot.message_handler(commands=['start'])
def start(message):
    """
    Хендлер для запуска бота: приветствие, главное меню и одноразовая reply-клавиатура
    """
    open_menu(message)


@bot.message_handler(commands=['menu'])
def menu(message):
    """
    Хендлер для повторного показа меню и кнопок внизу экрана
    """
    open_menu(message)


@bot.message_handler(commands=['info'])
def info(message):
    """
    Хендлер для информирования о возможных командах
    """
    open_section(message, 'info')


@bot.message_handler(commands=['about'])
def about(message):
    """
    Хендлер для показа информации обо мне (текст из README профиля GitHub)
    """
    open_section(message, 'about')


@bot.message_handler(commands=['projects'])
def projects(message):
    """
    Хендлер для показа списка проектов из базы данных
    """
    open_section(message, 'projects')


@bot.message_handler(commands=['reviews'])
def reviews(message):
    """
    Хендлер для раздела отзывов: написать отзыв или посмотреть чужие
    """
    open_section(message, 'reviews')


@bot.message_handler(commands=['donate'])
def donate(message):
    """
    Хендлер для раздела пожертвований: кошелёк TON и предупреждение о монетах и сети
    """
    open_section(message, 'donate')


# ═══════════════════════════ 5. ОБРАБОТЧИКИ ТЕКСТА ═══════════════════════════

@bot.message_handler(func=lambda m: m.text in REPLY_BUTTONS)
def reply_button(message):
    """
    Хендлер для кнопок reply-клавиатуры (они приходят как обычный текст)

    Клавиатура одноразовая, поэтому после нажатия Telegram скрывает её сам.
    Незаконченный отзыв сбрасывается, чтобы текст кнопки не сохранился как отзыв.
    """
    user_state.pop(message.from_user.id, None)
    send(message.chat.id, SECTIONS[REPLY_BUTTONS[message.text]]())


@bot.message_handler(content_types=['text'],
                     func=lambda m: m.from_user.id in user_state and not m.text.startswith('/'))
def receive_review(message):
    """
    Хендлер для приёма текста отзыва (срабатывает, только если пользователь уже выбрал оценку)

    Слишком длинный текст не принимается, оценка при этом сохраняется. Готовый отзыв
    записывается в базу вместе с автором, и его видят все пользователи.
    """
    text = message.text.strip()
    if len(text) > MAX_REVIEW_LEN:
        bot.reply_to(message, f'Слишком длинно ({len(text)}). Сократи отзыв до {MAX_REVIEW_LEN} символов и отправь ещё раз.')
        return
    rating = user_state.pop(message.from_user.id)['rating']
    manager.add_review(message.from_user.id, author_name(message.from_user), rating, text)
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton('👀 Посмотреть отзывы', callback_data='reviews_list_0'))
    markup.add(types.InlineKeyboardButton('⬅️ В меню', callback_data='menu'))
    bot.send_message(message.chat.id, f'Спасибо за отзыв! {stars(rating)} 🙌', reply_markup=markup)


@bot.message_handler(func=lambda m: m.text and find_project_id(m.text) is not None)
def project_by_name(message):
    """
    Хендлер для поиска проекта по названию (например, DayPlan): показывает его карточку
    """
    send(message.chat.id, project_content(find_project_id(message.text)))


@bot.message_handler(func=lambda m: True)
def unknown_message(message):
    """
    Хендлер для непонятных сообщений: подсказывает, где посмотреть список команд
    """
    bot.reply_to(message, 'Не понял 🤔 Напиши /info, чтобы увидеть список команд.')


# ═══════════════════════════ 6. ОБРАБОТЧИК INLINE-КНОПОК ═══════════════════════════

@bot.callback_query_handler(func=lambda call: True)
def handle_buttons(call):
    """
    Хендлер для всех inline-кнопок. Что делать, определяет call.data:

    menu / about / info / projects / reviews / donate  - показать раздел (см. SECTIONS)
    project_<id>      - карточка проекта
    review_write      - выбор оценки для нового отзыва
    rate_<1-5>        - оценка выбрана, ждём текст отзыва
    reviews_list_<n>  - страница n списка отзывов
    """
    bot.answer_callback_query(call.id)  # убирает «часики» на кнопке

    # любая кнопка, кроме выбора оценки, отменяет незаконченный отзыв
    if not (call.data.startswith('rate_') or call.data == 'review_write'):
        user_state.pop(call.from_user.id, None)

    if call.data in SECTIONS:
        show(call, *SECTIONS[call.data]())

    elif call.data == 'review_write':
        show(call, '✍️ <b>Новый отзыв</b>\nПоставь оценку от 1 до 5:', rating_menu())

    elif call.data.startswith('rate_'):
        rating = int(call.data.split('_')[1])
        user_state[call.from_user.id] = {'rating': rating}  # дальше сработает receive_review
        cancel = types.InlineKeyboardMarkup()
        cancel.add(types.InlineKeyboardButton('❌ Отмена', callback_data='reviews'))
        show(call, f'Оценка: {stars(rating)}\n\nТеперь отправь текст отзыва одним сообщением '
                   f'(до {MAX_REVIEW_LEN} символов).', cancel)

    elif call.data.startswith('reviews_list_'):
        show(call, *reviews_page(int(call.data.split('_')[2])))

    elif call.data.startswith('project_'):
        content = project_content(int(call.data.split('_')[1]))
        if content:
            show(call, *content)
        else:
            show(call, 'Проект не найден 😕', projects_menu())


# ═══════════════════════════ 7. ЗАПУСК ═══════════════════════════

if __name__ == '__main__':
    manager.create_tables()                         # создаёт таблицы, если их ещё нет
    manager.default_insert()                        # навыки и статусы по умолчанию
    manager.import_my_projects(PORTFOLIO_USER_ID)   # мои проекты (повторный вызов дублей не создаёт)
    print('Бот запущен...')
    bot.infinity_polling()
