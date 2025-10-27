import cv2
from skimage.metrics import structural_similarity as ssim
import numpy as np


def _ssim_compare(img1_path, img2_path):
    a = cv2.imread(str(img1_path), cv2.IMREAD_GRAYSCALE)
    b = cv2.imread(str(img2_path), cv2.IMREAD_GRAYSCALE)
    if a is None or b is None:
        raise FileNotFoundError("One of the images could not be read")
    # Resize to smallest common shape
    h = min(a.shape[0], b.shape[0])
    w = min(a.shape[1], b.shape[1])
    a = cv2.resize(a, (w, h))
    b = cv2.resize(b, (w, h))
    score, _ = ssim(a, b, full=True)
    return score


def verify_face(aadhaar_face_path, live_face_path, threshold=0.7):
    """Verify whether two face images match using SSIM (Structural Similarity Index).
    
    Returns True for match, False otherwise.
    """
    # SSIM returns in [-1,1], higher is more similar. Normalize to [0,1]
    score = _ssim_compare(aadhaar_face_path, live_face_path)
    # Ensure score within expected bounds and normalize
    try:
        if score is None:
            return False
        score = max(-1.0, min(1.0, float(score)))
    except Exception:
        return False
    norm = (score + 1.0) / 2.0
    return norm >= float(threshold)
