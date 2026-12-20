import sqlite3
from config import DATABASE

skills = [('Python',), ('SQL',), ('API',), ('Telegram',), ('Flask',), ('HTML',)]
statuses = [('На этапе проектирования',), ('В процессе разработки',), ('Разработан. Готов к использованию.',), ('Обновлен',), ('Завершен. Не поддерживается',)]

GITHUB = 'https://github.com/NightKaiDEV/'
MY_PROJECTS = [
    {'name': 'M1L4 Pokemon', 'url': GITHUB + 'M1L4-pokemon', 'description': 'Telegram-бот с покемонами: создание, кормление, тренировка и бои через PokeAPI.', 'status': statuses[2][0], 'skills': ['Python', 'API', 'Telegram']},
    {'name': 'DayPlan', 'url': GITHUB + 'dayplan', 'description': 'Telegram-бот расписания: занятия по дням недели, SQLite и inline-кнопки.', 'status': statuses[2][0], 'skills': ['Python', 'SQL', 'Telegram']},
    {'name': 'ClimateHero', 'url': GITHUB + 'kodland_lats_project', 'description': 'Сайт о глобальном потеплении с регистрацией, входом и персональными советами на Flask.', 'status': statuses[2][0], 'skills': ['Python', 'SQL', 'Flask', 'HTML']},
    {'name': 'Speak Game', 'url': GITHUB + 'speak-game', 'description': 'Игра на произношение английских слов с распознаванием речи, переводом и уровнями сложности.', 'status': statuses[2][0], 'skills': ['Python', 'API']},
    {'name': 'Chat Manager Bot', 'url': GITHUB + '3leessonkodland', 'description': 'Telegram-бот для управления чатом: антиспам, бан и приветствие новых участников.', 'status': statuses[2][0], 'skills': ['Python', 'Telegram']},
    {'name': 'Kodland Bot', 'url': GITHUB + 'kodland-project', 'description': 'Учебный Telegram-бот с командами, ответами на фото и викториной.', 'status': statuses[2][0], 'skills': ['Python', 'Telegram']},
    {'name': 'SQLite Starter', 'url': GITHUB + 'SQlite-starting-teach', 'description': 'Учебный проект по SQLite: создание таблиц, добавление, выборка и сортировка данных.', 'status': statuses[4][0], 'skills': ['Python', 'SQL']},
]

class DB_Manager:
    def __init__(self, database):
        self.database = database

    def connect(self):
        return sqlite3.connect(self.database)

    def create_tables(self):
        with self.connect() as conn:
            conn.execute('CREATE TABLE IF NOT EXISTS status (status_id INTEGER PRIMARY KEY, status_name TEXT UNIQUE)')
            conn.execute('CREATE TABLE IF NOT EXISTS skills (skill_id INTEGER PRIMARY KEY, skill_name TEXT UNIQUE)')
            conn.execute('''CREATE TABLE IF NOT EXISTS projects (
                project_id INTEGER PRIMARY KEY, user_id INTEGER, project_name TEXT NOT NULL,
                description TEXT, url TEXT, status_id INTEGER)''')
            conn.execute('''CREATE TABLE IF NOT EXISTS project_skills (
                project_id INTEGER, skill_id INTEGER, UNIQUE(project_id, skill_id))''')
            conn.execute('''CREATE TABLE IF NOT EXISTS reviews (
                review_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                author TEXT, rating INTEGER, review_text TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')
            conn.execute('CREATE TABLE IF NOT EXISTS user_settings (user_id INTEGER PRIMARY KEY, language TEXT DEFAULT "ru")')
            conn.execute('CREATE TABLE IF NOT EXISTS bot_users (user_id INTEGER PRIMARY KEY, first_seen TEXT DEFAULT CURRENT_TIMESTAMP)')

    def default_insert(self):
        with self.connect() as conn:
            conn.executemany('INSERT OR IGNORE INTO skills(skill_name) VALUES(?)', skills)
            conn.executemany('INSERT OR IGNORE INTO status(status_name) VALUES(?)', statuses)

    def import_my_projects(self, user_id):
        for p in MY_PROJECTS:
            if self.get_project_id(p['name'], user_id, safe=True):
                continue
            status_id = self.get_status_id(p['status'])
            with self.connect() as conn:
                cur = conn.execute('INSERT INTO projects(user_id,project_name,description,url,status_id) VALUES(?,?,?,?,?)',
                                   (user_id, p['name'], p['description'], p['url'], status_id))
                pid = cur.lastrowid
                for skill in p['skills']:
                    sid = conn.execute('SELECT skill_id FROM skills WHERE skill_name=?', (skill,)).fetchone()
                    if sid:
                        conn.execute('INSERT OR IGNORE INTO project_skills VALUES(?,?)', (pid, sid[0]))

    def get_status_id(self, name):
        with self.connect() as conn:
            row = conn.execute('SELECT status_id FROM status WHERE status_name=?', (name,)).fetchone()
            return row[0] if row else None

    def get_projects(self, user_id):
        with self.connect() as conn:
            return conn.execute('SELECT project_id,user_id,project_name,description,url,status_id FROM projects WHERE user_id=? ORDER BY project_id', (user_id,)).fetchall()

    def get_project_id(self, name, user_id, safe=False):
        with self.connect() as conn:
            row = conn.execute('SELECT project_id FROM projects WHERE project_name=? AND user_id=?', (name, user_id)).fetchone()
            return row[0] if row else (None if safe else None)

    def get_project_info(self, user_id, name):
        with self.connect() as conn:
            return conn.execute('''SELECT p.project_name,p.description,p.url,s.status_name
                FROM projects p LEFT JOIN status s ON s.status_id=p.status_id
                WHERE p.user_id=? AND p.project_name=?''', (user_id, name)).fetchall()

    def get_project_skills(self, name):
        with self.connect() as conn:
            rows = conn.execute('''SELECT s.skill_name FROM projects p
                JOIN project_skills ps ON ps.project_id=p.project_id
                JOIN skills s ON s.skill_id=ps.skill_id WHERE p.project_name=?''', (name,)).fetchall()
            return ', '.join(x[0] for x in rows)

    def add_project(self, user_id, name, description, url):
        status_id = self.get_status_id(statuses[1][0])
        with self.connect() as conn:
            cur = conn.execute('INSERT INTO projects(user_id,project_name,description,url,status_id) VALUES(?,?,?,?,?)',
                               (user_id, name, description, url, status_id))
            return cur.lastrowid

    def delete_project(self, user_id, project_id):
        with self.connect() as conn:
            conn.execute('DELETE FROM project_skills WHERE project_id=?', (project_id,))
            conn.execute('DELETE FROM projects WHERE user_id=? AND project_id=?', (user_id, project_id))

    def add_review(self, user_id, author, rating, review_text):
        with self.connect() as conn:
            conn.execute('INSERT INTO reviews(user_id,author,rating,review_text) VALUES(?,?,?,?)',
                         (user_id, author, rating, review_text))

    def get_reviews_stats(self):
        with self.connect() as conn:
            row = conn.execute('SELECT COUNT(*), COALESCE(AVG(rating),0) FROM reviews').fetchone()
            return row[0], row[1]

    def get_reviews(self, limit, offset):
        with self.connect() as conn:
            return conn.execute('SELECT author,rating,review_text,created_at FROM reviews ORDER BY review_id DESC LIMIT ? OFFSET ?',
                                (limit, offset)).fetchall()

    def register_user(self, user_id):
        with self.connect() as conn:
            conn.execute('INSERT OR IGNORE INTO bot_users(user_id) VALUES(?)', (user_id,))

    def get_language(self, user_id):
        with self.connect() as conn:
            row = conn.execute('SELECT language FROM user_settings WHERE user_id=?', (user_id,)).fetchone()
            return row[0] if row else 'ru'

    def set_language(self, user_id, language):
        with self.connect() as conn:
            conn.execute('INSERT INTO user_settings(user_id,language) VALUES(?,?) ON CONFLICT(user_id) DO UPDATE SET language=excluded.language',
                         (user_id, language))

    def get_stats(self):
        with self.connect() as conn:
            users = conn.execute('SELECT COUNT(*) FROM bot_users').fetchone()[0]
            projects = conn.execute('SELECT COUNT(*) FROM projects WHERE user_id=1').fetchone()[0]
            reviews, avg = conn.execute('SELECT COUNT(*),COALESCE(AVG(rating),0) FROM reviews').fetchone()
            return users, projects, reviews, avg

if __name__ == '__main__':
    manager = DB_Manager(DATABASE)
    manager.create_tables()
    manager.default_insert()
    manager.import_my_projects(1)
