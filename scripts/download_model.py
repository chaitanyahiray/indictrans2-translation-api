import os
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Using the distilled 200M model for better performance on local machines
MODEL_ID = "ai4bharat/indictrans2-en-indic-dist-200M"
SAVE_PATH = os.path.join("models", "indictrans2-en-indic")

def download_model():
    print(f"Starting download for: {MODEL_ID}")
    print("This will take a few minutes (~800MB)...")
    
    os.makedirs(SAVE_PATH, exist_ok=True)
    
    hf_token = os.getenv("HF_TOKEN")
    
    # Download and save tokenizer
    print("Downloading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, trust_remote_code=True, token=hf_token)
    tokenizer.save_pretrained(SAVE_PATH)
    
    # Download and save model
    print("Downloading model weights...")
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_ID, trust_remote_code=True, token=hf_token)
    model.save_pretrained(SAVE_PATH)
    
    print(f"Successfully saved model to: {SAVE_PATH}")

if __name__ == "__main__":
    download_model()

