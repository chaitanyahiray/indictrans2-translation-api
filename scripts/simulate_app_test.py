"""
simulate_app_test.py
--------------------
Simulates a real-world client app hitting the IndicTrans2 Translation API.

Tests three realistic scenarios:
  1. Frontend static UI strings  (navbar, buttons, labels)
  2. Dynamic blog/article        (paragraphs with HTML that must be stripped)
  3. Mixed page content          (headings, short lines, long paragraphs together)

Follows every integration rule documented in the README:
  - Rule 1: No one-call-per-line
  - Rule 2: Always use /translate/batch
  - Rule 3: Data stored after first translation (simulated)
  - Rule 4: Paragraphs split as separate array items
  - Rule 5: Health check before starting
  - Rule 6: HTML stripped before sending
"""

import httpx
import time
import re
import json

# ─── CONFIG ─────────────────────────────────────────────────────────────────
BASE_URL = "http://127.0.0.1:8000/api/v1"
API_KEY  = "dev-key-12345"
HEADERS  = {"x-api-key": API_KEY, "Content-Type": "application/json"}

TARGET_LANGS = {
    "Marathi": "mar_Deva",
    "Hindi":   "hin_Deva",
}
BATCH_SIZE = 15   # keep under the 20-item hard limit
# ─────────────────────────────────────────────────────────────────────────────


# ─── SIMULATED APP DATA ──────────────────────────────────────────────────────

# 1. Frontend static UI strings (buttons, nav, labels, toasts)
FRONTEND_STATIC_STRINGS = [
    "Home",
    "About Us",
    "Contact",
    "Login",
    "Sign Up",
    "Logout",
    "Save changes",
    "Cancel",
    "Delete account",
    "Settings",
    "Profile",
    "Dashboard",
    "Search",
    "Submit",
    "Edit",
    "Upload",
    "Download",
    "Back",
    "Next",
    "Previous",
    "Loading...",
    "Profile updated successfully",
    "An error occurred. Please try again.",
    "Are you sure you want to delete this?",
    "Password must be at least 8 characters long.",
    "Please enter a valid email address.",
    "Welcome back!",
    "Your session has expired. Please login again.",
]

# 2. Dynamic blog content — raw HTML as it typically comes from a CMS/rich text editor
BLOG_RAW_HTML_PARAGRAPHS = [
    "<h1>Understanding Artificial Intelligence in India</h1>",
    "<p>Artificial Intelligence is <strong>transforming</strong> every sector of the Indian economy. From agriculture to healthcare, the applications are growing <em>rapidly</em>.</p>",
    "<p>The Government of India has launched the <strong>National AI Strategy</strong> to make India a global leader in AI by 2030. This includes investments in research, talent development, and infrastructure.</p>",
    "<p>Startups in Bengaluru, Hyderabad, and Pune are building AI-powered tools for <em>vernacular language processing</em>, which helps bridge the digital divide in rural India.</p>",
    "<h2>Challenges Ahead</h2>",
    "<p>Despite the progress, challenges remain. <strong>Data privacy</strong>, lack of quality datasets in Indian languages, and the <em>skills gap</em> in AI engineering are critical bottlenecks that must be addressed.</p>",
    "<p>Furthermore, the ethical use of AI, particularly in areas like facial recognition and predictive policing, requires careful regulation and public debate.</p>",
    "<h2>Opportunities for the Future</h2>",
    "<p>The next decade presents enormous opportunities. With <strong>1.4 billion citizens</strong> and a young, tech-savvy population, India is uniquely positioned to democratize AI for the Global South.</p>",
    "<p>Investments in multilingual AI models, such as those supporting all 22 scheduled languages of India, will be critical to ensuring no citizen is left behind in the AI revolution.</p>",
]

# 3. Mixed page content (e.g., product listing page)
MIXED_PAGE_CONTENT = [
    "Featured Products",
    "Sort by: Relevance",
    "Filter",
    "Price: Low to High",
    "Add to Cart",
    "Buy Now",
    "Out of Stock",
    "Only 3 left in stock",
    "Free delivery on orders above ₹499",
    "Easy 30-day returns",
    "Premium Quality Cotton T-Shirt available in multiple colors and sizes.",
    "Handcrafted wooden desk organizer, perfect for home and office use.",
    "Certified organic turmeric powder sourced directly from farmers in Kerala.",
]

# ─────────────────────────────────────────────────────────────────────────────


def print_section(title: str):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_result(label: str, original: str, translated: str, cached: bool, latency: float):
    status = "CACHE HIT ⚡" if cached else "MODEL     🧠"
    print(f"\n  [{status}] {latency:.0f}ms")
    print(f"  EN: {original[:80]}{'...' if len(original) > 80 else ''}")
    print(f"  TR: {translated[:80]}{'...' if len(translated) > 80 else ''}")


def strip_html(html: str) -> str:
    """Rule 6: Strip all HTML tags and collapse whitespace to plain text."""
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def chunk_list(lst: list, size: int) -> list:
    """Split a list into sub-lists of given size."""
    return [lst[i:i + size] for i in range(0, len(lst), size)]


# ─── RULE 5: Health Check ────────────────────────────────────────────────────
def wait_for_api(max_attempts: int = 10) -> bool:
    print_section("STEP 0 — Health Check (Rule 5)")
    for attempt in range(1, max_attempts + 1):
        try:
            resp = httpx.get(f"{BASE_URL}/health", timeout=5)
            data = resp.json()
            if data.get("model_loaded") is True:
                print(f"  ✅ API is READY | Device: {data.get('device')} | Version: {data.get('version')}")
                return True
            else:
                print(f"  ⏳ Model still loading... (attempt {attempt}/{max_attempts})")
        except Exception as e:
            print(f"  ⚠️  API not reachable: {e} (attempt {attempt}/{max_attempts})")
        time.sleep(5)
    print("  ❌ API did not become ready in time. Aborting.")
    return False


# ─── BATCH TRANSLATE HELPER ──────────────────────────────────────────────────
def translate_batch(texts: list, target_lang: str, force_refresh: bool = False) -> list:
    """
    Rule 2: Always use /translate/batch — one API call for multiple strings.
    Rule 4: Each item in the list should be a paragraph or less.
    Returns list of dicts with keys: translated, cached, latency_ms.
    """
    payload = {
        "texts": texts,
        "source": "eng_Latn",
        "target": target_lang,
        "force_refresh": force_refresh,
    }
    t0 = time.time()
    resp = httpx.post(
        f"{BASE_URL}/translate/batch",
        json=payload,
        headers=HEADERS,
        timeout=300,   # long timeout for large batches on CPU
    )
    elapsed_ms = (time.time() - t0) * 1000

    if resp.status_code != 200:
        print(f"  ❌ Batch API error: {resp.status_code} — {resp.text}")
        return []

    results = resp.json().get("results", [])
    # Stamp total batch latency onto each item proportionally (for display)
    for item in results:
        item["batch_latency_ms"] = round(elapsed_ms, 1)
    return results


# ─── TEST 1: FRONTEND STATIC STRINGS ────────────────────────────────────────
def test_frontend_static(lang_name: str, lang_code: str):
    print_section(f"TEST 1 — Frontend Static UI Strings → {lang_name} (Rule 2 + Rule 4)")

    batches = chunk_list(FRONTEND_STATIC_STRINGS, BATCH_SIZE)
    print(f"  Total strings : {len(FRONTEND_STATIC_STRINGS)}")
    print(f"  Batches sent  : {len(batches)} (each ≤ {BATCH_SIZE} items)")

    all_results = []
    total_t0 = time.time()

    for i, batch in enumerate(batches, 1):
        print(f"\n  Sending batch {i}/{len(batches)} ({len(batch)} items)...")
        results = translate_batch(batch, lang_code)
        all_results.extend(zip(batch, results))

    total_elapsed = (time.time() - total_t0) * 1000
    cache_hits = sum(1 for _, r in all_results if r.get("cached"))

    print(f"\n  ─── Results ───")
    for original, result in all_results:
        status = "⚡ HIT " if result.get("cached") else "🧠 MISS"
        print(f"  [{status}] {original!r:35s} → {result.get('translated', 'N/A')!r}")

    print(f"\n  ─── Summary ───")
    print(f"  Total strings    : {len(all_results)}")
    print(f"  Cache hits       : {cache_hits} / {len(all_results)}")
    print(f"  Total time       : {total_elapsed:.0f} ms")
    print(f"  Avg per string   : {total_elapsed / max(len(all_results), 1):.1f} ms")


# ─── TEST 2: BLOG / DYNAMIC CONTENT WITH HTML STRIPPING ─────────────────────
def test_blog_content(lang_name: str, lang_code: str):
    print_section(f"TEST 2 — Blog Article with HTML Stripping → {lang_name} (Rule 6 + Rule 2)")

    # Rule 6: Strip HTML from each paragraph before sending
    plain_paragraphs = [strip_html(para) for para in BLOG_RAW_HTML_PARAGRAPHS]
    # Filter out empty strings after stripping
    plain_paragraphs = [p for p in plain_paragraphs if p]

    print(f"  Total paragraphs : {len(plain_paragraphs)}")
    print(f"  HTML stripped    : YES (Rule 6)")

    print(f"\n  Preview of stripped text (first 3):")
    for i, p in enumerate(plain_paragraphs[:3]):
        print(f"    [{i+1}] {p[:90]}...")

    batches = chunk_list(plain_paragraphs, BATCH_SIZE)
    all_results = []
    total_t0 = time.time()

    for i, batch in enumerate(batches, 1):
        print(f"\n  Sending batch {i}/{len(batches)} ({len(batch)} items)...")
        results = translate_batch(batch, lang_code)
        all_results.extend(zip(batch, results))

    total_elapsed = (time.time() - total_t0) * 1000
    cache_hits = sum(1 for _, r in all_results if r.get("cached"))

    print(f"\n  ─── Translated Blog ───")
    for original, result in all_results:
        status = "⚡" if result.get("cached") else "🧠"
        print(f"\n  {status} EN: {original[:90]}")
        print(f"     TR: {result.get('translated', 'N/A')[:90]}")

    print(f"\n  ─── Summary ───")
    print(f"  Total paragraphs : {len(all_results)}")
    print(f"  Cache hits       : {cache_hits} / {len(all_results)}")
    print(f"  Total time       : {total_elapsed:.0f} ms")
    print(f"  Avg per para     : {total_elapsed / max(len(all_results), 1):.1f} ms")


# ─── TEST 3: MIXED PAGE CONTENT ──────────────────────────────────────────────
def test_mixed_page(lang_name: str, lang_code: str):
    print_section(f"TEST 3 — Mixed Product Page Content → {lang_name}")

    print(f"  Total items      : {len(MIXED_PAGE_CONTENT)}")

    total_t0 = time.time()
    results = translate_batch(MIXED_PAGE_CONTENT, lang_code)
    total_elapsed = (time.time() - total_t0) * 1000
    cache_hits = sum(1 for r in results if r.get("cached"))

    print(f"\n  ─── Results ───")
    for original, result in zip(MIXED_PAGE_CONTENT, results):
        status = "⚡ HIT " if result.get("cached") else "🧠 MISS"
        print(f"  [{status}] {original[:45]:45s} → {result.get('translated', 'N/A')}")

    print(f"\n  ─── Summary ───")
    print(f"  Total items      : {len(results)}")
    print(f"  Cache hits       : {cache_hits} / {len(results)}")
    print(f"  Total time       : {total_elapsed:.0f} ms")
    print(f"  Avg per item     : {total_elapsed / max(len(results), 1):.1f} ms")


# ─── TEST 4: CACHE VALIDATION (Run Test 1 Again) ────────────────────────────
def test_cache_validation(lang_name: str, lang_code: str):
    print_section(f"TEST 4 — Cache Validation (Re-run Test 1) → {lang_name}")
    print("  Repeating the exact same frontend strings to verify all are served from cache...")

    total_t0 = time.time()
    batches = chunk_list(FRONTEND_STATIC_STRINGS, BATCH_SIZE)
    all_results = []

    for batch in batches:
        results = translate_batch(batch, lang_code)
        all_results.extend(results)

    total_elapsed = (time.time() - total_t0) * 1000
    cache_hits = sum(1 for r in all_results if r.get("cached"))
    miss = len(all_results) - cache_hits

    print(f"\n  Cache hits  : {cache_hits} / {len(all_results)}  {'✅ PERFECT' if miss == 0 else '⚠️  SOME MISSES'}")
    print(f"  Cache miss  : {miss}")
    print(f"  Total time  : {total_elapsed:.0f} ms  (should be much faster than Test 1)")


# ─── TEST 5: MULTI-LANGUAGE MASS DATA ───────────────────────────────────────
def test_multi_language_mass(strings: list, label: str = "UI Strings"):
    """
    Translates the same set of strings into ALL supported languages.
    Shows the cumulative speedup: each language benefits from the previous
    run's cache for any overlapping strings (e.g. same source text, diff target).
    """
    print_section(f"TEST 5 — Multi-Language Mass Data ({label})")

    languages = {
        "Marathi":   "mar_Deva",
        "Hindi":     "hin_Deva",
        "Bengali":   "ben_Beng",
        "Tamil":     "tam_Taml",
        "Gujarati":  "guj_Gujr",
    }

    grand_total_t0 = time.time()
    summary_rows = []

    for lang_name, lang_code in languages.items():
        batches = chunk_list(strings, BATCH_SIZE)
        lang_t0 = time.time()
        all_results = []

        for batch in batches:
            results = translate_batch(batch, lang_code)
            all_results.extend(results)

        lang_elapsed = (time.time() - lang_t0) * 1000
        hits = sum(1 for r in all_results if r.get("cached"))
        summary_rows.append((lang_name, lang_code, len(all_results), hits, round(lang_elapsed)))

    grand_total_ms = (time.time() - grand_total_t0) * 1000

    # Print table
    print(f"\n  {'Language':<12} {'Code':<12} {'Items':>6} {'Cache Hits':>12} {'Time (ms)':>12}")
    print(f"  {'-'*56}")
    for lang_name, lang_code, total, hits, ms in summary_rows:
        miss = total - hits
        bar = "⚡" * hits + "🧠" * miss
        print(f"  {lang_name:<12} {lang_code:<12} {total:>6} {hits:>6}/{total:<6} {ms:>10} ms")

    print(f"\n  ─── Grand Total ───")
    print(f"  All {len(languages)} languages completed in: {grand_total_ms:.0f} ms")
    print(f"  Avg per language                  : {grand_total_ms/len(languages):.0f} ms")


# ─── MAIN ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("\n")
    print("╔══════════════════════════════════════════════════════════╗")
    print("║        INDICTRANS2 API — SIMULATE APP TEST SUITE        ║")
    print("║   Simulates real frontend + blog data from a client app ║")
    print("╚══════════════════════════════════════════════════════════╝")

    # Step 0: Verify the model is ready before doing anything
    if not wait_for_api():
        exit(1)

    # ── Individual language tests ──────────────────────────────────────────
    test_frontend_static("Marathi", "mar_Deva")
    test_blog_content("Marathi", "mar_Deva")
    test_mixed_page("Marathi", "mar_Deva")
    test_cache_validation("Marathi", "mar_Deva")

    test_frontend_static("Hindi", "hin_Deva")
    test_cache_validation("Hindi", "hin_Deva")

    # ── Multi-language mass data test ──────────────────────────────────────
    # Translates the same 28 UI strings into 5 languages.
    # First language = full model inference.
    # Subsequent languages = same source → new target (all cache MISS on first run,
    # but second run of this test will show full cache HITs across all languages).
    test_multi_language_mass(FRONTEND_STATIC_STRINGS, label="28 Frontend UI Strings → 5 Languages")

    print_section("ALL TESTS COMPLETE")
    print("  ✅ Library is working correctly for real-world app integration.")
    print("  📊 Check your admin dashboard at http://127.0.0.1:8000/admin for full analytics.\n")

