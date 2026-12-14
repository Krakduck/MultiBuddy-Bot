import aiosqlite
import logging
import os
logging.basicConfig( level=logging.INFO, format="%(asctime)s - %(levelname)s - %(name)s - %(message)s")

class UserDatabase:
    def __init__(self):
        # Определяем путь к БД
        try:
            self.db_path = '/data/bot_users.db'  # amvera
        except:
            self.db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bot_users.db') #bothost
        #self.db_path = 'bot_users.db'       #пк
        self.connection = None  # Здесь будем хранить наше единое соединение

    async def connect(self):
        if self.connection is None:
            self.connection = aiosqlite.connect(self.db_path)
            # Активируем соединение
            await self.connection.__aenter__()
            # Чтобы строки из expenses возвращались как словари (как у тебя и было)
            self.connection.row_factory = aiosqlite.Row
            logging.info("Успешное подключение к базе данных!")

    async def close(self):
        if self.connection:
            await self.connection.__aexit__(None, None, None)
            self.connection = None
            logging.info("Соединение с базой данных закрыто.")

    async def create_table(self):
        async with aiosqlite.connect(self.db_path) as connection:
            async with connection.cursor() as cursor:
                await cursor.execute('''
                                    CREATE TABLE IF NOT EXISTS users ( 
                                        telegram_id INTEGER PRIMARY KEY,
                                        is_admin BOOLEAN NOT NULL,
                                        username TEXT NOT NULL,
                                        auto_answer TEXT,
                                        credits INTEGER NOT NULL
                                    )
                                ''')
                await cursor.execute('''
                                    CREATE TABLE IF NOT EXISTS citations (
                                        telegram_id INTEGER ,
                                        text TEXT NOT NULL
                                    ) ''')
                await cursor.execute('''
                                    CREATE TABLE IF NOT EXISTS events (
                                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                                        streak INTEGER NOT NULL,
                                        text TEXT NOT NULL,
                                        counter_type TEXT NOT NULL
                                    ) ''')
                await cursor.execute('''
                                    CREATE TABLE IF NOT EXISTS context (
                                        chat_id INTEGER NOT NULL,
                                        telegram_id INTEGER NOT NULL,
                                        text TEXT NOT NULL
                                    ) ''')
                await connection.commit()

    async def add_user(self, telegram_id, is_admin, username,auto_answer,credits ):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                     await cursor.execute(
                         'INSERT INTO users (telegram_id, is_admin, username,auto_answer, credits) VALUES (?, ?, ?,?,?)',
                         (telegram_id, is_admin, username,auto_answer,credits)
                     )
                     await connection.commit()
            return True
        except Exception as e:
            logging.info(f"Ошибка добавления: {e}")
            return False

    async def get_user(self, telegram_id):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute(
                        'SELECT * FROM users WHERE telegram_id = ?',
                        (telegram_id,)
                    )
                    result =await cursor.fetchone()

            if result:
                logging.info(f"RESULT ИЗ БАЗЫ: {result}")
                return {
                    'telegram_id': result[0],
                    'is_admin': result[1],
                    'username': result[2],
                    'auto_answer':result[3],#на выходе словарь будет
                    'credits':result[4]
                }
            return None
        except Exception as e:
            logging.info(f"Ошибка поиска: {e}")
            return None

    async def get_user_by_username(self, username):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute(
                        'SELECT telegram_id FROM users WHERE username = ?',
                        (username,)
                    )
                    result =await cursor.fetchone()
                    logging.info(f"USERNAME: {username!r}")
                    logging.info(f"SQL RESULT: {result!r}")

            if result:
                logging.info(f"RESULT ИЗ БАЗЫ: {result[0]}")
                return result[0]
            logging.info("Пользователь не найден")
            return None
        except Exception as e:
            logging.info(f"Ошибка поиска: {e}")
            return None

    async def get_all_users_id(self):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute("SELECT telegram_id FROM users")
                    data = await cursor.fetchall()

            return [row[0] for row in data]
        except Exception as e:
            logging.info(f"Ошибка при получении статистики: {e}")
            return []

    async def update_user_param(self, telegram_id, column_name, new_value):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    query = f"UPDATE users SET {column_name} = ? WHERE telegram_id = ?"
                    await cursor.execute(query, (new_value, telegram_id))
                    await connection.commit()

            return True
        except Exception as e:
            logging.info(f"Ошибка при обновлении {column_name}: {e}")
            return False

    async def delete_user(self, telegram_id):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    query = f"DELETE FROM users WHERE telegram_id = ?"
                    await cursor.execute(query, (telegram_id,))
                    await connection.commit()

            return True
        except Exception as e:
            logging.info(f"ошибка {telegram_id}: {e}")
            return False

    async def delete_all_users(self):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    query = f"DELETE FROM users"
                    await cursor.execute(query)
                    await connection.commit()

            return True
        except Exception as e:
            logging.info(f"ошибка:{e}")
            return False

    async def save_citation(self,telegram_id,text):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute(
                        'INSERT INTO citations (telegram_id, text) VALUES (?, ?)',
                        (telegram_id,text)
                    )
                    await connection.commit()
            return True
        except Exception as e:
            logging.info(f"{e}")
            return False

    async def get_citation(self, telegram_id):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute(
                        'SELECT text FROM citations WHERE telegram_id = ?',  # Просим только текст, id мы и так знаем
                        (telegram_id,)
                    )
                    # fetchall() забирает ВСЕ строки из базы для этого юзера
                    rows = await cursor.fetchall()

            if rows:
                logging.info(f"RESULT ИЗ БАЗЫ: {rows}")

                # rows — это список кортежей вида [("Цитата 1",), ("Цитата 2",)].
                # Делаем из него красивый плоский список строк:
                citations_list = [row[0] for row in rows]

                return citations_list

            return None
        except Exception as e:
            logging.error(f"Ошибка поиска: {e}")  # Для ошибок лучше использовать logging.error
            return None

    async def delete_citation(self):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    query = f"DELETE * FROM citations"
                    await cursor.fetchall()
                    await connection.commit()

            return True
        except Exception as e:
            logging.info(f"ошибка: {e}")
            return False

    async def get_all_citation(self):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute("SELECT * FROM citations")
                    data = await cursor.fetchall() #Метод cursor.fetchall() возвращает данные в виде списка кортежей

            return data
        except Exception as e:
            logging.info(f"Ошибка при получении статистики: {e}")
            return []

    async def add_event(self,streak,text,counter_type):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                     await cursor.execute(
                         'INSERT INTO events (streak,text,counter_type) VALUES (?, ?, ?)',
                         (streak,text,counter_type)
                     )
                     await connection.commit()
                     # Получаем ID только что созданной строки!
                     generated_id = cursor.lastrowid
                     return generated_id
        except Exception as e:
            logging.info(f"Ошибка добавления: {e}")
            return False

    async def get_all_event(self):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute("SELECT * FROM events")
                    data = await cursor.fetchall() #в виде списка кортежей

            return data
        except Exception as e:
            logging.info(f"Ошибка при получении статистики: {e}")
            return []

    async def delete_event(self, id):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    query = f"DELETE FROM events WHERE id = ?"
                    await cursor.execute(query, (id,))
                    await connection.commit()

            return True
        except Exception as e:
            logging.info(f"ошибка {id}: {e}")
            return False

    async def event_continue_streak(self, event_id, value_to_add = 1):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute(
                        "UPDATE events SET streak = streak + ? WHERE id = ?",
                        (value_to_add, event_id)
                    )
                    await connection.commit()
            return True
        except Exception as e:
            logging.info(f"{event_id}: {e}")
            return False

    async def add_context(self,chat_id,telegram_id,text):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute(
                        'INSERT INTO events (chat_id,telegram_id,text) VALUES (?, ?,?)',
                        (telegram_id,text)
                    )
                    await connection.commit()
            return True

        except Exception as e:
            logging.info(f"Ошибка добавления: {e}")
            return False

    async def get_context(self,chat_id):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute(
                        'SELECT * FROM context WHERE chat_id = ?',
                        ()
                    )
                    result =await cursor.fetchall()

            if result:
                logging.info(f"RESULT ИЗ БАЗЫ: {result}")
                return [
                    {
                        'chat_id': row[0],
                        'telegram_id': row[1],
                        'text': row[2]
                    }
                    for row in result
                ]
            return None
        except Exception as e:
            logging.info(f"Ошибка поиска: {e}")
            return None

    async def delete_context(self,chat_id):
        try:
            async with aiosqlite.connect(self.db_path) as connection:
                async with connection.cursor() as cursor:
                    query = f"DELETE FROM context WHERE chat_id = ?"
                    await cursor.execute(query)
                    await connection.commit()

            return True
        except Exception as e:
            logging.info(f"ошибка:{e}")
            return False