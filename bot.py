import html
import telebot
from telebot import types
from config import token, DATABASE
from db_manager import DB_Manager

try:
    from config import TON_WALLET
except ImportError:
    TON_WALLET = None

ADMIN_ID = 8782288682
PORTFOLIO_USER_ID = 1
MAX_REVIEW_LEN = 500
REVIEWS_PER_PAGE = 5

bot = telebot.TeleBot(token)
manager = DB_Manager(DATABASE)
user_state = {}

TEXT = {
    'ru': {
        'welcome': '🌙 <b>Night Kai Portfolio</b>\n\nДобро пожаловать! Здесь мои проекты, информация обо мне и отзывы.',
        'about': '👋 <b>Привет! Я Матвей — Night Kai.</b>\n\nИзучаю Python, Pascal и Rust, создаю Telegram-ботов и плагины exteraGram.\n\n🌙 Кодим при лунном свете.\n🔗 <a href="https://github.com/NightKaiDEV">Мой GitHub</a>',
        'projects': '🌌 <b>Мои проекты</b>\nВыбери проект:',
        'reviews': '⭐ <b>Отзывы</b>\nВыбери действие:',
        'donate': '💎 <b>Поддержать проекты</b>\n\nСпасибо за поддержку!\n\nКошелёк TON:\n',
        'info': 'ℹ️ <b>Команды</b>\n/start — меню\n/menu — меню\n/about — обо мне\n/projects — проекты\n/reviews — отзывы\n/donate — поддержка',
        'back': '⬅️ В меню', 'write': '✍️ Написать отзыв', 'read': '👀 Читать отзывы',
        'rate': 'Поставь оценку от 1 до 5:', 'send_review': 'Теперь отправь текст отзыва (до 500 символов).',
        'thanks': 'Спасибо за отзыв!', 'empty': 'Пока отзывов нет.', 'language': '🌐 Язык',
        'admin': '🛠 Админ-панель', 'cancel': '❌ Отмена', 'stats': '📊 Статистика',
        'add': '➕ Добавить проект', 'delete': '🗑 Удалить проект', 'users': 'Пользователей',
        'total_projects': 'Проектов', 'total_reviews': 'Отзывов', 'average': 'Средняя оценка'
    },
    'en': {
        'welcome': '🌙 <b>Night Kai Portfolio</b>\n\nWelcome! Explore my projects, profile and reviews.',
        'about': '👋 <b>Hi! I am Matvei — Night Kai.</b>\n\nI study Python, Pascal and Rust and build Telegram bots and exteraGram plugins.\n\n🌙 Coding by moonlight.\n🔗 <a href="https://github.com/NightKaiDEV">My GitHub</a>',
        'projects': '🌌 <b>My projects</b>\nChoose a project:',
        'reviews': '⭐ <b>Reviews</b>\nChoose an action:',
        'donate': '💎 <b>Support my projects</b>\n\nThanks for your support!\n\nTON wallet:\n',
        'info': 'ℹ️ <b>Commands</b>\n/start — menu\n/menu — menu\n/about — about\n/projects — projects\n/reviews — reviews\n/donate — support',
        'back': '⬅️ Menu', 'write': '✍️ Write a review', 'read': '👀 Read reviews',
        'rate': 'Choose a rating from 1 to 5:', 'send_review': 'Send your review (up to 500 characters).',
        'thanks': 'Thanks for your review!', 'empty': 'No reviews yet.', 'language': '🌐 Language',
        'admin': '🛠 Admin panel', 'cancel': '❌ Cancel', 'stats': '📊 Statistics',
        'add': '➕ Add project', 'delete': '🗑 Delete project', 'users': 'Users',
        'total_projects': 'Projects', 'total_reviews': 'Reviews', 'average': 'Average rating'
    }
}

def lang(uid):
    return manager.get_language(uid)

def t(uid, key):
    return TEXT[lang(uid)].get(key, key)

def main_menu(uid):
    m = types.InlineKeyboardMarkup(row_width=2)
    m.add(types.InlineKeyboardButton('👤 About' if lang(uid) == 'en' else '👤 Про меня', callback_data='about'))
    m.add(types.InlineKeyboardButton('📁 Projects' if lang(uid) == 'en' else '📁 Проекты', callback_data='projects'))
    m.add(types.InlineKeyboardButton('⭐ Reviews' if lang(uid) == 'en' else '⭐ Отзывы', callback_data='reviews'))
    m.add(types.InlineKeyboardButton('💎 Donate' if lang(uid) == 'en' else '💎 Поддержать', callback_data='donate'))
    m.add(types.InlineKeyboardButton(t(uid, 'language'), callback_data='language'))
    if uid == ADMIN_ID:
        m.add(types.InlineKeyboardButton(t(uid, 'admin'), callback_data='admin'))
    return m

def back():
    m = types.InlineKeyboardMarkup()
    m.add(types.InlineKeyboardButton('⬅️ Menu', callback_data='menu'))
    return m

def project_menu():
    m = types.InlineKeyboardMarkup()
    for p in manager.get_projects(PORTFOLIO_USER_ID):
        m.add(types.InlineKeyboardButton('🌙 ' + p[2], callback_data=f'project_{p[0]}'))
    m.add(types.InlineKeyboardButton('⬅️ Menu', callback_data='menu'))
    return m

def reviews_menu(uid):
    m = types.InlineKeyboardMarkup()
    m.add(types.InlineKeyboardButton(t(uid, 'write'), callback_data='review_write'))
    m.add(types.InlineKeyboardButton(t(uid, 'read'), callback_data='reviews_list_0'))
    m.add(types.InlineKeyboardButton(t(uid, 'back'), callback_data='menu'))
    return m

def stars(n):
    return '⭐' * n + '☆' * (5 - n)

def section(uid, key):
    if key == 'menu':
        return t(uid, 'welcome'), main_menu(uid)
    if key == 'about':
        return t(uid, 'about'), back()
    if key == 'projects':
        return t(uid, 'projects'), project_menu()
    if key == 'reviews':
        return t(uid, 'reviews'), reviews_menu(uid)
    if key == 'info':
        return t(uid, 'info'), back()
    if key == 'donate':
        wallet = html.escape(TON_WALLET) if TON_WALLET else 'Not configured' if lang(uid) == 'en' else 'Не указан'
        return t(uid, 'donate') + '<code>' + wallet + '</code>', back()
    return t(uid, 'welcome'), main_menu(uid)

def show(call, text, markup):
    try:
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id,
                              reply_markup=markup, parse_mode='HTML', disable_web_page_preview=True)
    except telebot.apihelper.ApiTelegramException:
        pass

def review_page(uid, page):
    total, avg = manager.get_reviews_stats()
    if not total:
        return t(uid, 'empty'), reviews_menu(uid)
    pages = (total + REVIEWS_PER_PAGE - 1) // REVIEWS_PER_PAGE
    page = max(0, min(page, pages - 1))
    body = f'⭐ <b>Reviews / Отзывы</b>\n{avg:.1f}/5 · {total}\n\n'
    for author, rating, review, created in manager.get_reviews(REVIEWS_PER_PAGE, page * REVIEWS_PER_PAGE):
        body += f'<b>{html.escape(author)}</b> · {stars(rating)}\n{html.escape(review)}\n🕒 {created[:10]}\n\n'
    m = types.InlineKeyboardMarkup()
    nav = []
    if page:
        nav.append(types.InlineKeyboardButton('◀️', callback_data=f'reviews_list_{page-1}'))
    nav.append(types.InlineKeyboardButton(f'{page+1}/{pages}', callback_data='noop'))
    if page < pages - 1:
        nav.append(types.InlineKeyboardButton('▶️', callback_data=f'reviews_list_{page+1}'))
    m.row(*nav)
    m.add(types.InlineKeyboardButton(t(uid, 'write'), callback_data='review_write'))
    m.add(types.InlineKeyboardButton(t(uid, 'back'), callback_data='reviews'))
    return body, m

def admin_menu():
    m = types.InlineKeyboardMarkup()
    m.add(types.InlineKeyboardButton('📊 Статистика', callback_data='admin_stats'))
    m.add(types.InlineKeyboardButton('➕ Добавить проект', callback_data='admin_add'))
    m.add(types.InlineKeyboardButton('🗑 Удалить проект', callback_data='admin_delete'))
    m.add(types.InlineKeyboardButton('⬅️ В меню', callback_data='menu'))
    return m

@bot.message_handler(commands=['start', 'menu'])
def start(message):
    manager.register_user(message.from_user.id)
    user_state.pop(message.from_user.id, None)
    bot.send_message(message.chat.id, *section(message.from_user.id, 'menu')[:1],
                     reply_markup=main_menu(message.from_user.id), parse_mode='HTML')

@bot.message_handler(commands=['about'])
def about(message):
    bot.send_message(message.chat.id, *section(message.from_user.id, 'about')[:1], reply_markup=back(), parse_mode='HTML')

@bot.message_handler(commands=['projects'])
def projects(message):
    bot.send_message(message.chat.id, t(message.from_user.id, 'projects'), reply_markup=project_menu(), parse_mode='HTML')

@bot.message_handler(commands=['reviews'])
def reviews(message):
    bot.send_message(message.chat.id, t(message.from_user.id, 'reviews'), reply_markup=reviews_menu(message.from_user.id), parse_mode='HTML')

@bot.message_handler(commands=['donate'])
def donate(message):
    body, markup = section(message.from_user.id, 'donate')
    bot.send_message(message.chat.id, body, reply_markup=markup, parse_mode='HTML')

@bot.message_handler(commands=['info'])
def info(message):
    bot.send_message(message.chat.id, t(message.from_user.id, 'info'), reply_markup=back(), parse_mode='HTML')

@bot.message_handler(commands=['admin'])
def admin(message):
    if message.from_user.id != ADMIN_ID:
        return
    bot.send_message(message.chat.id, '🛠 <b>Night Kai Admin</b>', reply_markup=admin_menu(), parse_mode='HTML')

@bot.message_handler(content_types=['text'], func=lambda m: m.from_user.id in user_state)
def text_input(message):
    uid = message.from_user.id
    state = user_state.get(uid, {})
    value = message.text.strip()
    if state.get('step') == 'review':
        if not value or len(value) > MAX_REVIEW_LEN:
            bot.reply_to(message, 'Текст должен быть от 1 до 500 символов.')
            return
        manager.add_review(uid, message.from_user.username and '@' + message.from_user.username or message.from_user.first_name or 'Anonymous',
                           state['rating'], value)
        user_state.pop(uid, None)
        bot.reply_to(message, t(uid, 'thanks'))
    elif state.get('step') == 'project_name':
        state['name'] = value
        state['step'] = 'project_description'
        bot.reply_to(message, 'Отправь описание проекта:')
    elif state.get('step') == 'project_description':
        state['description'] = value
        state['step'] = 'project_url'
        bot.reply_to(message, 'Отправь GitHub URL или - если ссылки нет:')
    elif state.get('step') == 'project_url':
        url = '' if value == '-' else value
        manager.add_project(PORTFOLIO_USER_ID, state['name'], state['description'], url)
        user_state.pop(uid, None)
        bot.reply_to(message, '✅ Проект добавлен.')

@bot.message_handler(func=lambda m: True)
def unknown(message):
    if message.text and not message.text.startswith('/'):
        bot.reply_to(message, 'Напиши /menu, чтобы открыть портфолио.')

@bot.callback_query_handler(func=lambda c: True)
def callbacks(call):
    uid, data = call.from_user.id, call.data
    bot.answer_callback_query(call.id)
    if data == 'noop':
        return
    if data in ('menu', 'about', 'projects', 'reviews', 'donate', 'info'):
        user_state.pop(uid, None)
        body, markup = section(uid, data)
        show(call, body, markup)
    elif data == 'language':
        m = types.InlineKeyboardMarkup()
        m.row(types.InlineKeyboardButton('🇷🇺 Русский', callback_data='lang_ru'),
              types.InlineKeyboardButton('🇬🇧 English', callback_data='lang_en'))
        m.add(types.InlineKeyboardButton('⬅️ Menu', callback_data='menu'))
        show(call, '🌐 Choose language / Выбери язык', m)
    elif data in ('lang_ru', 'lang_en'):
        manager.set_language(uid, data[-2:])
        show(call, t(uid, 'welcome'), main_menu(uid))
    elif data == 'review_write':
        m = types.InlineKeyboardMarkup(row_width=5)
        m.add(*[types.InlineKeyboardButton(f'{i}⭐', callback_data=f'rate_{i}') for i in range(1, 6)])
        m.add(types.InlineKeyboardButton(t(uid, 'cancel'), callback_data='reviews'))
        show(call, t(uid, 'rate'), m)
    elif data.startswith('rate_'):
        user_state[uid] = {'step': 'review', 'rating': int(data.split('_')[1])}
        show(call, t(uid, 'send_review'), back())
    elif data.startswith('reviews_list_'):
        show(call, *review_page(uid, int(data.rsplit('_', 1)[1])))
    elif data.startswith('project_'):
        pid = int(data.split('_')[1])
        p = next((x for x in manager.get_projects(PORTFOLIO_USER_ID) if x[0] == pid), None)
        if p:
            name, desc, url, status = manager.get_project_info(PORTFOLIO_USER_ID, p[2])[0]
            body = f'🌙 <b>{html.escape(name)}</b>\n━━━━━━━━━━━━━━\n📝 {html.escape(desc or "")}\n\n📌 {html.escape(status or "")}\n🛠 {html.escape(manager.get_project_skills(name) or "Python")}'
            m = types.InlineKeyboardMarkup()
            if url:
                m.add(types.InlineKeyboardButton('🔗 GitHub', url=url))
            m.add(types.InlineKeyboardButton('⬅️ Projects', callback_data='projects'))
            show(call, body, m)
    elif data == 'admin':
        if uid == ADMIN_ID:
            show(call, '🛠 <b>Night Kai Admin</b>', admin_menu())
    elif data == 'admin_stats':
        if uid != ADMIN_ID:
            return
        users, projects_count, reviews_count, avg = manager.get_stats()
        body = f'📊 <b>Статистика</b>\n\n👥 Пользователей с настройками: {users}\n📁 Проектов: {projects_count}\n⭐ Отзывов: {reviews_count}\n🌟 Средняя оценка: {avg:.1f}/5'
        show(call, body, admin_menu())
    elif data == 'admin_add':
        if uid != ADMIN_ID:
            return
        user_state[uid] = {'step': 'project_name'}
        show(call, 'Отправь название проекта:', back())
    elif data == 'admin_delete':
        if uid != ADMIN_ID:
            return
        m = types.InlineKeyboardMarkup()
        for p in manager.get_projects(PORTFOLIO_USER_ID):
            m.add(types.InlineKeyboardButton('🗑 ' + p[2], callback_data=f'admin_del_{p[0]}'))
        m.add(types.InlineKeyboardButton('⬅️ Админ-панель', callback_data='admin'))
        show(call, 'Выбери проект для удаления:', m)
    elif data.startswith('admin_del_'):
        if uid != ADMIN_ID:
            return
        manager.delete_project(PORTFOLIO_USER_ID, int(data.rsplit('_', 1)[1]))
        show(call, '✅ Проект удалён.', admin_menu())

if __name__ == '__main__':
    manager.create_tables()
    manager.default_insert()
    manager.import_my_projects(PORTFOLIO_USER_ID)
    print('Night Kai Portfolio started')
    bot.infinity_polling(skip_pending=True)
