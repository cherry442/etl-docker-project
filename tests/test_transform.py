import pytest, os, sys, transform
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../scripts')))

@pytest.fixture
def mock_db_connection():
    with patch('psycopg2.connect') as mock_connect:
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_connect.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        yield mock_conn, mock_cursor

def test_transform_and_load_aggregation(mock_db_connection):
    mock_conn, mock_cursor = mock_db_connection

    transform.transform_and_load_data(mock_conn)

    mock_cursor.execute.assert_called_once()

    sql_query = mock_cursor.execute.call_args[0][0]

    assert "INSERT INTO top_users_by_posts" in sql_query
    assert "SELECT" in sql_query
    assert "COUNT(post_id)" in sql_query
    assert "FROM raw_users_by_posts" in sql_query
    assert "GROUP BY user_id" in sql_query
    assert "ON CONFLICT (user_id) DO UPDATE" in sql_query
    assert "calculated_at = NOW()" in sql_query
    assert "post_count = EXCLUDED.post_count" in sql_query

    mock_conn.commit.assert_called_once()

    mock_conn.close.assert_called_once()