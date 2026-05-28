import time
import logging
import torch
from concurrent.futures import ThreadPoolExecutor
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from app.config import settings
from typing import List

logger = logging.getLogger(__name__)

# Single shared thread pool — keeps one thread alive for the model
# so the FastAPI async event loop is never blocked by heavy inference
_executor = ThreadPoolExecutor(max_workers=1)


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

        # ── Load model & tokenizer ────────────────────────────────────────
        self._tokenizer = AutoTokenizer.from_pretrained(
            settings.MODEL_PATH,
            trust_remote_code=True
        )
        self._model = AutoModelForSeq2SeqLM.from_pretrained(
            settings.MODEL_PATH,
            trust_remote_code=True
        )

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._model.to(self.device)
        self._model.eval()

        # ── torch.compile (PyTorch 2.0+) ─────────────────────────────────
        # Compiles the model's forward pass into optimised native kernels.
        # Gives ~10–30% speedup on CPU with zero quality impact.
        # Falls back silently if compilation is not supported.
        try:
            self._model = torch.compile(self._model, backend="inductor", mode="reduce-overhead")
            logger.info("torch.compile() applied — model forward pass is optimised")
        except Exception as e:
            logger.warning(f"torch.compile() not applied (skipping): {e}")

        self._loaded = True
        logger.info(f"Model loaded on {self.device} in {time.time()-t0:.1f}s")

    # ── Helpers ───────────────────────────────────────────────────────────

    def _chunk_text(self, text: str) -> List[str]:
        """Split long text into sentence-level chunks."""
        if len(text) <= settings.CHUNK_SIZE:
            return [text]

        sentences = text.replace("। ", "।\n").replace(". ", ".\n").split("\n")
        chunks, current = [], ""

        for sentence in sentences:
            if len(current) + len(sentence) <= settings.CHUNK_SIZE:
                current += sentence + " "
            else:
                if current.strip():
                    chunks.append(current.strip())
                current = sentence + " "

        if current.strip():
            chunks.append(current.strip())

        return chunks if chunks else [text]

    def _compute_max_new_tokens(self, input_len: int) -> int:
        """
        Dynamic output budget.
        Indian scripts expand ~1.3–1.5x vs English character count.
        Add a small buffer and cap at 512.
        """
        return min(int(input_len * 1.5) + 32, 512)

    # ── Single text ───────────────────────────────────────────────────────

    def _translate_chunk(self, text: str, source: str, target: str) -> str:
        """
        Translate one chunk with greedy decoding (num_beams=1).
        Uses inference_mode for minimal Python overhead vs no_grad.
        """
        tagged = f"{source} {target} {text}"
        max_new = self._compute_max_new_tokens(len(tagged))

        inputs = self._tokenizer(
            tagged,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512
        ).to(self.device)

        with torch.inference_mode():          # lighter than no_grad
            outputs = self._model.generate(
                **inputs,
                max_new_tokens=max_new,
                num_beams=1,                  # greedy — 2-3x faster than beam=4
                do_sample=False,
            )

        return self._tokenizer.decode(outputs[0], skip_special_tokens=True)

    def translate(self, text: str, source: str = "eng_Latn", target: str = "mar_Deva") -> str:
        """
        Translate text, chunking if necessary.
        Synchronous — always call via run_in_executor from async routes.
        """
        if not self._loaded:
            self.load()

        text = text.strip()
        if not text:
            return ""

        chunks = self._chunk_text(text)
        return " ".join(self._translate_chunk(c, source, target) for c in chunks)

    # ── Batch inference ───────────────────────────────────────────────────

    def translate_batch_native(self, texts: List[str], source: str, target: str) -> List[str]:
        """
        True batched inference — one model forward pass for all texts.

        Optimisations applied:
        1. Sort by length before batching → reduces padding tokens → less
           wasted compute.  Results are reordered back to original order.
        2. torch.inference_mode instead of no_grad → lower Python overhead.
        3. Dynamic max_new_tokens based on actual longest input length.
        """
        if not self._loaded:
            self.load()
        if not texts:
            return []

        # ── 1. Sort by length to minimise padding waste ───────────────────
        indexed = sorted(enumerate(texts), key=lambda x: len(x[1]))
        original_indices = [i for i, _ in indexed]
        sorted_texts = [t.strip() for _, t in indexed]

        # Tag each text with language codes
        tagged = [f"{source} {target} {t}" for t in sorted_texts]

        max_input_len = max(len(t) for t in tagged)
        max_new = self._compute_max_new_tokens(max_input_len)

        inputs = self._tokenizer(
            tagged,
            return_tensors="pt",
            padding=True,           # pad all to same length in the batch
            truncation=True,
            max_length=512
        ).to(self.device)

        # ── 2. Single forward pass with inference_mode ────────────────────
        with torch.inference_mode():
            outputs = self._model.generate(
                **inputs,
                max_new_tokens=max_new,
                num_beams=1,
                do_sample=False,
            )

        sorted_results = [
            self._tokenizer.decode(out, skip_special_tokens=True)
            for out in outputs
        ]

        # ── 3. Restore original order ─────────────────────────────────────
        results = [""] * len(texts)
        for original_i, translated in zip(original_indices, sorted_results):
            results[original_i] = translated

        return results


# Global singleton instance
translator = Translator()
