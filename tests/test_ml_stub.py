from ml_stub import detect_ingredients_from_image

def test_stub_detection_returns_list():
    detections = detect_ingredients_from_image(None, hint="Breakfast")
    # Always returns a list, possibly empty
    assert isinstance(detections, list)
    # If detections exist, they have the right keys
    if detections:
        assert "label" in detections[0]
        assert "confidence" in detections[0]

def test_random_scene_returns_items():
    res = detect_ingredients_from_image(None)
    # Either empty (no food detected) or valid structure
    assert isinstance(res, list)
    if res:
        assert all("label" in r and "confidence" in r for r in res)
