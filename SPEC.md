# ALPR System Specification

## 1. Project Overview

**Project Name:** RADARS (Real-time Automatic Detection and Recognition System)
**Type:** Full-stack web application
**Core Functionality:** License plate detection with face capture for vehicle owner identification
**Target Users:** Security personnel, parking administrators, access control operators

---

## 2. Technical Stack

### Backend
- **Framework:** FastAPI (async)
- **Database:** SQLite (development) / PostgreSQL (production ready)
- **OCR/ALPR:** OpenCV + Tesseract OCR
- **Image Processing:** Pillow (PIL)
- **Excel Export:** openpyxl
- **PDF Export:** ReportLab
- **CORS:** FastAPI CORSMiddleware

### Frontend
- **Framework:** React 18 with Vite
- **HTTP Client:** Axios
- **State Management:** React Context + useState
- **Styling:** CSS Modules / Custom CSS
- **Icons:** Lucide React
- **Date Handling:** date-fns
- **Excel Export:** SheetJS (xlsx)
- **PDF Export:** jsPDF

### Database
- **Engine:** SQLite with SQLAlchemy ORM
- **Migrations:** Alembic ready
- **Unique Constraints:** License plate uniqueness enforced at DB level

---

## 3. UI/UX Specification

### Color Palette
- **Primary:** #0F172A (slate-900)
- **Secondary:** #1E293B (slate-800)
- **Accent:** #3B82F6 (blue-500)
- **Success:** #22C55E (green-500)
- **Warning:** #F59E0B (amber-500)
- **Danger:** #EF4444 (red-500)
- **Background:** #F8FAFC (slate-50)
- **Card Background:** #FFFFFF
- **Text Primary:** #1E293B
- **Text Secondary:** #64748B
- **Border:** #E2E8F0

### Typography
- **Font Family:** 'Inter', system-ui, sans-serif
- **Headings:**
  - H1: 2rem, font-weight: 700
  - H2: 1.5rem, font-weight: 600
  - H3: 1.25rem, font-weight: 600
- **Body:** 1rem, font-weight: 400
- **Small:** 0.875rem, font-weight: 400

### Spacing System
- Base unit: 4px
- xs: 4px, sm: 8px, md: 16px, lg: 24px, xl: 32px, 2xl: 48px

### Responsive Breakpoints
- Mobile: < 640px
- Tablet: 640px - 1024px
- Desktop: > 1024px

### Layout Structure

#### Header
- Logo/Title on left
- Navigation links (Dashboard, History, Settings)
- Status indicator (camera connected/disconnected)

#### Main Content Areas
1. **Detection Panel** (left/top on mobile)
   - Live camera preview (16:9 aspect ratio)
   - Capture button
   - Detection status indicator

2. **Result Panel** (right/bottom on mobile)
   - Detected plate number display
   - Owner information card
   - Action buttons

3. **History Section**
   - Filterable table with date range
   - Columns: Timestamp, Plate, Owner, Face Thumbnail
   - Export buttons

#### Modal/Popup Components

**Registration Modal (New Plate)**
- Header: "Register New Vehicle"
- Plate number display (read-only)
- Owner name input field
- Face capture section with camera preview
- Capture face button
- Save/Cancel buttons
- Size: 500px max-width

**Info Modal (Registered Plate)**
- Header: "Vehicle Information"
- Plate number display
- Owner name
- Owner face thumbnail (larger)
- Timestamp of detection
- Close button

---

## 4. Functionality Specification

### 4.1 Real-Time License Plate Detection

**Frontend Flow:**
1. Request camera access via `navigator.mediaDevices.getUserMedia`
2. Display live preview in video element
3. On capture trigger:
   - Draw current frame to canvas
   - Convert to base64/dataURL
   - Send to backend `/api/detect` endpoint

**Backend Processing:**
1. Receive image as base64 or multipart
2. Convert to OpenCV image
3. Preprocess: grayscale, blur, contrast enhancement
4. Detect contours (potential license plate areas)
5. Extract regions of interest
6. Apply Tesseract OCR on plates
7. Clean and normalize plate text
8. Return detected plate(s)

### 4.2 Smart Popup Logic

**Detection Result Handling:**
```
IF plate NOT registered:
  → Show registration modal
  → Require: owner name + face capture
  → Save to database
  
IF plate IS registered:
  → Show info modal (minimal)
  → Display: owner name, face thumbnail
  → Log detection to history
  → DO NOT allow duplicate registration
```

### 4.3 Owner & Plate Data Model

```python
class Owner(Base):
    id: Integer (PK)
    name: String (required)
    face_image_path: String (unique file path)
    created_at: DateTime
    updated_at: DateTime

class Vehicle(Base):
    id: Integer (PK)
    plate_number: String (unique, indexed)
    owner_id: Integer (FK -> Owner)
    created_at: DateTime
    updated_at: DateTime

class DetectionHistory(Base):
    id: Integer (PK)
    plate_number: String (indexed)
    owner_id: Integer (FK -> Owner, nullable)
    owner_name: String (denormalized for history)
    face_thumbnail_path: String (nullable)
    timestamp: DateTime (indexed)
    confidence: Float (nullable)
```

### 4.4 Capture History System

**Storage:**
- Every detection event logged
- Owner name denormalized for historical access
- Face thumbnail stored per detection (optional, can reference owner)
- Date range filtering supported

### 4.5 Data Export

**Excel Export (.xlsx):**
- Columns: Date/Time, Plate Number, Owner Name, Confidence
- Styled header row
- Auto-column width
- Filename: `detection_history_YYYY-MM-DD.xlsx`

**PDF Export:**
- Header with title and date range
- Table format
- Owner name and plate
- Filename: `detection_history_YYYY-MM-DD.pdf`

### 4.6 API Endpoints

```
POST /api/detect
  - Input: { image: base64 string }
  - Output: { 
      detected: bool,
      plate: string | null,
      confidence: float,
      registered: bool,
      owner: { id, name, face_url } | null
    }

POST /api/owners/register
  - Input: { plate_number, owner_name, face_image: base64 }
  - Output: { success: bool, message, owner_id }

GET /api/owners
  - Query: ?search=&page=&limit=
  - Output: { items: [], total, page, limit }

GET /api/owners/{id}
  - Output: { id, name, face_url, vehicles: [] }

GET /api/history
  - Query: ?start_date=&end_date=&plate=&page=&limit=
  - Output: { items: [], total, page, limit }

GET /api/export/excel
  - Query: ?start_date=&end_date=
  - Output: Binary file (application/vnd.openxmlformats-officedocument.spreadsheetml.sheet)

GET /api/export/pdf
  - Query: ?start_date=&end_date=
  - Output: Binary file (application/pdf)

GET /api/stats
  - Output: { total_detections, total_vehicles, total_owners, today_detections }
```

---

## 5. File Structure

```
R:\R-Code\RADARS
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI application entry
│   │   ├── config.py               # Configuration settings
│   │   ├── database.py             # Database connection
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── owner.py            # Owner SQLModel
│   │   │   ├── vehicle.py          # Vehicle SQLModel
│   │   │   └── detection.py        # DetectionHistory SQLModel
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── owner.py            # Pydantic schemas
│   │   │   ├── vehicle.py
│   │   │   ├── detection.py
│   │   │   └── detect.py           # Detection request/response
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── detect.py           # Detection endpoints
│   │   │   ├── owners.py           # Owner CRUD endpoints
│   │   │   ├── history.py          # History endpoints
│   │   │   ├── export.py           # Export endpoints
│   │   │   └── stats.py            # Statistics endpoints
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── alpr.py             # ALPR detection service
│   │   │   ├── image.py            # Image processing
│   │   │   └── export.py           # Export services
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── helpers.py          # Utility functions
│   ├── uploads/                    # Uploaded images storage
│   │   ├── faces/
│   │   └── thumbnails/
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   ├── api/
│   │   │   ├── client.js           # Axios instance
│   │   │   └── endpoints.js        # API endpoint functions
│   │   ├── components/
│   │   │   ├── CameraPreview.jsx
│   │   │   ├── CaptureButton.jsx
│   │   │   ├── RegistrationModal.jsx
│   │   │   ├── InfoModal.jsx
│   │   │   ├── HistoryTable.jsx
│   │   │   ├── DateRangePicker.jsx
│   │   │   ├── Header.jsx
│   │   │   └── StatsCard.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── History.jsx
│   │   │   └── Settings.jsx
│   │   └── context/
│   │       └── AppContext.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── SPEC.md
└── README.md
```

---

## 6. Environment Variables

### Backend (.env)
```
DATABASE_URL=sqlite:///./radars.db
UPLOAD_DIR=./uploads
FACE_UPLOAD_DIR=./uploads/faces
THUMBNAIL_DIR=./uploads/thumbnails
HOST=0.0.0.0
PORT=8000
DEBUG=True
CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:5173","http://0.0.0.0:5173"]
```

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000
```

---

## 7. Acceptance Criteria

### Detection
- [ ] Camera preview displays live feed
- [ ] Capture button triggers detection
- [ ] Backend returns detected plate number
- [ ] Unknown plates trigger registration modal
- [ ] Known plates trigger info modal with owner details

### Registration
- [ ] Owner name input accepts text
- [ ] Face capture button activates camera
- [ ] Save creates new owner and vehicle record
- [ ] Duplicate plate numbers rejected with error message

### History
- [ ] Table displays all detection events
- [ ] Date range filter works correctly
- [ ] Pagination works correctly
- [ ] Thumbnails display correctly

### Export
- [ ] Excel export downloads valid .xlsx file
- [ ] PDF export downloads valid .pdf file
- [ ] Date range filter applies to exports

### LAN Deployment
- [ ] Backend accessible at http://0.0.0.0:8000
- [ ] Frontend can connect via local IP
- [ ] CORS configured for all LAN IPs
- [ ] Swagger UI accessible at /docs

### Data Integrity
- [ ] Unique constraint on plate_number
- [ ] No duplicate registrations possible
- [ ] Owner face stored once, referenced by vehicles

---

## 8. Future Enhancements (Out of Scope)

- Docker containerization
- PostgreSQL migration
- WebSocket for real-time updates
- Role-based authentication
- Face recognition matching
- Multiple camera support
- Alert notifications