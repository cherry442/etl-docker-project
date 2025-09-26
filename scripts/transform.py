import os, psycopg2, logging
from psycopg2 import extras

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_NAME = os.getenv('DB_NAME', 'etl_db')
DB_USER = os.getenv('DB_USER', 'etl_user')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'etl_password')

def get_db_connection():
    logging.info("Попытка установить соединение с базой данных.")
    conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASSWORD)
    logging.info("Соединение с БД успешно установлено.")
    return conn
def transform_and_load_data(conn):
    cursor = conn.cursor()
    try:
        transform_load_query = """
        INSERT INTO top_users_by_posts (user_id, post_count, calculated_at)
        SELECT
              user_id
            , COUNT(post_id) as post_count
            , NOW() as calculated_at
        FROM  raw_users_by_posts
        GROUP BY user_id
        ORDER BY post_count DESC
        ON CONFLICT (user_id) DO UPDATE SET
              post_count = EXCLUDED.post_count
              , calculated_at = NOW(); """
        cursor.execute(transform_load_query)
        conn.commit()
        logging.info(f"Витрина top_users_by_posts успешно обновлена. Обработано {cursor.rowcount} уникальных пользователей.")
    except Exception as e:
        conn.rollback()
        logging.error(f"Ошибка при трансформации и загрузке данных в top_users_by_posts: {e}")
        raise
    finally:
        cursor.close()

def main_transform():
    logging.info("--- Запуск скрипта transform.py ---")
    conn = None
    try:
        conn = get_db_connection()
        transform_and_load_data(conn)
    except Exception as e:
        logging.critical(f"Критическая ошибка в transform.py: {e}", exc_info=True)
        exit(1)
    finally:
        if conn:
            conn.close()
            logging.info("Соединение с БД закрыто.")
    logging.info("--- Завершение скрипта transform.py ---")
    exit(0)

if __name__ == "__main__":
    main_transform()