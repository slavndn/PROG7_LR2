"""
Тесты для микросервисов
"""
import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Добавляем корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from weather_service import get_weather_multiprocess, get_weather_simple
from recommendations_service import get_recommendations
from history_service import init_database, save_request, get_city_statistics


class TestWeatherService(unittest.TestCase):
    """Тесты для сервиса погоды"""
    
    def test_get_weather_simple_no_api_keys(self):
        """Тест получения погоды без API ключей (демо режим)"""
        result = get_weather_simple("Moscow")
        self.assertIn('city', result)
        self.assertIn('temperature', result)
    
    @patch('weather_service.requests.get')
    def test_get_weather_openweather_success(self, mock_get):
        """Тест успешного запроса к OpenWeatherMap"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'name': 'Moscow',
            'main': {
                'temp': 20,
                'feels_like': 18,
                'humidity': 60,
                'pressure': 1013
            },
            'weather': [{'description': 'ясно'}],
            'wind': {'speed': 5}
        }
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response
        
        from weather_service import get_weather_openweather
        result = get_weather_openweather("Moscow", "test_key")
        
        self.assertIsNotNone(result)
        self.assertEqual(result['city'], 'Moscow')
        self.assertEqual(result['temperature'], 20)


class TestRecommendationsService(unittest.TestCase):
    """Тесты для сервиса рекомендаций"""
    
    def test_get_recommendations_cold_weather(self):
        """Тест рекомендаций для холодной погоды"""
        weather_data = {
            'city': 'Moscow',
            'temperature': -5,
            'feels_like': -8,
            'description': 'снег',
            'humidity': 80,
            'wind_speed': 10,
            'pressure': 1013
        }
        
        result = get_recommendations(weather_data)
        
        self.assertIn('recommendations', result)
        self.assertIn('clothing', result)
        self.assertIn('activities', result)
        self.assertIn('Теплая', str(result['clothing']))
    
    def test_get_recommendations_hot_weather(self):
        """Тест рекомендаций для жаркой погоды"""
        weather_data = {
            'city': 'Moscow',
            'temperature': 35,
            'feels_like': 38,
            'description': 'ясно',
            'humidity': 40,
            'wind_speed': 2,
            'pressure': 1013
        }
        
        result = get_recommendations(weather_data)
        
        self.assertIn('recommendations', result)
        self.assertIn('clothing', result)
        self.assertIn('activities', result)
    
    def test_get_recommendations_with_error(self):
        """Тест рекомендаций при ошибке получения погоды"""
        weather_data = {'error': 'Не удалось получить данные'}
        
        result = get_recommendations(weather_data)
        
        self.assertIn('error', result)


class TestHistoryService(unittest.TestCase):
    """Тесты для сервиса истории"""
    
    def setUp(self):
        """Настройка перед каждым тестом"""
        import config
        config.DATABASE_PATH = ':memory:'  # Используем in-memory базу для тестов
        init_database()
    
    def test_save_and_get_statistics(self):
        """Тест сохранения запроса и получения статистики"""
        weather_data = {'city': 'Moscow', 'temperature': 20}
        recommendations = {'recommendations': ['Одевайтесь тепло']}
        
        save_request('Moscow', weather_data, recommendations, '127.0.0.1')
        save_request('Moscow', weather_data, recommendations, '127.0.0.1')
        save_request('London', weather_data, recommendations, '127.0.0.1')
        
        stats = get_city_statistics(limit=10)
        
        self.assertGreaterEqual(len(stats), 2)
        self.assertEqual(stats[0]['city'], 'Moscow')
        self.assertEqual(stats[0]['request_count'], 2)


if __name__ == '__main__':
    unittest.main()

