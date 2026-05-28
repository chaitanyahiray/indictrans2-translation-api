# 🚀 Deployment Guide (VM / Server)

This guide provides the exact step-by-step instructions to deploy the IndicTrans2 API on a fresh Virtual Machine (Ubuntu, CloudPanel, AWS, DigitalOcean, etc.).

---

## Step 1: Clone the Repository
SSH into your server, create a folder for the API, and clone the repository:
```bash
mkdir -p ~/indictrans2-translation-api
cd ~/indictrans2-translation-api
git clone https://github.com/your-username/your-repo-name.git .
```

## Step 2: Setup Python & Virtual Environment
Ensure you isolate the dependencies so you don't break the server's default Python.
```bash
sudo apt update
sudo apt install -y python3-venv python3-pip

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
> [!NOTE]
> The `transformers` version is strictly pinned to `4.39.3` to avoid known compatibility bugs with the AI4Bharat models.

## Step 3: Install MongoDB
The API requires MongoDB for its ultra-fast caching layer.
```bash
sudo apt install -y mongodb
sudo systemctl enable --now mongodb
```

## Step 4: Create the `.env` Configuration
You must create a `.env` file since it is git-ignored.
```bash
nano .env
```
Paste your configuration (adjust the MongoDB URL and Database name as needed):
```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=indic_translations
COLLECTION_NAME=cache
API_KEY=your_secret_production_api_key
DEBUG=False
HF_TOKEN=your_huggingface_token
```

## Step 5: Download the AI Model
Fetch the 800MB model directly from HuggingFace to your VM. 
```bash
python scripts/download_model.py
```
> [!TIP]
> This script automatically patches a known AI4Bharat tokenizer bug (`multiple values for keyword argument`) so you don't have to manually edit the cached HuggingFace files.

## Step 6: Start the Server (Background)
Use `nohup` (or PM2 / Systemd) to run the server in the background so it survives when you close your SSH terminal.
```bash
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1 > api_logs.txt 2>&1 &
```

## Step 7: Verify Health & Open Firewalls
Wait ~20 seconds for the model to load into memory, then check:
```bash
curl http://127.0.0.1:8000/api/v1/health
```

If you see a successful JSON response, your API is alive!
