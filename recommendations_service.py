"""
Сервис рекомендаций на основе погодных данных
Предоставляет пользователю рекомендации в зависимости от погоды
"""
from typing import Dict, List


def get_recommendations(weather_data: Dict) -> Dict:
    """
    Генерирует рекомендации на основе данных о погоде
    
    Args:
        weather_data: Словарь с данными о погоде
        
    Returns:
        Словарь с рекомендациями
    """
    if 'error' in weather_data:
        return {
            'error': 'Не удалось получить рекомендации из-за ошибки получения погоды',
            'weather_error': weather_data.get('error')
        }
    
    temp = weather_data.get('temperature', 20)
    description = weather_data.get('description', '').lower()
    humidity = weather_data.get('humidity', 50)
    wind_speed = weather_data.get('wind_speed', 0)
    
    recommendations = []
    clothing = []
    activities = []
    
    # Рекомендации по температуре
    if temp < 0:
        clothing.append('Теплая зимняя одежда')
        clothing.append('Шапка, перчатки, шарф')
        activities.append('Катание на коньках')
        activities.append('Лыжи')
        recommendations.append('Очень холодно! Одевайтесь очень тепло.')
    elif temp < 10:
        clothing.append('Теплая куртка')
        clothing.append('Шапка и перчатки')
        activities.append('Прогулка в парке')
        recommendations.append('Холодно. Не забудьте теплую одежду.')
    elif temp < 20:
        clothing.append('Легкая куртка или свитер')
        activities.append('Прогулка на свежем воздухе')
        activities.append('Велосипедная прогулка')
        recommendations.append('Прохладно, но комфортно для прогулок.')
    elif temp < 30:
        clothing.append('Легкая одежда')
        activities.append('Пикник на природе')
        activities.append('Спортивные игры на улице')
        activities.append('Велосипедная прогулка')
        recommendations.append('Отличная погода для активного отдыха!')
    else:
        clothing.append('Легкая светлая одежда')
        clothing.append('Головной убор от солнца')
        activities.append('Плавание')
        activities.append('Отдых в тени')
        recommendations.append('Жарко! Пейте больше воды и избегайте прямых солнечных лучей.')
    
    # Рекомендации по осадкам
    if any(word in description for word in ['дождь', 'rain', 'ливень', 'shower']):
        clothing.append('Дождевик или зонт')
        activities.append('Посещение музеев или кафе')
        recommendations.append('Возможен дождь. Возьмите зонт!')
    elif any(word in description for word in ['снег', 'snow']):
        clothing.append('Водонепроницаемая обувь')
        activities.append('Катание на санках')
        recommendations.append('Идет снег. Будьте осторожны на дорогах.')
    
    # Рекомендации по влажности
    if humidity > 80:
        recommendations.append('Высокая влажность. Одежда может сохнуть медленнее.')
    elif humidity < 30:
        recommendations.append('Низкая влажность. Пейте больше воды.')
    
    # Рекомендации по ветру
    if wind_speed > 10:
        clothing.append('Ветровка')
        recommendations.append('Сильный ветер. Одевайтесь соответственно.')
        if wind_speed > 15:
            activities.append('Катание на воздушном змее')
    
    return {
        'city': weather_data.get('city', 'Неизвестно'),
        'weather_summary': {
            'temperature': temp,
            'description': weather_data.get('description', ''),
            'humidity': humidity,
            'wind_speed': wind_speed
        },
        'recommendations': recommendations,
        'clothing': clothing,
        'activities': activities
    }


def get_recommendations_for_city(city: str, weather_data: Dict) -> Dict:
    """
    Получает рекомендации для конкретного города
    
    Args:
        city: Название города
        weather_data: Данные о погоде
        
    Returns:
        Словарь с рекомендациями
    """
    recommendations = get_recommendations(weather_data)
    recommendations['city'] = city
    return recommendations

