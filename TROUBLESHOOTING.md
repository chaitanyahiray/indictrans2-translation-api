# 🛠️ Troubleshooting & Known Errors

This document logs known issues, compatibility bugs, and common deployment errors encountered when setting up the IndicTrans2 API, along with their tested solutions.

---

## 1. 🐛 AI4Bharat Tokenizer `kwargs` Bug

**Error:**
```text
TypeError: transformers.tokenization_utils.PreTrainedTokenizer.__init__() got multiple values for keyword argument 'src_vocab_file'
```

**Cause:**
The custom AI4Bharat tokenizer script (`tokenization_indictrans.py`) explicitly passes `src_vocab_file` and `tgt_vocab_file` while simultaneously passing `**kwargs` that contain the same variables from `tokenizer_config.json`. In Python, unpacking duplicate keyword arguments causes an immediate crash.

**Fix:**
We have patched this automatically in `scripts/download_model.py`. The script will pop those duplicate variables from the downloaded `tokenizer_config.json` before the tokenizer initializes. Ensure you use our `download_model.py` script instead of manually downloading the weights.

---

## 2. 🐛 Transformers Missing Modules

**Error 1:** `ModuleNotFoundError: No module named 'transformers.onnx'`
**Error 2:** `ModuleNotFoundError: No module named 'transformers.modeling_attn_mask_utils'`

**Cause:**
The AI4Bharat codebase on HuggingFace is caught in a specific PyTorch dependency trap:
*   In `transformers >= 4.40.0`, the `transformers.onnx` module was permanently deleted.
*   In `transformers <= 4.35.0`, the `transformers.modeling_attn_mask_utils` module did not exist yet.

**Fix:**
You must strictly install a version between `4.36` and `4.39`. We have locked the version to the exact "Golden Version" in our dependencies:
```bash
pip install "transformers==4.39.3"
```

---



*Note: If you are hosted on AWS, GCP, Azure, or DigitalOcean, you will also need to log into your cloud provider dashboard and add an "Inbound Rule" allowing TCP Port 8000 in your Security Groups.*
