"""
Сервис получения погодных данных
Запрашивает данные о погоде из открытых API
"""
import requests
import time
from typing import Dict, Optional, List
from multiprocessing import Pool
import config


def get_weather_openweather(city: str, api_key: str) -> Optional[Dict]:
    """
    Получает данные о погоде из OpenWeatherMap API
    
    Args:
        city: Название города
        api_key: API ключ для OpenWeatherMap
        
    Returns:
        Словарь с данными о погоде или None в случае ошибки
    """
    if not api_key:
        return None
        
    try:
        url = "http://api.openweathermap.org/data/2.5/weather"
        params = {
            'q': city,
            'appid': api_key,
            'units': 'metric',
            'lang': 'ru'
        }
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        return {
            'source': 'OpenWeatherMap',
            'city': data['name'],
            'temperature': data['main']['temp'],
            'feels_like': data['main']['feels_like'],
            'description': data['weather'][0]['description'],
            'humidity': data['main']['humidity'],
            'wind_speed': data.get('wind', {}).get('speed', 0),
            'pressure': data['main']['pressure']
        }
    except Exception as e:
        print(f"Ошибка при запросе к OpenWeatherMap: {e}")
        return None


def get_weather_weatherapi(city: str, api_key: str) -> Optional[Dict]:
    """
    Получает данные о погоде из WeatherAPI (резервный источник)
    
    Args:
        city: Название города
        api_key: API ключ для WeatherAPI
        
    Returns:
        Словарь с данными о погоде или None в случае ошибки
    """
    if not api_key:
        return None
        
    try:
        url = "http://api.weatherapi.com/v1/current.json"
        params = {
            'key': api_key,
            'q': city,
            'lang': 'ru'
        }
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        return {
            'source': 'WeatherAPI',
            'city': data['location']['name'],
            'temperature': data['current']['temp_c'],
            'feels_like': data['current']['feelslike_c'],
            'description': data['current']['condition']['text'],
            'humidity': data['current']['humidity'],
            'wind_speed': data['current']['wind_kph'] / 3.6,  # Конвертируем в м/с
            'pressure': data['current']['pressure_mb']
        }
    except Exception as e:
        print(f"Ошибка при запросе к WeatherAPI: {e}")
        return None


def fetch_weather_single(args: tuple) -> Optional[Dict]:
    """
    Обертка для multiprocessing - получает погоду из одного источника
    
    Args:
        args: Кортеж (city, source, api_key)
        
    Returns:
        Словарь с данными о погоде или None
    """
    city, source, api_key = args
    
    if source == 'openweather':
        return get_weather_openweather(city, api_key)
    elif source == 'weatherapi':
        return get_weather_weatherapi(city, api_key)
    
    return None


def get_weather_multiprocess(city: str) -> Dict:
    """
    Получает данные о погоде из нескольких источников параллельно
    используя multiprocessing для повышения надежности и скорости
    
    Args:
        city: Название города
        
    Returns:
        Словарь с агрегированными данными о погоде
    """
    # Подготовка аргументов для параллельных запросов
    sources = []
    if config.OPENWEATHER_API_KEY:
        sources.append((city, 'openweather', config.OPENWEATHER_API_KEY))
    if config.WEATHERAPI_KEY:
        sources.append((city, 'weatherapi', config.WEATHERAPI_KEY))
    
    if not sources:
        # Если нет API ключей, возвращаем моковые данные для демонстрации
        return {
            'city': city,
            'temperature': 20,
            'feels_like': 18,
            'description': 'ясно',
            'humidity': 60,
            'wind_speed': 5,
            'pressure': 1013,
            'sources_used': 0,
            'note': 'Используются демонстрационные данные. Установите API ключи для реальных данных.'
        }
    
    # Параллельный запрос к нескольким источникам
    with Pool(processes=min(len(sources), config.MAX_WORKERS)) as pool:
        results = pool.map(fetch_weather_single, sources)
    
    # Фильтруем успешные результаты
    valid_results = [r for r in results if r is not None]
    
    if not valid_results:
        return {
            'error': 'Не удалось получить данные о погоде ни из одного источника',
            'city': city
        }
    
    # Агрегируем данные (берем среднее значение для числовых параметров)
    aggregated = {
        'city': valid_results[0]['city'],
        'temperature': sum(r['temperature'] for r in valid_results) / len(valid_results),
        'feels_like': sum(r['feels_like'] for r in valid_results) / len(valid_results),
        'description': valid_results[0]['description'],  # Берем из первого источника
        'humidity': sum(r['humidity'] for r in valid_results) / len(valid_results),
        'wind_speed': sum(r['wind_speed'] for r in valid_results) / len(valid_results),
        'pressure': sum(r['pressure'] for r in valid_results) / len(valid_results),
        'sources_used': len(valid_results),
        'sources': [r['source'] for r in valid_results]
    }
    
    return aggregated


def get_weather_simple(city: str) -> Dict:
    """
    Простой метод получения погоды (без multiprocessing)
    Используется как fallback
    
    Args:
        city: Название города
        
    Returns:
        Словарь с данными о погоде
    """
    # Пробуем сначала OpenWeatherMap
    if config.OPENWEATHER_API_KEY:
        result = get_weather_openweather(city, config.OPENWEATHER_API_KEY)
        if result:
            return result
    
    # Если не получилось, пробуем WeatherAPI
    if config.WEATHERAPI_KEY:
        result = get_weather_weatherapi(city, config.WEATHERAPI_KEY)
        if result:
            return result
    
    # Если ничего не получилось, возвращаем ошибку
    return {
        'error': 'Не удалось получить данные о погоде',
        'city': city
    }

