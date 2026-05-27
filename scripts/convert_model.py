import os
import ctranslate2
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import shutil

# Paths
HF_MODEL_PATH = os.path.join("models", "indictrans2-en-indic")
CT2_MODEL_PATH = os.path.join("models", "indictrans2-en-indic-ct2")

def convert_model():
    if not os.path.exists(HF_MODEL_PATH):
        print(f"Error: HuggingFace model not found at {HF_MODEL_PATH}")
        print("Please run scripts/download_model.py first.")
        return

    print("Converting HuggingFace model to CTranslate2 format using Python API...")
    print("Optimization: int8 (reduces RAM usage and increases speed)")
    
    if os.path.exists(CT2_MODEL_PATH):
        shutil.rmtree(CT2_MODEL_PATH)
    
    os.makedirs(CT2_MODEL_PATH, exist_ok=True)
    
    try:
        # Use the CTranslate2 Transformers converter API directly
        converter = ctranslate2.converters.TransformersConverter(
            HF_MODEL_PATH,
            trust_remote_code=True,
            copy_files=["tokenizer.json", "tokenizer_config.json", "special_tokens_map.json", "dict.SRC.json", "dict.TGT.json", "model.SRC", "model.TGT"]
        )
        
        converter.convert(
            CT2_MODEL_PATH,
            quantization="int8",
            force=True
        )
        
        print("Conversion successful!")
        print(f"Optimized model saved to: {CT2_MODEL_PATH}")
        
    except Exception as e:
        print(f"Conversion failed with error: {str(e)}")
        print("\nNote: If this continues to fail, we may need to use the model directly via transformers.")

if __name__ == "__main__":
    convert_model()
