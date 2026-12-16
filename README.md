# An Integrated SHA-256 and CNN-Based Approach for Digital Evidence Authentication and Tampering Detection in Cybercrime Investigation

A full-stack Digital Forensic Investigation Platform built with **React + TypeScript + Tailwind CSS** and **Django 5 + Django REST Framework + MySQL + TensorFlow/Keras + OpenCV + Scikit-learn + ReportLab**.

## Key Capabilities
- **Role-Based Access Control (JWT)**: Admin and Investigator roles with protected routes and backend permission enforcement.
- **Investigation & Evidence Management**: Unique Case IDs (`CASE-YYYY-XXXXXX`), Evidence IDs (`EVD-YYYY-XXXXXXXX`), multi-file drag-and-drop ingestion across images, video, audio, documents, and tabular/text files.
- **Cryptographic Integrity & Encryption**: Real `SHA-256` hashing on ingestion and re-verification (`INTEGRITY_VERIFIED` / `INTEGRITY_MISMATCH`), plus `AES-256-GCM` authenticated encryption at rest.
- **Image Forensics**: Error Level Analysis (ELA) heatmaps with grid-region variance detection, 64-bit Perceptual Hashing (`pHash`) similarity comparison, and CNN tampering classification (`MODEL_NOT_TRAINED` honestly surfaced when weights are absent).
- **Video Forensics**: OpenCV keyframe extraction, thumbnail generation, and frame-level ELA/CNN inspection without modifying original evidence.
- **Metadata & Anomaly Detection**: EXIF/file metadata extraction with Scikit-learn `IsolationForest` numerical outlier scoring.
- **Immutable Chain of Custody**: Append-only cryptographic hash-chained custody records and admin audit logs.
- **ReportLab PDF Forensic Reports**: Automated findings clearly separated from investigator conclusions, with inline preview and PDF download.

## Windows Setup & Run Commands

### 1. Configure Environment & MySQL
1. Create a MySQL database (e.g. `CREATE DATABASE forensic_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;`).
2. Copy `backend/.env.example` to `backend/.env` and set your `DB_PASSWORD`, `SECRET_KEY`, and `AES_MASTER_KEY`.
   (A local `backend/.env` with generated keys is already created — update `DB_PASSWORD` for your MySQL server.)

### 2. Backend (Django)
```powershell
cd "c:\Users\ACER\Desktop\final project\backend"
pip install -r requirements.txt
python manage.py migrate
python manage.py create_default_admin
python manage.py runserver 8000
```
- Default Admin Credentials (created by `create_default_admin`):
  - **Username:** `admin`
  - **Password:** `Admin@123456`
- Swagger API Docs: `http://127.0.0.1:8000/api/docs/`

### 3. Frontend (React + Vite)
```powershell
cd "c:\Users\ACER\Desktop\final project\frontend"
npm install
npm run dev
```
- Open `http://localhost:5173` in your browser.

### 4. Training the CNN Model (Optional)
See `backend/ai_models/dataset_README.md` and run:
```powershell
cd "c:\Users\ACER\Desktop\final project\backend"
python ai_models/train_cnn.py --data-dir C:\path\to\dataset --epochs 20
```
