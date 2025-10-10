import requests
import json
import time
import threading
from datetime import datetime

def demo_get_requests():
    print("\n📄 GET Request Demonstrations")
    print("-" * 50)

    base_url = "http://localhost:8080"
    pages = ["/", "/about.html", "/contact.html"]

    for page in pages:
        try:
            response = requests.get(f"{base_url}{page}", timeout=5)
            print(f"✅ {page} → Status: {response.status_code}, Size: {len(response.content)} bytes")
        except Exception as e:
            print(f"❌ {page} → Error: {e}")

    files = ["/sample.txt", "/logo.png", "/photo.jpg"]
    for file in files:
        try:
            response = requests.get(f"{base_url}{file}", timeout=5)
            print(f"✅ {file} → Status: {response.status_code}, Size: {len(response.content)} bytes")
            if 'Content-Disposition' in response.headers:
                print(f"   📎 {response.headers['Content-Disposition']}")
        except Exception as e:
            print(f"❌ {file} → Error: {e}")

def demo_post_requests():
    print("\n📝 POST Request Demonstrations")
    print("-" * 50)

    base_url = "http://localhost:8080"
    test_cases = [
        {
            "name": "Simple JSON",
            "data": {"message": "Hello World!", "timestamp": datetime.now().isoformat()}
        },
        {
            "name": "Complex JSON",
            "data": {
                "user": "demo_user",
                "actions": ["login", "view_page", "download_file"],
                "metadata": {
                    "browser": "Python-requests",
                    "ip": "127.0.0.1",
                    "timestamp": datetime.now().isoformat()
                },
                "numbers": [1, 2, 3, 4, 5]
            }
        },
        {
            "name": "Large JSON",
            "data": {
                "dataset": [{"id": i, "value": f"item_{i}", "active": i % 2 == 0} for i in range(100)],
                "summary": "Test dataset with 100 items"
            }
        }
    ]

    for test_case in test_cases:
        try:
            response = requests.post(
                f"{base_url}/upload",
                json=test_case["data"],
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            print(f"✅ {test_case['name']} → Status: {response.status_code}")

            if response.status_code == 201:
                result = response.json()
                print(f"   📁 File created: {result.get('filepath', 'Unknown')}")
        except Exception as e:
            print(f"❌ {test_case['name']} → Error: {e}")

def demo_error_handling():
    print("\n❌ Error Handling Demonstrations")
    print("-" * 50)

    base_url = "http://localhost:8080"
    error_tests = [
        {"url": "/nonexistent.html", "expected": 404, "description": "File not found"},
        {"url": "/test.xml", "expected": 415, "description": "Unsupported file type"},
        {"url": "/../etc/passwd", "expected": 403, "description": "Path traversal"},
        {"url": "/./././../config", "expected": 403, "description": "Complex path traversal"}
    ]

    for test in error_tests:
        try:
            response = requests.get(f"{base_url}{test['url']}", timeout=5)
            match = response.status_code == test['expected']
            symbol = "✅" if match else "❌"
            print(f"{symbol} {test['description']} → Expected: {test['expected']}, Got: {response.status_code}")
        except Exception as e:
            print(f"❌ {test['description']} → Error: {e}")

def demo_concurrent_requests():
    print("\n🔄 Concurrent Request Demonstrations")
    print("-" * 50)

    base_url = "http://localhost:8080"
    num_requests = 10
    results = []
    lock = threading.Lock()

    def make_request(req_id):
        try:
            start = time.time()
            response = requests.get(f"{base_url}/", timeout=10)
            end = time.time()
            with lock:
                results.append({
                    "id": req_id,
                    "status": response.status_code,
                    "time": end - start,
                    "size": len(response.content)
                })
        except Exception as e:
            with lock:
                results.append({
                    "id": req_id,
                    "status": "Error",
                    "time": 0,
                    "size": 0,
                    "error": str(e)
                })

    print(f"Sending {num_requests} concurrent requests...")
    threads = []
    start_all = time.time()

    for i in range(num_requests):
        t = threading.Thread(target=make_request, args=(i + 1,))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

    total_time = time.time() - start_all
    successful = [r for r in results if r['status'] == 200]
    failed = [r for r in results if r['status'] != 200]

    print("\nResults:")
    print(f"✅ Successful: {len(successful)}/{num_requests}")
    print(f"❌ Failed: {len(failed)}/{num_requests}")
    print(f"⏱️  Total time: {total_time:.2f}s")

    if successful:
        avg_time = sum(r['time'] for r in successful) / len(successful)
        print(f"📊 Average response time: {avg_time:.3f}s")

def main():
    print("🚀 HTTP Server Feature Demonstration")
    print("=" * 50)
    print("Ensure the server is running on localhost:8080")
    print("To start the server: python server.py")

    input("\nPress Enter to start demonstrations...")

    try:
        response = requests.get("http://localhost:8080/", timeout=2)
        print("✅ Server is running and responding")
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        print("Please make sure the server is running on localhost:8080")
        return

    demo_get_requests()
    demo_post_requests()
    demo_error_handling()
    demo_concurrent_requests()

    print("\n🎉 Demo completed successfully!")
    print("Check server logs for detailed request-handling information.")

if __name__ == "__main__":
    main()
