# Система анализа очередей на YOLO

Проект для дипломной работы. Состоит из:
- **API (`/api`)**: Сервер на FastAPI, который принимает изображение и возвращает количество людей и время ожидания.
- **Frontend (`/frontend`)**: Простой одностраничный сайт для взаимодействия с API.

## Быстрый старт

### 1. Установка зависимостей
```bash
pip install -r api/requirements.txt
```

### 2. Загрузка модели
Скачайте модель **yolo11x.pt** по [этой ссылке](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11x.pt) и поместите ее в папку `api/`.

### 3. Запуск API
```bash
cd api
python main.py
```
Сервер будет доступен по адресу `http://localhost:8000`.

### 4. Запуск Frontend
Откройте файл `frontend/index.html` в вашем браузере.
