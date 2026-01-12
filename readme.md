# 📸 ExamFix PRO

**Smart Exam Photo & Signature Helper – Compliance in One Click.**

Perfect, compliant photos and signatures for Indian exams – in one click.

> *Built by [Parardha Dhar](#-author) as a demo project that organisations can self-host and integrate into their own infrastructure.*

---

## 📖 Overview

**ExamFix PRO** helps candidates generate exam-ready photos (and soon signatures) that match strict dimensions, file-size limits, and background requirements for popular Indian exams like JEE, NEET, SSC, UPSC, and more.

Designed as a modular microservice, it combines a lightweight **FastAPI** backend with robust computer vision libraries to deliver compliant images instantly.

---

## ✨ Features

- **🎯 Exam-aware presets**
  - JEE Main/Adv, NEET UG, SSC CGL/CHSL, UPSC (IAS), GATE, US Visa, and more.
  - Each preset encodes dimensions, aspect ratio, and target file size range.

- **🧠 Smart photo processing**
  - Automatic background cleanup with `rembg` (AI background remover).
  - Face-aware smart cropping using OpenCV to keep the head and shoulders nicely framed.
  - Final image resized and compressed to meet per-exam file-size constraints.

- **✍️ Signature mode** *(coming soon v2.0)*
  - UI already present with dedicated "Signature" mode.
  - Planned pipeline: background cleanup, contrast enhancement, strict bounding-box cropping, and size compression.

- **📅 Name & Date overlay for gov exams**
  - Optional strip at the bottom with:
    - Candidate Name
    - Date of Photograph (DOP)
  - Especially useful for SSC / Railways and other government exams that require dated photographs.

- **🎨 Modern, responsive UI**
  - Built as a single-page experience:
    - Exam selector with detailed requirements.
    - Upload area with drag & drop.
    - Live preview and download button.
    - Dark / light mode toggle.

- **⚡ Developer-friendly backend**
  - Clean FastAPI service with a small, well-defined surface:
    - `POST /fix-photo`
    - `POST /feedback`
  - Easy to plug into any existing system (web app, admin panel, candidate portal, etc.).

---

## 🛠 Tech Stack

### Frontend
- **HTML5** single page (`index.html`)
- **Tailwind CSS** (via CDN)
- **Font Awesome** (via CDN)
- **Vanilla JavaScript** (no framework)
  - Mode switcher (Photo / Signature)
  - Dark / Light theme toggle
  - Exam presets and requirement display
  - File upload handling and calling the backend

### Backend
- **Python 3.10+**
- **[FastAPI](https://fastapi.tiangolo.com/)** – web framework
- **[Uvicorn](https://www.uvicorn.org/)** – ASGI server

### Image & AI Processing
- **[rembg](https://github.com/danielgatis/rembg)** (CPU model `u2netp`) – AI background removal
- **[opencv-python-headless](https://pypi.org/project/opencv-python-headless/)** – OpenCV (face detection, cropping, signature processing)
- **[Pillow](https://pypi.org/project/Pillow/)** – image manipulation, resizing, and JPEG encoding
- **NumPy** – array manipulation

### Other
- `python-multipart` – handling file uploads (multipart/form-data)
- CORS middleware – allow the static frontend to talk to the backend API

---

## 🧩 Project Structure

```text
.
├── index.html           # Single-page frontend UI
├── main.py              # FastAPI app and HTTP endpoints
├── processor.py         # Core image-processing logic
├── requirements.txt     # Python dependencies
└── __pycache__/         # Python bytecode cache (ignored in VCS)
```

---

## 📐 Exam Presets

The backend uses exam-specific presets in `processor.py` to enforce:

- Output width & height (in pixels)
- Minimum and maximum file size (KB)
- Face coverage percentage (approx. ratio of head + shoulders in the frame)

### Current Photo Presets

| Exam | Dimensions | File Size |
|:-----|:-----------|:----------|
| **JEE Main/Adv** | 413 × 531 px | 10–200 KB |
| **NEET UG** | 413 × 531 px | 10–200 KB |
| **SSC CGL/CHSL** | 413 × 531 px | 20–50 KB |
| **UPSC (IAS)** | 350 × 350 px | 20–300 KB |
| **GATE** | 413 × 531 px | 5–200 KB |
| **Passport (Generic)** | 600 × 600 px | 50–1000 KB |
| **US Visa** | 600 × 600 px | 50–240 KB |

### Signature Presets *(Planned)*

- `sig_ssc`, `sig_jee`, `sig_upsc`, `sig_standard`
- All use specific width/height and size ranges for compressed signatures.

---

## 🚀 Running Locally

This section is designed for recruiters/companies to be able to run the project locally in minutes.

### 1. Prerequisites

- Python 3.10+ installed
- Git (optional, for cloning)
- A modern browser (Chrome, Edge, Firefox, etc.)
- (Optional but recommended) VS Code with Live Server extension for serving `index.html`

### 2. Clone the Repository

```bash
git clone https://github.com/yourusername/examfix-pro.git
cd examfix-pro
```

### 3. Create and Activate a Virtual Environment

**Windows:**

```powershell
python -m venv venv
.\venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Backend

Using Uvicorn directly:

```bash
uvicorn main:app --reload
```

You should see logs indicating that Uvicorn is running on `http://127.0.0.1:8000`.

**Test the API docs in your browser:**

```
http://127.0.0.1:8000/docs
```

You'll see FastAPI's Swagger UI with the available endpoints.

### 6. Run the Frontend

**Simplest option (VS Code + Live Server):**

1. Open the project folder in VS Code.
2. Right-click `index.html` → "Open with Live Server".
3. The page will open at something like: `http://127.0.0.1:5500/index.html` (port may vary).

**The frontend auto-detects whether it is running locally or in production:**

- If opened on `localhost` / `127.0.0.1`, it calls: `http://127.0.0.1:8000/fix-photo`
- Otherwise, it calls: `https://examfix-production.up.railway.app/fix-photo` (demo public backend)

> **Note:** The public demo backend on Railway is for showcasing and may have limited memory / throughput. In real deployments, organisations are expected to deploy their own backend instance.

---

## 📡 API Overview

### `POST /fix-photo`

**Content-Type:** `multipart/form-data`

**Fields:**

- `file`: image file (JPEG/PNG)
- `exam`: exam ID, e.g. `jee`, `neet`, `ssc`, `upsc`, `gate`, `visa_us`
- `mode`: `"photo"` (default) or `"signature"` (for future v2.0)
- `name_text` (optional): candidate name (for date/name strip)
- `date_text` (optional): date of photograph (for date/name strip)

**Response:**

- `200 OK` → JPEG bytes of the processed image (`image/jpeg`)

### `POST /feedback`

**Content-Type:** `application/json`

**Body:**

```json
{
  "message": "Great tool!",
  "rating": 5
}
```

**Response:** `200 OK`

> For v1.0, feedback is simply logged on the server side (stdout).

---

## 🧠 Image Processing Logic (High Level)

All processing is implemented in `processor.py`.

### Photo Mode (`mode="photo"`)

1. **Load Image**
   - Using Pillow, convert to RGB.

2. **Background Removal**
   - Use `rembg` with the lightweight `u2netp` model to remove background.
   - Output is RGBA with alpha channel for person vs background.

3. **Face & Body Detection**
   - Convert to NumPy + OpenCV.
   - Use Haar Cascade face detection (`haarcascade_frontalface_default.xml`).
   - Use alpha channel to determine body bounding box.
   - Choose a crop window that:
     - Centers on the face/body.
     - Matches the target exam aspect ratio.
     - Leaves space for hair and shoulders.

4. **Compositing**
   - Paste cropped RGBA image over a solid white background.
   - Convert back to RGB.
   - Resize to exam-required width/height.

5. **Optional Name and Date Strip**
   - Draw a white rectangle at the bottom.
   - Render `NAME | DOP: YYYY-MM-DD` centered in that strip.

6. **Compression Loop**
   - Save as JPEG at quality 95, then iteratively decrease quality until size is ≤ `max_kb` for the exam preset.
   - Return final JPEG bytes.

### Signature Mode (`mode="signature"`)

Planned for v2.0 – core logic is already partially implemented:

1. Convert to grayscale.
2. Apply adaptive thresholding to get a clean black-ink-on-white look.
3. Morphological operations to clean noise.
4. Detect ink region and crop tightly around the signature.
5. Resize to exam-specific signature dimensions.
6. Compress within signature size limits.

---

## 🏢 For Organisations / Recruiters

This project is intended as a demo / portfolio project for:

- Product companies building exam portals.
- EdTech platforms.
- Recruitment boards with online application systems.

### Suggested Deployment Approach

**Frontend:** Serve `index.html` (or integrate the UI) as part of your existing web app:

- Any static host (S3/CloudFront, Azure Storage, Netlify, Vercel, etc.).
- Or embed the flow within your own design system.

**Backend:** Deploy the Python FastAPI service using your preferred stack:

- Docker + Kubernetes / ECS / AKS
- Serverless containers (Cloud Run, Azure Container Apps)
- Traditional VM-based hosting

> Ensure enough RAM for `rembg` + OpenCV (typically ≥ 1–2 GB recommended).

After deployment, simply update the `API_BASE` in the frontend script to point to your internal endpoint (e.g., `https://examfix-api.yourdomain.com`).

---

## 📈 Roadmap

- [ ] Fully implement Signature mode v2.0.
- [ ] Add more exam presets (state PSCs, bank exams, etc.).
- [ ] Add better error messaging & validation.
- [ ] Add unit tests around image-processing functions.
- [ ] Optionally: pure-browser mode using WASM-based background removal.

---

## 👤 Author

**Parardha Dhar**

- Portfolio / Website: TBD
- LinkedIn: TBD
- Email: TBD

---

## 📄 License

This project's license is intentionally left unspecified here so that each organisation can choose their own licensing model (internal tool, SaaS feature, etc.).

For the public GitHub repository, you may:

- Add an open-source license (MIT/Apache-2.0), or
- Mark it as proprietary / "All rights reserved".

Please update this section once you decide.
