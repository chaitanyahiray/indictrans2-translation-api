# 🚀 Developer Guide & API Rules

This document contains everything you need to know to consume the **IndicTrans2 Translation API** correctly. The AI translation model has specific constraints; following these rules ensures your applications remain ultra-fast, and that the translation engine doesn't crash from overload.

---

## 1. 🔑 Environment & Authentication

To call the API, you must include the API key in the request headers. 
Ask your DevOps/Admin for the `API_KEY` and the server's `BASE_URL`.

**Required Header:**
```json
{
  "x-api-key": "your_secret_production_api_key",
  "Content-Type": "application/json"
}
```

---

## 2. 🌐 Supported Languages (Flores-200)

The API strictly requires standard **Flores-200** language codes for the `source` and `target` fields:

*   **English**: `eng_Latn`
*   **Hindi**: `hin_Deva`
*   **Marathi**: `mar_Deva`
*   **Bengali**: `ben_Beng`
*   **Tamil**: `tam_Taml`
*   **Telugu**: `tel_Telu`
*   **Gujarati**: `guj_Gujr`
*   **Kannada**: `kan_Knda`
*   **Malayalam**: `mal_Mlym`
*   **Punjabi**: `pan_Guru`

---

## 3. ⚡ The 6 Golden Integration Rules

> [!CAUTION]
> **Performance Warning**: The AI model has a **fixed warm-up cost per inference call**, regardless of text length. If you do not follow these rules (especially Rule 1 and 2), your API responses will be severely delayed.

### ✅ Rule 1: Always wait for `/health` before translating
The model takes 15–30 seconds to load into memory when the VM starts. Always poll `GET /api/v1/health` until `model_loaded` is `true` before sending translation requests.

### ❌ Rule 2: NEVER fire one API call per line/string
If your blog has 30 lines and you fire 30 individual `/translate` requests, the model must warm up 30 times sequentially. This will take ~60 seconds and block other users.

### ✅ Rule 3: Always use `/translate/batch`
Batch your texts and send them in a single array. 15 strings sent in one batch take almost the same time as 1 string.
*Maximum batch size is 20 items.*

### ✅ Rule 4: Split long content (Chunking)
When using the batch endpoint, ensure each item in your `texts` array is a **single paragraph or less** (under 400 characters). Do not send an entire article as a single array item.

### ✅ Rule 5: Translate-Once, Store locally
Never call the API while an end-user is waiting for a page to load. 
- **Static UI**: Translate on build or app startup.
- **Dynamic Blogs**: Translate when the admin clicks "Publish" in the CMS, and save the translated content to your database. Serve it directly to visitors from your database.

### ❌ Rule 6: NEVER send raw HTML tags
The translation model only understands plain text. If you send `<p>Hello <b>World</b></p>`, the model will try to translate the tags as if they were words, corrupting the output. **You must extract raw text before sending.**

---

## 4. 🧩 Advanced: How to Translate Rich Text (HTML) safely

If your CMS contains rich text (HTML), you cannot simply strip HTML, translate it, and then lose your formatting (bolding, links, tables).

**Best Practice Implementation (Using Virtual DOM in Node.js):**
1. Use `JSDOM` to parse the HTML string.
2. Recursively extract all raw text nodes (`nodeType === 3`).
3. Send those text nodes in batches of 15 to `/translate/batch`.
4. Re-inject the translated text back into the virtual DOM nodes.
5. Serialize the HTML back to a string.

**Example Node.js Code:**
```typescript
import { JSDOM } from 'jsdom';

// 1. Initialize DOM
const dom = new JSDOM(`<!DOCTYPE html><body>${rawHtml}</body>`);

// 2. Extract Text Nodes (excluding scripts/styles)
const textNodes = [];
function extractTextNodes(node) {
  if (node.nodeName === 'SCRIPT' || node.nodeName === 'STYLE') return;
  if (node.nodeType === 3 && node.textContent.trim().length > 0) {
    textNodes.push(node);
  }
  node.childNodes.forEach(extractTextNodes);
}
extractTextNodes(dom.window.document.body);

// 3. Batch translate the node values
const stringsToTranslate = textNodes.map(n => n.textContent);
// -> Send `stringsToTranslate` to /api/v1/translate/batch

// 4. Re-inject translations
translatedStrings.forEach((translatedText, i) => {
  textNodes[i].textContent = translatedText; 
});

// 5. Get perfectly translated HTML with formatting preserved
const finalHtml = dom.window.document.body.innerHTML;
```

---

## 5. 📡 API Reference

### Health Check
`GET /api/v1/health`
**Response:**
```json
{
  "status": "ok",
  "model_loaded": true,
  "device": "cpu",
  "version": "1.0.0"
}
```

### Batch Translation (Highly Recommended)
`POST /api/v1/translate/batch`
**Request Body:**
```json
{
  "texts": [
    "Welcome to our platform.",
    "Please check your dashboard for updates."
  ],
  "source": "eng_Latn",
  "target": "hin_Deva"
}
```
**Response:**
```json
{
  "results": [
    {
      "translated": "हमारे मंच पर आपका स्वागत है।",
      "source": "eng_Latn",
      "target": "hin_Deva",
      "cached": true,
      "model_version": "dist-200M-v1"
    },
    ...
  ],
  "total": 2
}
```

### Single String Translation
`POST /api/v1/translate`
**Request Body:**
```json
{
  "text": "Welcome to our application!",
  "source": "eng_Latn",
  "target": "mar_Deva"
}
```
**Response:**
```json
{
  "translated": "आमच्या ऍप्लिकेशनमध्ये आपले स्वागत आहे!",
  "source": "eng_Latn",
  "target": "mar_Deva",
  "cached": false,
  "model_version": "dist-200M-v1"
}
```
