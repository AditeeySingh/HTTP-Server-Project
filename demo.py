#!/usr/bin/env python3
# Demo script for HTTP server features

import requests
import json
import time
import threading
from datetime import datetime

def demo_get_requests():
    
    print("\n📄 GET Request Demonstrations")
    print("-" * 40)

    base_url = "http://localhost:8080"

    # Test HTML pages
    pages = ["/", "/about.html", "/contact.html"]
    for page in pages:
        try:
            response = requests.get(f"{base_url}{page}", timeout=5)
            print(f"✅ {page} → Status: {response.status_code}, Size: {len(response.content)} bytes")
        except Exception as e:
            print(f"❌ {page} → Error: {e}")

    # Test binary downloads
    files = ["/sample.txt", "/logo.png", "/photo.jpg"]
    for file in files:
        try:
            response = requests.get(f"{base_url}{file}", timeout=5)
            print(f"✅ {file} → Status: {response.status_code}, Size: {len(response.content)} bytes")

            # Check Content-Disposition header
            if 'Content-Disposition' in response.headers:
                print(f"   📎 {response.headers['Content-Disposition']}")
        except Exception as e:
            print(f"❌ {file} → Error: {e}")

def demo_post_requests():
    
    print("\n📝 POST Request Demonstrations")
    print("-" * 40)

    base_url = "http://localhost:8080"

    # Test various JSON payloads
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
    print("-" * 40)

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
            status_match = response.status_code == test['expected']
            status_symbol = "✅" if status_match else "❌"
            print(f"{status_symbol} {test['description']} → Expected: {test['expected']}, Got: {response.status_code}")
        except Exception as e:
            print(f"❌ {test['description']} → Error: {e}")

def demo_concurrent_requests():
    
    print("\n🔄 Concurrent Request Demonstrations")
    print("-" * 40)

    base_url = "http://localhost:8080"
    num_requests = 10
    results = []
    results_lock = threading.Lock()

    def make_request(request_id):
        try:
            start_time = time.time()
            response = requests.get(f"{base_url}/", timeout=10)
            end_time = time.time()

            with results_lock:
                results.append({
                    'id': request_id,
                    'status': response.status_code,
                    'time': end_time - start_time,
                    'size': len(response.content)
                })
        except Exception as e:
            with results_lock:
                results.append({
                    'id': request_id,
                    'status': 'Error',
                    'time': 0,
                    'size': 0,
                    'error': str(e)
                })

    print(f"Sending {num_requests} concurrent requests...")
    start_time = time.time()

    threads = []
    for i in range(num_requests):
        thread = threading.Thread(target=make_request, args=(i+1,))
        thread.start()
        threads.append(thread)

    for thread in threads:
        thread.join()

    end_time = time.time()
    total_time = end_time - start_time

    # Analyze results
    successful = [r for r in results if r['status'] == 200]
    failed = [r for r in results if r['status'] != 200]

    print(f"\nResults:")
    print(f"✅ Successful: {len(successful)}/{num_requests}")
    print(f"❌ Failed: {len(failed)}/{num_requests}")
    print(f"⏱️  Total time: {total_time:.2f}s")

    if successful:
        avg_response_time = sum(r['time'] for r in successful) / len(successful)
        print(f"📊 Average response time: {avg_response_time:.3f}s")

def main():
    
    print("🚀 HTTP Server Feature Demonstration")
    print("=" * 50)
    print("Make sure the server is running on localhost:8080")
    print("Start the server with: python server.py")

    input("\nPress Enter to start demonstrations...")

    try:
        # Check if server is running
        response = requests.get("http://localhost:8080/", timeout=2)
        print("✅ Server is running and responding")
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        print("Please make sure the server is running on localhost:8080")
        return

    # Run demonstrations
    demo_get_requests()
    demo_post_requests()
    demo_error_handling()
    demo_concurrent_requests()

    print("\n🎉 Demo completed successfully!")
    print("Check the server logs to see detailed request handling information.")

if __name__ == "__main__":
    main()
