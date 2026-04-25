import cv2
import numpy as np
import base64
import re
from io import BytesIO
from PIL import Image
from typing import Optional, Tuple, List
import logging
import os

logger = logging.getLogger(__name__)

os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'
os.environ['OMP_NUM_THREADS'] = '4'
os.environ['DISPLAY'] = ''  # Disable any GUI features
os.environ['PYQTGRAPH_QT_LIB'] = 'PyQt6'  # Prevent Qt warnings

EASYOCR_READER = None
YOLO_MODEL = None
TESSERACT_AVAILABLE = False


def init_easyocr():
    global EASYOCR_READER
    try:
        import easyocr
        
        # Force silent mode
        import os
        os.environ['EASYOCR_VERBOSE'] = 'False'
        
        EASYOCR_READER = easyocr.Reader(
            ['en'], 
            gpu=False, 
            verbose=False,
            recog_network='standard',
            download_enabled=False
        )
        logger.info("EasyOCR initialized")
    except Exception as e:
        logger.warning(f"EasyOCR not available: {e}")
        EASYOCR_READER = None


def init_yolo():
    global YOLO_MODEL
    try:
        from ultralytics import YOLO
        YOLO_MODEL = YOLO('yolov8n.pt')
        logger.info("YOLO model loaded")
    except Exception as e:
        logger.warning(f"YOLO not available: {e}")
        YOLO_MODEL = None


def init_tesseract():
    global TESSERACT_AVAILABLE
    try:
        import pytesseract
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        version = pytesseract.get_tesseract_version()
        TESSERACT_AVAILABLE = True
        logger.info(f"Tesseract {version} available")
    except Exception as e:
        logger.warning(f"Tesseract not available: {e}")
        TESSERACT_AVAILABLE = False


def init_all():
    init_easyocr()
    init_yolo()
    init_tesseract()


init_all()

from app.config import settings


def base64_to_image(base64_str: str) -> Optional[np.ndarray]:
    """Convert base64 string to OpenCV image."""
    try:
        if not base64_str or len(base64_str) < 100:
            logger.error("Invalid base64 string: too short or empty")
            return None
        
        if "," in base64_str:
            base64_str = base64_str.split(",")[1]
        
        try:
            img_data = base64.b64decode(base64_str)
        except Exception as e:
            logger.error(f"Base64 decode error: {e}")
            return None
        
        try:
            img = Image.open(BytesIO(img_data))
        except Exception as e:
            logger.error(f"Image open error: {e}")
            return None
        
        if img.mode != "RGB":
            img = img.convert("RGB")
        
        img_array = np.array(img)
        result = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        
        h, w = result.shape[:2]
        if h < 10 or w < 10:
            logger.error(f"Image too small: {w}x{h}")
            return None
        
        logger.info(f"Image converted: {w}x{h}")
        return result
    except Exception as e:
        logger.error(f"Error converting base64: {e}")
        return None


def detect_plate_with_yolo(image: np.ndarray) -> List[np.ndarray]:
    """Detect license plate regions using YOLO."""
    if YOLO_MODEL is None:
        return []
    
    try:
        h, w = image.shape[:2]
        if h < 200 or w < 300:
            image = cv2.resize(image, (640, 480), interpolation=cv2.INTER_LINEAR)
        
        results = YOLO_MODEL.predict(image, conf=0.3, verbose=False)
        
        plates = []
        for r in results:
            boxes = r.boxes
            if boxes is not None and len(boxes) > 0:
                for box in boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                    roi = image[y1:y2, x1:x2]
                    plates.append(roi)
        
        return plates
    
    except Exception as e:
        logger.error(f"YOLO error: {e}")
        return []


def preprocess_for_ocr(roi: np.ndarray) -> np.ndarray:
    """Enhance ROI for better OCR."""
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY) if len(roi.shape) == 3 else roi
    
    h, w = gray.shape
    if w < 200:
        scale = 200.0 / w
        gray = cv2.resize(gray, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    gray = clahe.apply(gray)
    
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    
    return binary


def normalize_plate_text(text: str) -> str:
    """Normalize Indonesian plate text with context-aware fixes."""
    text = text.upper().strip()
    text = re.sub(r'[\s\-_|]+', '', text)

    match = re.match(r'^([A-Z]{1,2})([0-9A-Z]{4})([A-Z]{0,3})$', text)
    if not match:
        return text

    prov, num, suffix = match.groups()

    num = (
        num.replace('O', '0')
           .replace('I', '1')
           .replace('L', '1')
           .replace('Z', '2')
           .replace('S', '5')
           .replace('G', '6')
    )

    if not num.isdigit() or len(num) != 4:
        return text

    return f"{prov}{num}{suffix}"


def plate_score(plate: str) -> int:
    """Score plate by suffix length and total length for priority."""
    parts = plate.split()
    score = 0
    
    if len(parts) >= 3:
        score += len(parts[2]) * 10
    
    score += len(plate)
    return score


def find_plate_in_text(text: str) -> Optional[str]:
    """Extract Indonesian plate pattern from OCR text with priority for longer suffixes."""
    if not text:
        return None
    
    text = normalize_plate_text(text)
    
    logger.debug(f"Normalized: {text}")
    
    patterns = [
        r'^([A-Z]{1,2})([0-9]{4})([A-Z]{3})$',  # CQD
        r'^([A-Z]{1,2})([0-9]{4})([A-Z]{2})$',  # CQ
        r'^([A-Z]{1,2})([0-9]{4})([A-Z]{1})$',  # C (low priority)
        r'^([A-Z]{1,2})([0-9]{4})$',            # No suffix
    ]
    
    candidates = []
    
    for pattern in patterns:
        match = re.match(pattern, text)
        if match:
            prov = match.group(1)
            num = match.group(2)
            suffix = match.group(3) if len(match.groups()) > 2 else ''
            
            prov = prov.upper()
            suffix = suffix.upper()
            
            if len(prov) < 1 or len(prov) > 2:
                continue
            
            plate = f"{prov} {num}"
            if suffix:
                plate += f" {suffix}"
            
            candidates.append(plate)
    
    if candidates:
        return max(candidates, key=plate_score)
    
    return None


def detect_with_easyocr(roi: np.ndarray) -> Optional[str]:
    """Detect plate text with EasyOCR."""
    if EASYOCR_READER is None:
        return None
    
    try:
        if len(roi.shape) == 3:
            roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        
        h, w = roi.shape[:2]
        if w < 100 or h < 30:
            return None
        
        scale = max(300 / w, 80 / h, 1.0)
        if scale != 1.0:
            new_w = int(w * scale)
            new_h = int(h * scale)
            roi = cv2.resize(roi, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
        
        rgb = cv2.cvtColor(roi, cv2.COLOR_GRAY2RGB)
        
        results = EASYOCR_READER.readtext(rgb)
        
        if not results:
            return None
        
        detections = []
        for (bbox, text, conf) in results:
            if conf < 0.1:
                continue
            x_pos = bbox[0][0]
            detections.append((x_pos, text.strip().upper(), conf))
        
        if not detections:
            return None
        
        detections.sort(key=lambda x: x[0])
        
        combined_no_space = ''.join([d[1] for d in detections])
        
        logger.debug(f"EasyOCR combined (sorted): {combined_no_space}")
        
        plate = find_plate_in_text(combined_no_space)
        if plate:
            logger.info(f"EasyOCR found: {plate}")
            return plate
        
        combined_space = ' '.join([d[1] for d in detections])
        plate = find_plate_in_text(combined_space)
        if plate:
            logger.info(f"EasyOCR found (spaced): {plate}")
            return plate
        
        for start in range(len(detections)):
            for end in range(start+1, min(start+5, len(detections)+1)):
                combo = ''.join([d[1] for d in detections[start:end]])
                plate = find_plate_in_text(combo)
                if plate:
                    logger.info(f"EasyOCR found (combo): {plate}")
                    return plate
        
        return None
    
    except Exception as e:
        logger.error(f"EasyOCR error: {e}")
        return None


def detect_with_tesseract(gray: np.ndarray) -> Optional[str]:
    """Fallback detection with Tesseract."""
    if not TESSERACT_AVAILABLE:
        return None
    
    try:
        import pytesseract
        
        config = '--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
        text = pytesseract.image_to_string(gray, config=config)
        
        if text:
            plate = find_plate_in_text(text)
            if plate:
                logger.info(f"Tesseract found: {plate}")
                return plate
        
        return None
    
    except Exception as e:
        logger.error(f"Tesseract error: {e}")
        return None


def detect_license_plate(image: np.ndarray) -> Tuple[Optional[str], float]:
    """Main detection: YOLO for plate region + EasyOCR for text."""
    try:
        if image is None or image.size == 0:
            return None, 0.0
        
        h, w = image.shape[:2]
        if h < 30 or w < 60:
            return None, 0.0
        
        logger.debug(f"Processing {w}x{h}")
        
        if YOLO_MODEL is not None:
            yolo_plates = detect_plate_with_yolo(image)
            for roi in yolo_plates:
                if roi.size > 0:
                    preprocessed = preprocess_for_ocr(roi)
                    
                    plate = detect_with_easyocr(preprocessed)
                    if plate:
                        return plate, 0.92
                    
                    plate = detect_with_tesseract(preprocessed)
                    if plate:
                        return plate, 0.80
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        preprocessed = preprocess_for_ocr(gray)
        
        if EASYOCR_READER is not None:
            plate = detect_with_easyocr(preprocessed)
            if plate:
                return plate, 0.85
        
        if TESSERACT_AVAILABLE:
            plate = detect_with_tesseract(preprocessed)
            if plate:
                return plate, 0.70
        
        logger.warning("No plate detected")
        return None, 0.0
    
    except Exception as e:
        logger.error(f"Detection error: {e}")
        return None, 0.0


def extract_text_from_image(image: np.ndarray) -> Optional[str]:
    """Extract text from image."""
    plate, _ = detect_license_plate(image)
    return plate


def image_to_base64(image: np.ndarray) -> str:
    """Convert image to base64."""
    try:
        img_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        pil = Image.fromarray(img_rgb)
        buf = BytesIO()
        pil.save(buf, format='JPEG')
        return base64.b64encode(buf.getvalue()).decode()
    except Exception as e:
        logger.error(f"Base64 error: {e}")
        return ""


def create_thumbnail(image: np.ndarray, max_size: int = 150) -> np.ndarray:
    """Create thumbnail."""
    h, w = image.shape[:2]
    if h > w:
        nh, nw = max_size, int(w * max_size / h)
    else:
        nw, nh = max_size, int(h * max_size / w)
    return cv2.resize(image, (nw, nh), interpolation=cv2.INTER_AREA)