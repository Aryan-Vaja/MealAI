# ml_stub.py (replaced with actual YOLOv8 inference)
"""
Real image detection using Ultralytics YOLOv8.
"""

from typing import List, Dict
from PIL import Image
from ultralytics import YOLO
import io

# Load YOLO model once (can be custom-trained or pretrained)
# For best results, use a model fine-tuned on food datasets.
MODEL_PATH = "yolov8n.pt"  # Pretrained COCO model (includes common foods)
model = YOLO(MODEL_PATH)


def detect_ingredients_from_image(image_bytes: bytes, hint: str = None) -> List[Dict]:
    """
    Run YOLOv8 inference on an uploaded image and return detections.
    """
    if image_bytes is None:
        return []

    # Read the uploaded image
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    # Perform inference
    results = model(img)

    detections = []
    for r in results:
        boxes = r.boxes
        for box in boxes:
            cls = model.names[int(box.cls)]
            conf = float(box.conf)
            # Filter: include only food-related classes
            if cls.lower() in FOOD_KEYWORDS:
                detections.append({"label": cls.lower(), "confidence": round(conf, 2)})

    # Sort by confidence
    detections.sort(key=lambda x: x["confidence"], reverse=True)
    return detections


# Optional: define simple whitelist of food items (from COCO dataset)
FOOD_KEYWORDS = {
    "banana", "apple", "orange", "broccoli", "carrot", "hot dog",
    "pizza", "donut", "cake", "bottle", "bowl", "cup", "sandwich",
    "spoon", "fork", "knife", "wine glass"
}
