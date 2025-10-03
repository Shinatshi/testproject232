import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Фикстура для настройки базы данных перед тестами и её очистки после."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Фикстура для получения соединения с базой данных и его закрытия после теста."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Тест создания базы данных и таблицы пользователей."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "Таблица 'users' должна существовать в базе данных."

def test_add_new_user(setup_database, connection):
    """Тест добавления нового пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Пользователь должен быть добавлен в базу данных."


def test_add_existing_user(setup_database, connection):
    cursor = connection.cursor()
    cursor.execute("DELETE FROM users")
    connection.commit()

    result1 = add_user("user1", "user1@example.com", "password123")
    result2 = add_user("user1", "other@example.com", "password456")
    assert result1 is True
    assert result2 is False

def test_auth(setup_database, connection):
    cursor = connection.cursor()
    cursor.execute("DELETE FROM users")
    connection.commit()

    username = "authuser"
    password = "securepassword"
    add_user(username, "authuser@example.com", password)

    user_is_authenticated = authenticate_user(username, password)
    assert user_is_authenticated is not None

def test_auth_nonexistent_user(setup_database,connection): 
    cursor = connection.cursor()
    cursor.execute("DELETE FROM users")
    connection.commit()
    username = "ghostuser"
    password = "nopassword"
    user_is_authenticated = authenticate_user(username, password)
    assert user_is_authenticated is None or user_is_authenticated is False

def test_auth_wrong_password(setup_database, connection):
    cursor = connection.cursor()
    cursor.execute("DELETE FROM users")
    connection.commit()
    username = "ghostuser"
    password = "nopassword"
    wrongpassword = "wrongpassword"
    add_user(username, "authuser@example.com", password)
    user_is_authenticated = authenticate_user(username, wrongpassword)
    assert user_is_authenticated is False

def test_display_users(setup_database, capsys):
    add_user("user1", "user1@example.com", "pass1")
    display_users()

    captured = capsys.readouterr()
    assert 'user1' in captured.out  
    assert 'pass1' not in captured.out

def test_add_user(setup_database):
    result = add_user("simpleuser", "simple@example.com", "password")
    assert result is True, "Пользователь должен успешно добавляться"


# Возможные варианты тестов:
"""
Тест добавления пользователя с существующим логином. ##
Тест успешной аутентификации пользователя. ##
Тест аутентификации несуществующего пользователя. ##
Тест аутентификации пользователя с неправильным паролем. ##
Тест отображения списка пользователей. ##
"""