import time
import logging
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from app.config import settings
from typing import List

logger = logging.getLogger(__name__)

class Translator:
    _instance = None
    _model = None
    _tokenizer = None
    _loaded = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load(self):
        if self._loaded:
            return

        logger.info(f"Loading IndicTrans2 model from {settings.MODEL_PATH}...")
        t0 = time.time()

        # Load with trust_remote_code=True for custom IndicTrans architecture
        self._tokenizer = AutoTokenizer.from_pretrained(
            settings.MODEL_PATH,
            trust_remote_code=True
        )
        self._model = AutoModelForSeq2SeqLM.from_pretrained(
            settings.MODEL_PATH,
            trust_remote_code=True
        )
        
        # Move to GPU if available
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._model.to(self.device)
        self._model.eval()

        self._loaded = True
        logger.info(f"Model loaded on {self.device} in {time.time()-t0:.1f}s")

    def _chunk_text(self, text: str) -> List[str]:
        if len(text) <= settings.CHUNK_SIZE:
            return [text]

        # Basic sentence splitting
        sentences = text.replace("। ", "।\n").replace(". ", ".\n").split("\n")
        chunks = []
        current = ""

        for sentence in sentences:
            if len(current) + len(sentence) <= settings.CHUNK_SIZE:
                current += sentence + " "
            else:
                if current.strip():
                    chunks.append(current.strip())
                current = sentence + " "

        if current.strip():
            chunks.append(current.strip())

        return chunks

    def translate(self, text: str, source: str = "eng_Latn", target: str = "mar_Deva") -> str:
        if not self._loaded:
            self.load()

        text = text.strip()
        if not text:
            return ""

        chunks = self._chunk_text(text)
        results = []

        for chunk in chunks:
            translated = self._translate_chunk(chunk, source, target)
            results.append(translated)

        return " ".join(results)

    def _translate_chunk(self, text: str, source: str, target: str) -> str:
        # IndicTrans2 expects input in format: "{src_lang} {tgt_lang} {text}"
        tagged_text = f"{source} {target} {text}"
        
        inputs = self._tokenizer(
            tagged_text,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512
        ).to(self.device)

        with torch.no_grad():
            outputs = self._model.generate(
                **inputs,
                max_length=512,
                num_beams=4,
                early_stopping=True,
            )

        translated = self._tokenizer.decode(outputs[0], skip_special_tokens=True)
        return translated

translator = Translator()
