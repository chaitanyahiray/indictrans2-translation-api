<div align="center">
  
# 🌐 IndicTrans2 Translation API

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/) [![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org) [![PyTorch](https://img.shields.io/badge/PyTorch-%23EE4C2C.svg?style=for-the-badge&logo=PyTorch&logoColor=white)](https://pytorch.org/) [![MongoDB](https://img.shields.io/badge/MongoDB-%234ea94b.svg?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

**A production-ready, ultra-fast Translation Microservice built for English ↔ Indian languages.**<br>
*Designed to serve high-quality translations with sub-millisecond repeat-request speeds.*

</div>

---

This API is designed to be self-hosted on any Virtual Machine (VM) or cloud server and integrated seamlessly with any modern web or mobile application.

---

## 🚀 Key Features

*   **State-of-the-Art Model**: Uses AI4Bharat's distilled `indictrans2-en-indic-dist-200M` model, providing excellent quality while running comfortably on CPU and GPU VMs.
*   **MongoDB Caching Layer**: Async caching via `motor` guarantees that repeat translation requests are served in **<1ms** with zero load on CPU/GPU.
*   **Automatic Chunking**: Gracefully splits massive blog posts or paragraph texts into sentence-level chunks, translating them safely without model memory crashes.
*   **Secure API Key Guard**: Endpoint protection out-of-the-box using the `x-api-key` header.
*   **Batch Processing**: Support for translation of multiple strings simultaneously—perfect for translating entire frontend pages at once.

---

## 🏗️ The Best-Practice Integration Architecture
This API is designed for **Translate-Once, Read-Many** integration, which guarantees instant page loads and zero CPU overhead on your production server.

```
                  ┌──────────────────────────────┐
                  │   Admin / Main App Startup   │
                  └──────────────┬───────────────┘
                                 │
                   (Single initial translation API call)
                                 │
                                 ▼
                  ┌──────────────────────────────┐
                  │    Translation Cache API     │
                  └──────────────┬───────────────┘
                                 │
                    (Sub-millisecond model lookup)
                                 │
                                 ▼
                  ┌──────────────────────────────┐
                  │   Saved to Main Client DB    │
                  └──────────────┬───────────────┘
                                 │
                      (Instant local query)
                                 │
                                 ▼
                  ┌──────────────────────────────┐
                  │  End Users (Instant Render)  │
                  └──────────────────────────────┘
```

### How to apply this to your app:
1.  **For Frontend Static Pages**: Translate your entire UI dictionary (JSON/static files) in batches **on client server startup** or during build-time. Save them to your primary database so clicking the language toggle instantly switches languages without requesting the VM.
2.  **For Dynamic Blog Posts**: Translate dynamic articles **once at the time of creation** inside your dashboard. Save the translations side-by-side with your English post in your database. Serve pre-translated posts directly to visitors instantly.

---

## 🛠️ Installation & Setup (Local or VM)

### 1. Clone & Setup Python
```bash
git clone <your-repository-url>
cd translation-library-dfox

# Create and activate virtual environment
python3 -m venv venv
source venv/Scripts/activate # On Windows: .\venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Setup MongoDB
Ensure you have MongoDB running locally or on your VM:
*   **Windows**: Download and start [MongoDB Community Edition](https://www.mongodb.com/try/download/community).
*   **Linux (Ubuntu VM)**:
    ```bash
    sudo apt update && sudo apt install -y mongodb
    sudo systemctl enable --now mongodb
    ```

### 4. Create `.env` Environment File
Create a `.env` file in the root directory:
```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=indic_translations
COLLECTION_NAME=cache
API_KEY=your_secret_production_api_key
DEBUG=False
```

### 5. Download Model Weights
> [!IMPORTANT]
> Large model files (>800MB) are ignored by git (`.gitignore`) to avoid GitHub's 100MB file limit. Run the download script to fetch the weights directly from HuggingFace to your VM/local directory:
```bash
python scripts/download_model.py
```

### 6. Run the Server
Start the production server using Uvicorn:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
```
The interactive documentation will be available at: `http://localhost:8000/docs`

---


## 📡 API Documentation & Examples

All requests must include the API key header:
`x-api-key: your_secret_production_api_key`

### 1. Health Status
Verify the server status and see if the AI model has finished loading.
*   **Endpoint**: `GET /api/v1/health`
*   **Response**:
    ```json
    {
      "status": "ok",
      "model_loaded": true,
      "device": "cpu",
      "version": "1.0.0"
    }
    ```

---

### 2. Single Text Translation
Translate a single paragraph or string.
*   **Endpoint**: `POST /api/v1/translate`
*   **Request Body**:
    ```json
    {
      "text": "Welcome to our application! We hope you have a great experience.",
      "source": "eng_Latn",
      "target": "mar_Deva",
      "force_refresh": false
    }
    ```
*   **Response**:
    ```json
    {
      "translated": "आमच्या ऍप्लिकेशनमध्ये आपले स्वागत आहे, आम्हाला आशा आहे की तुम्हाला एक उत्तम अनुभव असेल.",
      "source": "eng_Latn",
      "target": "mar_Deva",
      "cached": false,
      "model_version": "dist-200M-v1"
    }
    ```

---

### 3. Batch Translation
Translate a list of strings at once. Highly recommended for static page layouts.
*   **Endpoint**: `POST /api/v1/translate/batch`
*   **Request Body**:
    ```json
    {
      "texts": [
        "Save changes",
        "Cancel",
        "Delete account",
        "Settings"
      ],
      "source": "eng_Latn",
      "target": "hin_Deva",
      "force_refresh": false
    }
    ```
*   **Response**:
    ```json
    {
      "results": [
        { "translated": "परिवर्तनों को सहेजें", "source": "eng_Latn", "target": "hin_Deva", "cached": true, "model_version": "dist-200M-v1" },
        { "translated": "रद्द करें", "source": "eng_Latn", "target": "hin_Deva", "cached": true, "model_version": "dist-200M-v1" }
        // ...
      ],
      "total": 4
    }
    ```

---

## 📋 Developer Guide & API Rules

We have separated the API documentation and integration rules into a dedicated guide for developers integrating this API into their frontend or CMS.

> [!IMPORTANT]  
> If you are a developer calling this API from your app, you **must** read the developer guide to avoid causing severe performance bottlenecks.

👉 **[Read the Developer Guide & API Rules (RULES.md)](./RULES.md)**

Inside `RULES.md` you will find:
1. Environment Variable & Header requirements.
2. Flores-200 Language Codes.
3. **The 6 Golden Rules of Integration** (Batching, HTML stripping, caching strategy).
4. Code examples on how to safely translate rich text (HTML) using Virtual DOMs.
5. Complete API Reference (`/health`, `/translate`, `/translate/batch`).

---


## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details. You are free to use, modify, distribute, and self-host this project on any VM for private or commercial purposes.

