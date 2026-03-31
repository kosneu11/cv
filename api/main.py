from fastapi import FastAPI, File, UploadFile, Depends
from fastapi.middleware.cors import CORSMiddleware
from ultralytics import YOLO
import cv2
import numpy as np
import base64
from sqlalchemy.orm import Session

# Импортируем настройки БД из нашего нового файла
from database import init_db, get_db, Detection

# Инициализируем БД (создаем таблицы, если их нет)
init_db()

# --- Настройка FastAPI ---
app = FastAPI(
    title="Queue Detection System API",
    description="Чистый API для детекции очередей и расчета времени ожидания",
    version="1.3.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Загружаем проверенную базовую модель (YOLO11x)
model = YOLO("yolo11x.pt")

@app.post("/predict", summary="Проанализировать фото очереди")
async def predict_queue(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Принимает изображение, находит людей, сохраняет результат в БД и возвращает JSON.
    """
    # 1. Читаем изображение
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    # 2. Детекция: только люди (class 0), порог 0.4, высокое разрешение для точности
    results = model(img, classes=[0], conf=0.4, imgsz=1280)
    person_count = len(results[0].boxes)

    # 3. Расчет времени (37 сек на человека)
    total_seconds = person_count * 37
    wait_time_minutes = round(total_seconds / 60, 2)

    # 4. Сохранение в БД через импортированную модель
    db_detection = Detection(
        person_count=person_count,
        wait_time_minutes=wait_time_minutes
    )
    db.add(db_detection)
    db.commit()

    # 5. Подготовка размеченного изображения
    annotated_img = results[0].plot()
    _, buffer = cv2.imencode('.jpg', annotated_img)
    img_base64 = base64.b64encode(buffer).decode('utf-8')

    return {
        "person_count": person_count,
        "wait_time_minutes": wait_time_minutes,
        "image_base64": img_base64
    }

@app.get("/history", summary="Получить историю последних проверок")
async def get_history(db: Session = Depends(get_db)):
    """Возвращает последние 10 записей из базы данных"""
    return db.query(Detection).order_by(Detection.timestamp.desc()).limit(10).all()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)