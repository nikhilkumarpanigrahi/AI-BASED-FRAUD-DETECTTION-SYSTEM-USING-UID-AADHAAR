import os
import cv2
from utils.model_cache import get_cached_yolo_model


def detect_aadhaar_regions(image_path):
    """Detect Aadhaar card regions using a cached YOLO model.

    This function uses the cached YOLO model for faster performance.
    The model is loaded once and reused for subsequent calls.
    """
    # Get the cached model (loads only once)
    model = get_cached_yolo_model()
    
    # Run prediction
    results = model.predict(image_path)
    return results
