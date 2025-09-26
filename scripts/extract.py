import os, requests, psycopg2, time, logging
from psycopg2 import extras
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_NAME = os.getenv('DB_NAME', 'etl_db')
DB_USER = os.getenv('DB_USER', 'etl_user')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'etl_password')
API_URL = os.getenv('API_URL', 'https://jsonplaceholder.typicode.com/posts')

RETRIES = 5
RETRY_DELAY = 5

def get_db_connection():
    logging.info("Попытка установить соединение с базой данных.")
    conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASSWORD)
    logging.info("Соединение с БД успешно установлено.")
    return conn

def fetch_data_from_api(url):
    for attempt in range(RETRIES):
        try:
            logging.info(f"Попытка {attempt + 1}/{RETRIES} запросить данные из API: {url}")
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            logging.info(f"Данные из API успешно получены (статус: {response.status_code}).")
            return response.json()
        except requests.exceptions.RequestException as e:
            logging.warning(f"Ошибка при запросе к API (попытка {attempt + 1}): {e}")
            if attempt < RETRIES - 1:
                logging.info(f"Ждем {RETRY_DELAY} секунд перед следующей попыткой...")
                time.sleep(RETRY_DELAY)
            else:
                logging.error("Превышено максимальное количество попыток запроса к API. Не удалось получить данные.")
                raise
    return None

def save_raw_data(data, conn):
    if not data:
        logging.warning("Нет данных из API для сохранения в raw_users_by_posts.")
        return
    cursor = conn.cursor()
    insert_query = """
    INSERT INTO raw_users_by_posts (user_id, post_id, title, body)
    VALUES %s
    ON CONFLICT (post_id) DO NOTHING; """
    records = [(item['userId'], item['id'], item['title'], item['body']) for item in data]
    try:
        extras.execute_values(cursor, insert_query, records, page_size=1000)
        conn.commit()
        logging.info(f"Успешно сохранено/обновлено {cursor.rowcount} записей в raw_users_by_posts. (Игнорировано {len(records) - cursor.rowcount} дубликатов, если были)")
    except Exception as e:
        conn.rollback()
        logging.error(f"Ошибка при сохранении данных в raw_users_by_posts: {e}")
        raise
    finally:
        cursor.close()

def main_extract():
    logging.info("--- Запуск скрипта extract.py ---")
    conn = None
    try:
        conn = get_db_connection()
        api_data = fetch_data_from_api(API_URL)
        save_raw_data(api_data, conn)
    except Exception as e:
        logging.critical(f"Критическая ошибка в extract.py: {e}", exc_info=True)
        exit(1)
    finally:
        if conn:
            conn.close()
            logging.info("Соединение с БД закрыто.")
    logging.info("--- Завершение скрипта extract.py ---")
    exit(0)

if __name__ == "__main__":
    main_extract()