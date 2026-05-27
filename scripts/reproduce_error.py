import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import os
import sys

# Add the current directory to sys.path to import app modules if needed
sys.path.append(os.getcwd())

MODEL_PATH = os.path.join("models", "indictrans2-en-indic")

def test_translation():
    print(f"Loading model from {MODEL_PATH}...")
    try:
        tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, trust_remote_code=True)
        model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_PATH, trust_remote_code=True)
        model.eval()
        
        text = "Hello, how are you?"
        print(f"Translating: {text}")
        
        # Most IndicTrans2 models require setting the source and target language in the tokenizer
        # Let's see if the tokenizer has these methods
        if hasattr(tokenizer, "_switch_to_input_mode"):
            print("Switching to input mode...")
            tokenizer._switch_to_input_mode()
            
        inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True)
        
        print("Generating...")
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_length=512,
                num_beams=4,
                early_stopping=True,
            )
        
        translated = tokenizer.decode(outputs[0], skip_special_tokens=True)
        print(f"Result: {translated}")
        
    except Exception as e:
        import traceback
        print("\n--- TRACEBACK ---")
        traceback.print_exc()
        print("-----------------")

if __name__ == "__main__":
    test_translation()
