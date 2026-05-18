import sqlite3
from datetime import datetime, timedelta
import random
import string

class Database:
    def __init__(self):
        self.conn = sqlite3.connect('restaurant.db', check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_tables()
    
    def create_tables(self):
        # Таблица пользователей
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone TEXT UNIQUE,
                password TEXT,
                name TEXT,
                position TEXT,
                hourly_rate REAL,
                is_active BOOLEAN DEFAULT 1,
                first_login BOOLEAN DEFAULT 1
            )
        ''')
        
        # Таблица смен
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS shifts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                date TEXT,
                start_time TEXT,
                end_time TEXT,
                status TEXT DEFAULT 'scheduled',
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Таблица запросов на замену
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS shift_exchanges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                from_user_id INTEGER,
                to_user_id INTEGER,
                shift_id INTEGER,
                status TEXT DEFAULT 'pending',
                FOREIGN KEY (from_user_id) REFERENCES users (id),
                FOREIGN KEY (to_user_id) REFERENCES users (id),
                FOREIGN KEY (shift_id) REFERENCES shifts (id)
            )
        ''')
        
        # Таблица броней
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guest_name TEXT,
                guest_phone TEXT,
                guests_count INTEGER,
                reservation_time TEXT,
                table_number INTEGER,
                status TEXT DEFAULT 'active'
            )
        ''')
        
        # Таблица заявок на продукты
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS supply_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT,
                quantity REAL,
                unit TEXT,
                requested_by INTEGER,
                status TEXT DEFAULT 'pending',
                created_at TEXT
            )
        ''')
        
        # Таблица больничных
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sick_leaves (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                start_date TEXT,
                end_date TEXT,
                document_path TEXT,
                status TEXT DEFAULT 'pending',
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Таблица аттестаций
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS certifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                department TEXT,
                answers TEXT,
                score INTEGER,
                status TEXT DEFAULT 'pending',
                checked_by INTEGER,
                checked_at TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Таблица сообщений
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_type TEXT,
                sender_id INTEGER,
                receiver_id INTEGER,
                message TEXT,
                timestamp TEXT,
                is_read BOOLEAN DEFAULT 0
            )
        ''')
        
        # Таблица рабочих дней
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS work_days (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                is_active BOOLEAN DEFAULT 0,
                started_by INTEGER
            )
        ''')
        
        # Таблица акций
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS promotions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                description TEXT,
                valid_until TEXT,
                type TEXT,
                created_by INTEGER,
                created_at TEXT
            )
        ''')
        
        self.conn.commit()
        self.init_test_data()
    
    def init_test_data(self):
        # Проверяем, есть ли тестовые пользователи
        self.cursor.execute("SELECT * FROM users WHERE phone = '89503236641'")
        if not self.cursor.fetchone():
            # Создаём тестовых пользователей всех категорий
            test_users = [
                ('89503236641', 'admin', 'Иван Петров', 'управляющий', 0),
                ('89503236642', 'pass123', 'Анна Сидорова', 'директор', 0),
                ('89503236643', 'pass123', 'Михаил Иванов', 'су шеф', 310),
                ('89503236644', 'pass123', 'Елена Смирнова', 'менеджер', 0),
                ('89503236645', 'pass123', 'Дмитрий Козлов', 'бар менеджер', 0),
                ('89503236646', 'pass123', 'Ольга Новикова', 'повар', 310),
                ('89503236647', 'pass123', 'Алексей Морозов', 'бармен', 310),
                ('89503236648', 'pass123', 'Марина Волкова', 'хостес', 2500),
                ('89503236649', 'pass123', 'Сергей Ветров', 'официант', 80),
                ('89503236650', 'pass123', 'Наталья Лебедева', 'официант', 80),
            ]
            
            for phone, pwd, name, pos, rate in test_users:
                self.cursor.execute('''
                    INSERT INTO users (phone, password, name, position, hourly_rate, first_login)
                    VALUES (?, ?, ?, ?, ?, 0)
                ''', (phone, pwd, name, pos, rate))
            
            # Создаём тестовые смены на неделю
            today = datetime.now()
            for user_id in range(1, 11):
                for day in range(7):
                    date = (today + timedelta(days=day)).strftime('%Y-%m-%d')
                    self.cursor.execute('''
                        INSERT INTO shifts (user_id, date, start_time, end_time)
                        VALUES (?, ?, '10:00', '19:00')
                    ''', (user_id, date))
            
            # Тестовые акции
            test_promotions = [
                ('Счастливые часы', 'Скидка 20% на коктейли с 18:00 до 20:00', '2025-12-31', 'bar', 4),
                ('Комбо-обед', 'Суп + второе + сок за 399₽', '2025-12-31', 'kitchen', 4),
                ('День рождения', 'Десерт в подарок имениннику', '2025-12-31', 'general', 4),
            ]
            
            for title, desc, valid, typ, creator in test_promotions:
                self.cursor.execute('''
                    INSERT INTO promotions (title, description, valid_until, type, created_by, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (title, desc, valid, typ, creator, datetime.now().strftime('%Y-%m-%d')))
            
            self.conn.commit()
    
    def get_user(self, phone, password):
        self.cursor.execute("SELECT * FROM users WHERE phone = ? AND password = ?", (phone, password))
        return self.cursor.fetchone()
    
    def update_password(self, user_id, new_password):
        self.cursor.execute("UPDATE users SET password = ?, first_login = 0 WHERE id = ?", (new_password, user_id))
        self.conn.commit()
    
    def get_shifts(self, user_id, week_offset=0):
        today = datetime.now()
        start_date = today + timedelta(days=7*week_offset - today.weekday())
        end_date = start_date + timedelta(days=6)
        
        self.cursor.execute('''
            SELECT * FROM shifts 
            WHERE user_id = ? AND date BETWEEN ? AND ?
            ORDER BY date
        ''', (user_id, start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
        return self.cursor.fetchall()
    
    def get_all_shifts(self, date):
        self.cursor.execute('''
            SELECT s.*, u.name, u.position FROM shifts s
            JOIN users u ON s.user_id = u.id
            WHERE s.date = ?
        ''', (date,))
        return self.cursor.fetchall()
    
    def create_shift_exchange(self, from_user, to_user, shift_id):
        self.cursor.execute('''
            INSERT INTO shift_exchanges (from_user_id, to_user_id, shift_id, status)
            VALUES (?, ?, ?, 'pending')
        ''', (from_user, to_user, shift_id))
        self.conn.commit()
        return True
    
    def approve_shift_exchange(self, exchange_id):
        self.cursor.execute("SELECT * FROM shift_exchanges WHERE id = ?", (exchange_id,))
        exchange = self.cursor.fetchone()
        if exchange:
            # Меняем владельца смены
            self.cursor.execute("UPDATE shifts SET user_id = ? WHERE id = ?", (exchange[2], exchange[3]))
            self.cursor.execute("UPDATE shift_exchanges SET status = 'approved' WHERE id = ?", (exchange_id,))
            self.conn.commit()
            return True
        return False
    
    def get_messages(self, chat_type, user_id=None):
        if chat_type == 'kitchen':
            self.cursor.execute('''
                SELECT m.*, u.name FROM messages m
                JOIN users u ON m.sender_id = u.id
                WHERE m.chat_type = 'kitchen'
                ORDER BY m.timestamp DESC LIMIT 100
            ''')
        elif chat_type == 'bar':
            self.cursor.execute('''
                SELECT m.*, u.name FROM messages m
                JOIN users u ON m.sender_id = u.id
                WHERE m.chat_type = 'bar'
                ORDER BY m.timestamp DESC LIMIT 100
            ''')
        elif chat_type == 'waiter':
            self.cursor.execute('''
                SELECT m.*, u.name FROM messages m
                JOIN users u ON m.sender_id = u.id
                WHERE m.chat_type = 'waiter'
                ORDER BY m.timestamp DESC LIMIT 100
            ''')
        else:
            self.cursor.execute('''
                SELECT m.*, u.name FROM messages m
                JOIN users u ON m.sender_id = u.id
                WHERE m.chat_type = 'general' OR m.receiver_id = ? OR m.sender_id = ?
                ORDER BY m.timestamp DESC LIMIT 100
            ''', (user_id, user_id))
        return self.cursor.fetchall()
    
    def send_message(self, chat_type, sender_id, receiver_id, message):
        self.cursor.execute('''
            INSERT INTO messages (chat_type, sender_id, receiver_id, message, timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (chat_type, sender_id, receiver_id, message, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        self.conn.commit()
    
    def create_reservation(self, name, phone, guests, time, table):
        self.cursor.execute('''
            INSERT INTO reservations (guest_name, guest_phone, guests_count, reservation_time, table_number)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, phone, guests, time, table))
        self.conn.commit()
    
    def get_available_tables(self, time, guests_count):
        # ИИ-логика: проверяем занятость столов и вместимость
        self.cursor.execute('''
            SELECT table_number FROM reservations 
            WHERE reservation_time = ? AND status = 'active'
        ''', (time,))
        occupied = [r[0] for r in self.cursor.fetchall()]
        
        # Карта столов: номер -> вместимость
        table_capacity = {1:2, 2:2, 3:4, 4:4, 5:4, 6:6, 7:6, 8:8, 9:8, 10:10, 11:2, 12:4, 13:4, 14:6, 15:6}
        all_tables = list(table_capacity.keys())
        
        # Рекомендуем столы, которые вмещают гостей и свободны
        available = [t for t in all_tables if t not in occupied and table_capacity[t] >= guests_count]
        return available[:5]  # возвращаем до 5 вариантов
    
    def get_all_reservations(self, date):
        self.cursor.execute('''
            SELECT * FROM reservations WHERE reservation_time LIKE ? AND status = 'active'
        ''', (f"{date}%",))
        return self.cursor.fetchall()
    
    def create_supply_request(self, product, quantity, unit, requested_by):
        self.cursor.execute('''
            INSERT INTO supply_requests (product_name, quantity, unit, requested_by, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (product, quantity, unit, requested_by, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        self.conn.commit()
    
    def get_supply_requests(self):
        self.cursor.execute('''
            SELECT sr.*, u.name FROM supply_requests sr
            JOIN users u ON sr.requested_by = u.id
            WHERE sr.status = 'pending'
            ORDER BY sr.created_at DESC
        ''')
        return self.cursor.fetchall()
    
    def approve_supply_request(self, request_id):
        self.cursor.execute("UPDATE supply_requests SET status = 'approved' WHERE id = ?", (request_id,))
        self.conn.commit()
    
    def create_sick_leave(self, user_id, start, end, doc_path):
        self.cursor.execute('''
            INSERT INTO sick_leaves (user_id, start_date, end_date, document_path, status)
            VALUES (?, ?, ?, ?, 'pending')
        ''', (user_id, start, end, doc_path))
        self.conn.commit()
    
    def get_pending_sick_leaves(self):
        self.cursor.execute('''
            SELECT sl.*, u.name, u.position FROM sick_leaves sl
            JOIN users u ON sl.user_id = u.id
            WHERE sl.status = 'pending'
        ''')
        return self.cursor.fetchall()
    
    def approve_sick_leave(self, leave_id, approved):
        status = 'approved' if approved else 'rejected'
        self.cursor.execute("UPDATE sick_leaves SET status = ? WHERE id = ?", (status, leave_id))
        self.conn.commit()
    
    def get_pending_certifications(self, department):
        self.cursor.execute('''
            SELECT c.*, u.name, u.position FROM certifications c
            JOIN users u ON c.user_id = u.id
            WHERE c.department = ? AND c.status = 'pending'
        ''', (department,))
        return self.cursor.fetchall()
    
    def create_certification(self, user_id, department, answers):
        self.cursor.execute('''
            INSERT INTO certifications (user_id, department, answers, status)
            VALUES (?, ?, ?, 'pending')
        ''', (user_id, department, answers))
        self.conn.commit()
    
    def approve_certification(self, cert_id, score, checked_by, passed):
        status = 'passed' if passed else 'failed'
        self.cursor.execute('''
            UPDATE certifications 
            SET status = ?, score = ?, checked_by = ?, checked_at = ?
            WHERE id = ?
        ''', (status, score, checked_by, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), cert_id))
        self.conn.commit()
    
    def get_work_day_status(self, date):
        self.cursor.execute("SELECT is_active FROM work_days WHERE date = ?", (date,))
        result = self.cursor.fetchone()
        return result[0] if result else False
    
    def set_work_day_status(self, date, is_active, started_by=None):
        self.cursor.execute("DELETE FROM work_days WHERE date = ?", (date,))
        self.cursor.execute("INSERT INTO work_days (date, is_active, started_by) VALUES (?, ?, ?)", 
                           (date, is_active, started_by))
        self.conn.commit()
    
    def get_promotions(self, promo_type=None):
        if promo_type:
            self.cursor.execute('''
                SELECT * FROM promotions WHERE type = ? OR type = 'general'
                ORDER BY created_at DESC
            ''', (promo_type,))
        else:
            self.cursor.execute('''
                SELECT * FROM promotions ORDER BY created_at DESC
            ''')
        return self.cursor.fetchall()
    
    def add_promotion(self, title, description, valid_until, promo_type, created_by):
        self.cursor.execute('''
            INSERT INTO promotions (title, description, valid_until, type, created_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, description, valid_until, promo_type, created_by, datetime.now().strftime('%Y-%m-%d')))
        self.conn.commit()
    
    def get_all_users_by_position(self, position):
        self.cursor.execute("SELECT id, name, phone FROM users WHERE position = ?", (position,))
        return self.cursor.fetchall()
