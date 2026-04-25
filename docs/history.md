# RADARS - Version History

## [1.0.1] - 2026-04-25
### Added
- YOLO + EasyOCR detection pipeline for better accuracy
- YOLOv8n for license plate region detection
- EasyOCR for text recognition (best for scene text)
- Tesseract fallback

### Fixed
- License plate detection not working (PaddleOCR incompatibility)
- Switched from PaddleOCR to EasyOCR + YOLO for better accuracy

### Changed
- requirements.txt: Added easyocr, ultralytics, torch, torchvision

## [1.0.0] - 2026-04-25
### Added
- Initial release with FastAPI backend and React frontend
- License plate detection using PaddleOCR
- Owner registration with face capture
- Detection history and search
- Export to Excel and PDF
- Single `start.bat` launcher
- Project documentation structure (`/docs/`)

### Fixed
- Network Error on detection (CORS configuration)
- Duplicate API client exports in client.js
- Owner thumbnail not displaying in detection results
- Port conflict (8000 → 8080)
- App.jsx import path after folder reorganization

### Changed
- Port changed to 8080 in backend config and frontend .env
- Frontend folder structure reorganized:
  - `src/pages/Dashboard.jsx` (was `src/App.jsx`)
  - `src/api/client.js` - import path updated
  - Added `pages/`, `components/`, `hooks/`, `utils/`, `layouts/` folders

### Deprecated
- EasyOCR (replaced with PaddleOCR for better accuracy)
- Tesseract as fallback OCR engine