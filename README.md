# RADARS - Automatic License Plate Recognition System

A full-stack web application for Real-time Automatic Detection and Recognition System with face capture.

## Tech Stack

- **Backend:** Python (FastAPI, async)
- **Frontend:** React (Vite)
- **Database:** SQLite (easy migration to PostgreSQL)
- **ALPR:** OpenCV + Tesseract OCR

## Prerequisites

- Python 3.10+
- Node.js 18+
- Tesseract OCR (for license plate detection)

## Installation

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
```

### 2. Frontend

```bash
cd frontend
npm install
```

### 3. Tesseract OCR

Download and install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki

Update the path in `backend/app/services/alpr.py` if needed:
```python
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## Running the Application

### Backend (Terminal 1)
```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Backend runs at: http://localhost:8000
API Docs: http://localhost:8000/docs

### Frontend (Terminal 2)
```bash
cd frontend
npm run dev
```

Frontend runs at: http://localhost:5173

## LAN Access

The application is configured to be accessible from other devices on the network:

- **Backend:** http://<your-local-ip>:8000
- **Frontend:** http://<your-local-ip>:5173

To find your local IP (Windows):
```bash
ipconfig
```

## Features

1. **Real-Time License Plate Detection**
   - Live camera feed in browser
   - Send frames to backend for ALPR processing
   - Returns detected plate number

2. **Smart Popup Logic**
   - Unregistered plates: Show registration modal with owner name + face capture
   - Registered plates: Show owner info with face thumbnail
   - Duplicate prevention at database level

3. **Capture History**
   - Every detection logged with timestamp
   - Filter by date range and plate number
   - Pagination support

4. **Data Export**
   - Export to Excel (.xlsx)
   - Export to PDF
   - Date range filtering

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/detect` | POST | Detect license plate |
| `/api/owners/register` | POST | Register new owner/vehicle |
| `/api/owners` | GET | List all owners |
| `/api/history` | GET | Get detection history |
| `/api/stats` | GET | Get system statistics |
| `/api/export/excel` | GET | Export to Excel |
| `/api/export/pdf` | GET | Export to PDF |

## Project Structure

```
RADARS/
├── backend/
│   ├── app/
│   │   ├── main.py         # FastAPI application
│   │   ├── config.py       # Configuration
│   │   ├── database.py     # Database setup
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── routers/        # API routes
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utilities
│   ├── uploads/            # Image storage
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/            # API client
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   └── App.jsx         # Main app
│   ├── package.json
│   └── vite.config.js
├── SPEC.md
└── README.md
```

## Future Enhancements

- Docker containerization
- PostgreSQL migration
- WebSocket for real-time updates
- Role-based authentication
- Face recognition matching
- Multiple camera support

## License

MIT