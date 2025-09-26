import os
from flask import Flask, jsonify, render_template_string, request # Добавили request для обработки параметров URL
import psycopg2
from psycopg2 import extras

app = Flask(__name__)

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_NAME = os.getenv('DB_NAME', 'etl_db')
DB_USER = os.getenv('DB_USER', 'etl_user')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'etl_password')

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Топ пользователей по числу постов</title>
    <style>
        body { font-family: sans-serif; margin: 20px; background-color: #f4f4f4; color: #333; }
        h1 { color: #007bff; text-align: center; margin-bottom: 30px; }
        table { width: 90%; max-width: 800px; margin: 0 auto; border-collapse: collapse; background-color: #fff; box-shadow: 0 0 15px rgba(0,0,0,0.1); border-radius: 8px; overflow: hidden;}
        th, td { border: 1px solid #e0e0e0; padding: 12px 15px; text-align: left; }
        th { background-color: #007bff; color: white; font-weight: bold; }
        tr:nth-child(even) { background-color: #f8f8f8; }
        tr:hover { background-color: #f0f0f0; }
        .json-link { display: block; text-align: center; margin-top: 30px; font-size: 1.1em; color: #007bff; text-decoration: none; }
        .json-link:hover { text-decoration: underline; }
        .no-data { text-align: center; color: #888; margin-top: 50px; font-size: 1.2em;}
    </style>
</head>
<body>
    <h1>Топ пользователей по числу постов</h1>
    {% if top_users %}
        <table>
            <thead>
                <tr>
                    <th>User ID</th>
                    <th>Posts Count</th>
                    <th>Calculated At</th>
                </tr>
            </thead>
            <tbody>
                {% for user in top_users %}
                <tr>
                    <td>{{ user['user_id'] }}</td>
                    <td>{{ user['post_count'] }}</td> {# Используем post_count, как мы исправили ранее #}
                    <td>{{ user['calculated_at'] }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    {% else %}
        <p class="no-data">Данных пока нет или произошла ошибка.</p>
    {% endif %}
    <a href="/top?format=json" class="json-link">Посмотреть в JSON формате</a>
</body>
</html>
"""

def get_db_connection():
    return psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASSWORD)

def get_top_users():
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cursor.execute("SELECT user_id, post_count, calculated_at FROM top_users_by_posts ORDER BY post_count DESC LIMIT 10;")
        top_users = cursor.fetchall()

        return [dict(user) for user in top_users]
    except Exception as e:
        app.logger.error(f"Ошибка при получении данных из БД для дашборда: {e}")
        return []
    finally:
        if conn:
            conn.close()

@app.route('/top')
def top_users_dashboard():
    top_users = get_top_users()
    format_param = request.args.get('format')
    if format_param == 'json':
        return jsonify(top_users)
    else:
        return render_template_string(HTML_TEMPLATE, top_users=top_users)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)