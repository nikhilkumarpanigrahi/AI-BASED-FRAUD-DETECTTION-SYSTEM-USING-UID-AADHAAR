"""
Model caching and preloading utilities for performance optimization.
This module handles loading and caching of heavy models to avoid reloading on each request.
"""

import os
import threading
from functools import lru_cache
from ultralytics import YOLO
import easyocr
from huggingface_hub import hf_hub_download

class ModelCache:
    """Singleton class to manage model caching and preloading."""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(ModelCache, cls).__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.models_dir = os.path.join(os.getcwd(), "models")
            os.makedirs(self.models_dir, exist_ok=True)
            self._yolo_model = None
            self._easyocr_reader = None
            self._initialized = True
    
    def get_yolo_model(self):
        """Get cached YOLO model, loading it if not already loaded."""
        if self._yolo_model is None:
            local_model_path = os.path.join(self.models_dir, "model.pt")
            
            if not os.path.exists(local_model_path):
                print("Downloading YOLO model...")
                repo_config = dict(
                    repo_id="arnabdhar/YOLOv8-nano-aadhar-card",
                    filename="model.pt", 
                    local_dir=self.models_dir
                )
                model_path = hf_hub_download(**repo_config)
                if os.path.abspath(model_path) != os.path.abspath(local_model_path):
                    import shutil
                    shutil.copy(model_path, local_model_path)
            else:
                model_path = local_model_path
            
            print("Loading YOLO model...")
            self._yolo_model = YOLO(model_path)
            print("YOLO model loaded successfully!")
        
        return self._yolo_model
    
    def get_easyocr_reader(self, languages=['en'], gpu=True):
        """Get cached EasyOCR reader, loading it if not already loaded."""
        if self._easyocr_reader is None:
            try:
                # Always use CPU for faster startup
                self._easyocr_reader = easyocr.Reader(languages, gpu=False)
            except Exception as e:
                print(f"Failed to load EasyOCR: {e}")
                return None
        
        return self._easyocr_reader
    
    def preload_models(self):
        """Preload all models to avoid loading delays during processing."""
        print("Preloading models...")
        try:
            # Preload YOLO model
            self.get_yolo_model()
            
            # Preload EasyOCR reader
            self.get_easyocr_reader()
            
            print("All models preloaded successfully!")
            return True
        except Exception as e:
            print(f"Error preloading models: {e}")
            return False
    
    def clear_cache(self):
        """Clear model cache (useful for testing or memory management)."""
        self._yolo_model = None
        self._easyocr_reader = None
        print("Model cache cleared.")

# Global model cache instance
model_cache = ModelCache()

def get_cached_yolo_model():
    """Get the cached YOLO model."""
    return model_cache.get_yolo_model()

def get_cached_easyocr_reader(languages=['en'], gpu=True):
    """Get the cached EasyOCR reader."""
    return model_cache.get_easyocr_reader(languages, gpu)

def preload_all_models():
    """Preload all models for better performance."""
    return model_cache.preload_models()
