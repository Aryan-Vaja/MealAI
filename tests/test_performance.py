import time
import io
from PIL import Image
from ml_stub import detect_ingredients_from_image

def test_inference_time_below_threshold():
    # Create a plain white dummy image
    img = Image.new("RGB", (640, 480), color=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)

    start = time.time()
    res = detect_ingredients_from_image(buf.read(), hint="Breakfast")
    end = time.time()

    runtime = end - start
    assert runtime < 2.0, f"Inference too slow: {runtime:.2f}s"
    # Ensure we at least got a list
    assert isinstance(res, list)
