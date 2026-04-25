# ALPR Service - Installation Guide

## Tesseract OCR is required for license plate detection

### Step 1: Download Tesseract OCR

Download the Windows installer from:
- **Recommended**: https://github.com/UB-Mannheim/tesseract/wiki
- **Alternative**: https://digi.bib.uni-mannheim.de/tesseract/tesseract-ocr-w64-setup-5.3.1.20230401.exe

### Step 2: Install Tesseract

Run the installer with default settings. The default installation path will be:
```
C:\Program Files\Tesseract-OCR\tesseract.exe
```

### Step 3: Restart the Backend

After installation, restart the backend server:
```bash
cd backend
python -m uuvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Step 4: Test

Open http://localhost:8000/docs and test the `/api/detect/file` endpoint by uploading an image containing a license plate.

---

## Troubleshooting

If you still get errors, verify the path in `backend/app/services/alpr.py` line 14:
```python
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

Update the path if your installation is different.

---

## Alternative: Using without Tesseract

The current code includes fallback detection methods, but they are less accurate. For production use, Tesseract is strongly recommended.