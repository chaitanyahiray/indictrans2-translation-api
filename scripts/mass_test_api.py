import httpx
import time
import json

BASE_URL = "http://127.0.0.1:8000/api/v1"
API_KEY = "dev-key-12345"
HEADERS = {
    "x-api-key": API_KEY,
    "Content-Type": "application/json"
}

def test_single_translation(text, target="mar_Deva"):
    print(f"\n[TEST] Single Translation: '{text[:50]}...' -> {target}")
    t0 = time.time()
    
    payload = {
        "text": text,
        "source": "eng_Latn",
        "target": target
    }
    
    try:
        response = httpx.post(f"{BASE_URL}/translate", json=payload, headers=HEADERS, timeout=60)
        elapsed = time.time() - t0
        
        if response.status_code == 200:
            data = response.json()
            print(f"Status: SUCCESS")
            print(f"Time Taken: {elapsed:.3f}s")
            print(f"Cached: {data['cached']}")
            print(f"Result: {data['translated'][:100]}...")
        else:
            print(f"Status: FAILED ({response.status_code})")
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Error connecting to API: {str(e)}")

def test_batch_translation(texts, target="hin_Deva"):
    print(f"\n[TEST] Batch Translation ({len(texts)} items) -> {target}")
    t0 = time.time()
    
    payload = {
        "texts": texts,
        "source": "eng_Latn",
        "target": target
    }
    
    try:
        response = httpx.post(f"{BASE_URL}/translate/batch", json=payload, headers=HEADERS, timeout=120)
        elapsed = time.time() - t0
        
        if response.status_code == 200:
            data = response.json()
            print(f"Status: SUCCESS")
            print(f"Time Taken: {elapsed:.3f}s")
            print(f"Total Results: {data['total']}")
            for i, res in enumerate(data['results']):
                print(f"  Item {i+1}: {res['translated'][:50]}... (Cached: {res['cached']})")
        else:
            print(f"Status: FAILED ({response.status_code})")
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Error connecting to API: {str(e)}")

def test_massive_data():
    print("\n" + "="*50)
    print("RUNNING MASSIVE DATA TEST (Chunking Logic)")
    print("="*50)
    
    # Large paragraph (Approx 1200 characters)
    massive_text = """
The IndicTrans2 model represents a significant milestone in the field of machine translation for Indian languages. 
Developed by AI4Bharat, it is designed to handle the linguistic diversity and complexity of the Indian subcontinent. 
By supporting 22 scheduled Indian languages and leveraging state-of-the-art transformer architectures, 
it provides high-quality translations between English and various Indic scripts. 

The distilled 200M version of the model is specifically optimized for efficiency, allowing it to run on hardware 
with limited resources while maintaining competitive translation quality. This makes it an ideal choice for 
developers building localized applications, educational tools, and communication platforms. 

The integration of MongoDB as a caching layer further enhances the performance of the system. 
By storing frequently translated phrases and paragraphs, the API can serve repeat requests with sub-millisecond 
latency, significantly reducing the computational load on the host machine. 

This build plan focused on creating a robust, production-ready environment on Windows, ensuring that 
all components—from the FastAPI framework to the asynchronous database client—work together seamlessly. 
With features like automatic text chunking, secure API key authentication, and comprehensive logging, 
this translation service is ready to handle real-world traffic and diverse linguistic requirements.
"""
    # Test 1: First time (Model works)
    print("\n--- Phase 1: Initial Translation (Model Inference) ---")
    test_single_translation(massive_text, target="mar_Deva")
    
    # Test 2: Second time (Cache hit)
    print("\n--- Phase 2: Repeat Translation (Cache Hit) ---")
    test_single_translation(massive_text, target="mar_Deva")

if __name__ == "__main__":
    print("INDIC TRANS 2 - API MASS TESTING SUITE")
    
    # 1. Test basic single translation
    test_single_translation("Welcome to our application! We hope you have a great experience.")
    
    # 2. Test batch translation
    test_batch_translation([
        "Save changes",
        "Cancel",
        "Delete account",
        "Settings",
        "Profile updated successfully"
    ], target="hin_Deva")
    
    # 3. Test massive data
    test_massive_data()
