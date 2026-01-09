"""
Главное приложение Flask
Объединяет все микросервисы и предоставляет REST API
"""
from flask import Flask, request, jsonify
from weather_service import get_weather_multiprocess
from recommendations_service import get_recommendations
from history_service import (
    init_database, save_request, get_city_statistics,
    get_recent_requests, get_city_history, get_total_statistics
)
import config

app = Flask(__name__)

# Инициализация базы данных при запуске
init_database()


@app.route('/health', methods=['GET'])
def health_check():
    """
    Проверка работоспособности сервиса
    """
    return jsonify({
        'status': 'healthy',
        'service': 'Weather Aggregator API'
    }), 200


@app.route('/api/weather', methods=['GET'])
def get_weather():
    """
    Получение данных о погоде для указанного города
    
    Query parameters:
        city: Название города (обязательно)
        
    Returns:
        JSON с данными о погоде
    """
    city = request.args.get('city')
    
    if not city:
        return jsonify({
            'error': 'Параметр city обязателен'
        }), 400
    
    try:
        weather_data = get_weather_multiprocess(city)
        return jsonify(weather_data), 200
    except Exception as e:
        return jsonify({
            'error': f'Ошибка при получении данных о погоде: {str(e)}'
        }), 500


@app.route('/api/recommendations', methods=['GET'])
def get_recommendations_endpoint():
    """
    Получение рекомендаций на основе погодных данных
    
    Query parameters:
        city: Название города (обязательно)
        
    Returns:
        JSON с рекомендациями
    """
    city = request.args.get('city')
    
    if not city:
        return jsonify({
            'error': 'Параметр city обязателен'
        }), 400
    
    try:
        # Получаем данные о погоде
        weather_data = get_weather_multiprocess(city)
        
        # Генерируем рекомендации
        recommendations = get_recommendations(weather_data)
        
        # Сохраняем запрос в историю
        user_ip = request.remote_addr
        save_request(city, weather_data, recommendations, user_ip)
        
        return jsonify(recommendations), 200
    except Exception as e:
        return jsonify({
            'error': f'Ошибка при получении рекомендаций: {str(e)}'
        }), 500


@app.route('/api/weather-with-recommendations', methods=['GET'])
def get_weather_with_recommendations():
    """
    Получение данных о погоде и рекомендаций в одном запросе
    
    Query parameters:
        city: Название города (обязательно)
        
    Returns:
        JSON с данными о погоде и рекомендациями
    """
    city = request.args.get('city')
    
    if not city:
        return jsonify({
            'error': 'Параметр city обязателен'
        }), 400
    
    try:
        # Получаем данные о погоде
        weather_data = get_weather_multiprocess(city)
        
        # Генерируем рекомендации
        recommendations = get_recommendations(weather_data)
        
        # Сохраняем запрос в историю
        user_ip = request.remote_addr
        save_request(city, weather_data, recommendations, user_ip)
        
        return jsonify({
            'city': city,
            'weather': weather_data,
            'recommendations': recommendations
        }), 200
    except Exception as e:
        return jsonify({
            'error': f'Ошибка при обработке запроса: {str(e)}'
        }), 500


@app.route('/api/history/statistics', methods=['GET'])
def get_statistics():
    """
    Получение статистики по запросам
    
    Query parameters:
        limit: Максимальное количество городов в статистике (по умолчанию 10)
        
    Returns:
        JSON со статистикой
    """
    try:
        limit = int(request.args.get('limit', 10))
        
        city_stats = get_city_statistics(limit)
        total_stats = get_total_statistics()
        
        return jsonify({
            'total_statistics': total_stats,
            'city_statistics': city_stats
        }), 200
    except Exception as e:
        return jsonify({
            'error': f'Ошибка при получении статистики: {str(e)}'
        }), 500


@app.route('/api/history/recent', methods=['GET'])
def get_recent():
    """
    Получение последних запросов
    
    Query parameters:
        limit: Максимальное количество запросов (по умолчанию 10)
        
    Returns:
        JSON с последними запросами
    """
    try:
        limit = int(request.args.get('limit', 10))
        recent = get_recent_requests(limit)
        
        return jsonify({
            'recent_requests': recent,
            'count': len(recent)
        }), 200
    except Exception as e:
        return jsonify({
            'error': f'Ошибка при получении истории: {str(e)}'
        }), 500


@app.route('/api/history/city/<city>', methods=['GET'])
def get_city_history_endpoint(city):
    """
    Получение истории запросов для конкретного города
    
    Path parameters:
        city: Название города
        
    Query parameters:
        limit: Максимальное количество запросов (по умолчанию 10)
        
    Returns:
        JSON с историей запросов для города
    """
    try:
        limit = int(request.args.get('limit', 10))
        history = get_city_history(city, limit)
        
        return jsonify({
            'city': city,
            'history': history,
            'count': len(history)
        }), 200
    except Exception as e:
        return jsonify({
            'error': f'Ошибка при получении истории: {str(e)}'
        }), 500


@app.errorhandler(404)
def not_found(error):
    """
    Обработчик ошибки 404
    """
    return jsonify({
        'error': 'Эндпоинт не найден',
        'available_endpoints': [
            'GET /health',
            'GET /api/weather?city=<city>',
            'GET /api/recommendations?city=<city>',
            'GET /api/weather-with-recommendations?city=<city>',
            'GET /api/history/statistics?limit=<limit>',
            'GET /api/history/recent?limit=<limit>',
            'GET /api/history/city/<city>?limit=<limit>'
        ]
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """
    Обработчик ошибки 500
    """
    return jsonify({
        'error': 'Внутренняя ошибка сервера'
    }), 500


if __name__ == '__main__':
    app.run(
        host=config.FLASK_HOST,
        port=config.FLASK_PORT,
        debug=config.FLASK_DEBUG
    )

