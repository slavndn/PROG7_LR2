"""
Сервис истории запросов
Сохраняет историю запросов пользователей и предоставляет статистику
"""
import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional
from contextlib import contextmanager
import config


@contextmanager
def get_db_connection():
    """
    Контекстный менеджер для работы с базой данных
    """
    conn = sqlite3.connect(config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_database():
    """
    Инициализирует базу данных, создавая необходимые таблицы
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                weather_data TEXT,
                recommendations TEXT,
                user_ip TEXT
            )
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_city ON requests(city)
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_timestamp ON requests(timestamp)
        ''')


def save_request(city: str, weather_data: Dict, recommendations: Dict, user_ip: Optional[str] = None):
    """
    Сохраняет запрос в базу данных
    
    Args:
        city: Название города
        weather_data: Данные о погоде
        recommendations: Рекомендации
        user_ip: IP адрес пользователя (опционально)
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO requests (city, timestamp, weather_data, recommendations, user_ip)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            city,
            datetime.now().isoformat(),
            json.dumps(weather_data, ensure_ascii=False),
            json.dumps(recommendations, ensure_ascii=False),
            user_ip
        ))


def get_city_statistics(limit: int = 10) -> List[Dict]:
    """
    Получает статистику по наиболее запрашиваемым городам
    
    Args:
        limit: Максимальное количество городов в статистике
        
    Returns:
        Список словарей с статистикой по городам
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                city,
                COUNT(*) as request_count,
                MAX(timestamp) as last_request
            FROM requests
            GROUP BY city
            ORDER BY request_count DESC
            LIMIT ?
        ''', (limit,))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'city': row['city'],
                'request_count': row['request_count'],
                'last_request': row['last_request']
            })
        
        return results


def get_recent_requests(limit: int = 10) -> List[Dict]:
    """
    Получает последние запросы
    
    Args:
        limit: Максимальное количество запросов
        
    Returns:
        Список последних запросов
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                id,
                city,
                timestamp,
                weather_data,
                recommendations,
                user_ip
            FROM requests
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'city': row['city'],
                'timestamp': row['timestamp'],
                'weather_data': json.loads(row['weather_data']) if row['weather_data'] else None,
                'recommendations': json.loads(row['recommendations']) if row['recommendations'] else None,
                'user_ip': row['user_ip']
            })
        
        return results


def get_city_history(city: str, limit: int = 10) -> List[Dict]:
    """
    Получает историю запросов для конкретного города
    
    Args:
        city: Название города
        limit: Максимальное количество запросов
        
    Returns:
        Список запросов для города
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                id,
                city,
                timestamp,
                weather_data,
                recommendations,
                user_ip
            FROM requests
            WHERE city = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (city, limit))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row['id'],
                'city': row['city'],
                'timestamp': row['timestamp'],
                'weather_data': json.loads(row['weather_data']) if row['weather_data'] else None,
                'recommendations': json.loads(row['recommendations']) if row['recommendations'] else None,
                'user_ip': row['user_ip']
            })
        
        return results


def get_total_statistics() -> Dict:
    """
    Получает общую статистику по всем запросам
    
    Returns:
        Словарь с общей статистикой
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Общее количество запросов
        cursor.execute('SELECT COUNT(*) as total FROM requests')
        total_requests = cursor.fetchone()['total']
        
        # Количество уникальных городов
        cursor.execute('SELECT COUNT(DISTINCT city) as unique_cities FROM requests')
        unique_cities = cursor.fetchone()['unique_cities']
        
        # Самый популярный город
        cursor.execute('''
            SELECT city, COUNT(*) as count
            FROM requests
            GROUP BY city
            ORDER BY count DESC
            LIMIT 1
        ''')
        most_popular = cursor.fetchone()
        
        return {
            'total_requests': total_requests,
            'unique_cities': unique_cities,
            'most_popular_city': {
                'city': most_popular['city'] if most_popular else None,
                'request_count': most_popular['count'] if most_popular else 0
            } if most_popular else None
        }

