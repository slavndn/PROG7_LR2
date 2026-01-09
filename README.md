# Лабораторная работа #2 - Агрегатор погодных данных

## Описание проекта

Проект представляет собой набор микросервисов для агрегации погодных данных, построенный на Flask с использованием WSGI. Система включает три основных микросервиса:

1. **Сервис получения погоды** - запрашивает данные о погоде из нескольких открытых API параллельно
2. **Сервис рекомендаций** - предоставляет рекомендации на основе полученных погодных данных
3. **Сервис истории запросов** - сохраняет историю запросов и предоставляет статистику

## Технологии

- **Flask 3.0.0** - веб-фреймворк для создания REST API
- **WSGI** - интерфейс шлюза веб-сервера (реализован через Gunicorn)
- **Multiprocessing** - для параллельной обработки запросов к нескольким API
- **SQLite** - база данных для хранения истории запросов
- **Docker** - контейнеризация приложения
- **Gunicorn** - WSGI HTTP сервер для продакшена

## Установка и запуск

### Локальная установка

1. Клонируйте репозиторий или скопируйте файлы проекта

2. Создайте виртуальное окружение:
```bash
python3 -m venv venv
source venv/bin/activate  # На Windows: venv\Scripts\activate
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Создайте файл `.env` для настройки API ключей (опционально):
```bash
OPENWEATHER_API_KEY=your_openweather_api_key
WEATHERAPI_KEY=your_weatherapi_key
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
FLASK_DEBUG=False
MAX_WORKERS=4
```

**Примечание:** Если API ключи не указаны, приложение будет работать в демонстрационном режиме с моковыми данными.

5. Запустите приложение:
```bash
python app.py
```

Или с использованием Gunicorn (рекомендуется для продакшена):
```bash
gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
```

Приложение будет доступно по адресу: `http://localhost:5000`

### Запуск в Docker

1. Соберите Docker образ:
```bash
docker build -t weather-aggregator .
```

2. Запустите контейнер:
```bash
docker run -d -p 5000:5000 --name weather-app weather-aggregator
```

3. Для передачи переменных окружения:
```bash
docker run -d -p 5000:5000 \
  -e OPENWEATHER_API_KEY=your_key \
  -e WEATHERAPI_KEY=your_key \
  --name weather-app \
  weather-aggregator
```

4. Остановите контейнер:
```bash
docker stop weather-app
docker rm weather-app
```

## API Эндпоинты

### 1. Проверка работоспособности
```
GET /health
```

**Ответ:**
```json
{
  "status": "healthy",
  "service": "Weather Aggregator API"
}
```

### 2. Получение данных о погоде
```
GET /api/weather?city=<название_города>
```

**Пример запроса:**
```bash
curl "http://localhost:5000/api/weather?city=Moscow"
```

**Пример ответа:**
```json
{
  "city": "Moscow",
  "temperature": 20.5,
  "feels_like": 18.2,
  "description": "ясно",
  "humidity": 60,
  "wind_speed": 5.2,
  "pressure": 1013,
  "sources_used": 2,
  "sources": ["OpenWeatherMap", "WeatherAPI"]
}
```

### 3. Получение рекомендаций
```
GET /api/recommendations?city=<название_города>
```

**Пример запроса:**
```bash
curl "http://localhost:5000/api/recommendations?city=Moscow"
```

**Пример ответа:**
```json
{
  "city": "Moscow",
  "weather_summary": {
    "temperature": 20.5,
    "description": "ясно",
    "humidity": 60,
    "wind_speed": 5.2
  },
  "recommendations": [
    "Отличная погода для активного отдыха!",
    "Пейте больше воды."
  ],
  "clothing": [
    "Легкая одежда"
  ],
  "activities": [
    "Пикник на природе",
    "Спортивные игры на улице",
    "Велосипедная прогулка"
  ]
}
```

### 4. Получение погоды и рекомендаций вместе
```
GET /api/weather-with-recommendations?city=<название_города>
```

**Пример запроса:**
```bash
curl "http://localhost:5000/api/weather-with-recommendations?city=Moscow"
```

**Пример ответа:**
```json
{
  "city": "Moscow",
  "weather": { ... },
  "recommendations": { ... }
}
```

### 5. Статистика по запросам
```
GET /api/history/statistics?limit=<количество>
```

**Пример запроса:**
```bash
curl "http://localhost:5000/api/history/statistics?limit=10"
```

**Пример ответа:**
```json
{
  "total_statistics": {
    "total_requests": 150,
    "unique_cities": 25,
    "most_popular_city": {
      "city": "Moscow",
      "request_count": 45
    }
  },
  "city_statistics": [
    {
      "city": "Moscow",
      "request_count": 45,
      "last_request": "2024-01-15T10:30:00"
    },
    ...
  ]
}
```

### 6. Последние запросы
```
GET /api/history/recent?limit=<количество>
```

**Пример запроса:**
```bash
curl "http://localhost:5000/api/history/recent?limit=10"
```

### 7. История запросов для города
```
GET /api/history/city/<название_города>?limit=<количество>
```

**Пример запроса:**
```bash
curl "http://localhost:5000/api/history/city/Moscow?limit=10"
```

## Особенности реализации

### Multiprocessing

Приложение использует модуль `multiprocessing` для параллельного запроса данных о погоде из нескольких источников одновременно. Это повышает:
- **Надежность** - если один API недоступен, данные можно получить из другого
- **Скорость** - запросы выполняются параллельно, а не последовательно
- **Точность** - данные агрегируются из нескольких источников

Реализация находится в `weather_service.py` в функции `get_weather_multiprocess()`.

### WSGI совместимость

Приложение полностью совместимо со спецификацией WSGI (PEP 3333) и может работать с любым WSGI-совместимым сервером:
- Gunicorn (используется в Docker)
- uWSGI
- Waitress
- И другие

### Формат данных

Все взаимодействие происходит в формате JSON, как требуется в задании.

## Тестирование

Запуск тестов:
```bash
python -m pytest tests/
```

Или с подробным выводом:
```bash
python -m pytest tests/ -v
```

## Развертывание

### Docker

Приложение готово к развертыванию в любом Docker-совместимом окружении:

```bash
# Сборка образа
docker build -t weather-aggregator .

# Запуск контейнера
docker run -d -p 5000:5000 --name weather-app weather-aggregator
```

### Облачные платформы

Приложение можно развернуть на любой платформе, поддерживающей Docker:
- AWS ECS/Fargate
- Google Cloud Run
- Azure Container Instances
- Heroku
- И другие

## Безопасность

- API ключи хранятся в переменных окружения, а не в коде
- Используется `.env` файл для локальной разработки (не коммитится в Git)
- Валидация входных данных на всех эндпоинтах
- Обработка ошибок для предотвращения утечки информации

## Производительность

- Использование multiprocessing для параллельных запросов
- Индексы в базе данных для быстрого поиска
- Gunicorn с несколькими воркерами для обработки запросов
- Кэширование не реализовано, но может быть добавлено для дальнейшей оптимизации

