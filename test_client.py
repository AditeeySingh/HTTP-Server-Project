#!/usr/bin/env python3
# Test Client for Multi-threaded HTTP Server

import socket
import json
import threading
import time
import hashlib
import os
from datetime import datetime


class HTTPTestClient:
    

    def __init__(self, host='localhost', port=8080):
        self.host = host
        self.port = port
        self.results = []
        self.lock = threading.Lock()

    def test_get_request(self, path, expected_status=200, description=""):
        try:
            # Create socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.host, self.port))

            # Send request
            request = f"GET {path} HTTP/1.1\r\nHost: {self.host}:{self.port}\r\nConnection: close\r\n\r\n"
            sock.send(request.encode())

            # Receive response
            response = b""
            while True:
                data = sock.recv(4096)
                if not data:
                    break
                response += data

            sock.close()

            # Parse response
            if b"\r\n\r\n" in response:
                headers, body = response.split(b"\r\n\r\n", 1)
                status_line = headers.decode().split('\r\n')[0]
                status_code = int(status_line.split()[1])
            else:
                status_code = 0

            # Record result
            with self.lock:
                result = {
                    'test': f'GET {path}',
                    'description': description,
                    'expected': expected_status,
                    'actual': status_code,
                    'passed': status_code == expected_status,
                    'response_size': len(response)
                }
                self.results.append(result)

                status_symbol = "✅" if result['passed'] else "❌"
                print(f"{status_symbol} {result['test']} - {description} (Expected: {expected_status}, Got: {status_code})")

            return status_code == expected_status

        except Exception as e:
            with self.lock:
                result = {
                    'test': f'GET {path}',
                    'description': description,
                    'expected': expected_status,
                    'actual': f'Error: {e}',
                    'passed': False,
                    'response_size': 0
                }
                self.results.append(result)
                print(f"❌ {result['test']} - {description} (Error: {e})")
            return False

    def test_post_request(self, path, json_data, expected_status=201, description=""):
        try:
            # Create socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.host, self.port))

            # Prepare JSON body
            body = json.dumps(json_data).encode()

            # Send request
            request = (
                f"POST {path} HTTP/1.1\r\n"
                f"Host: {self.host}:{self.port}\r\n"
                f"Content-Type: application/json\r\n"
                f"Content-Length: {len(body)}\r\n"
                f"Connection: close\r\n\r\n"
            ).encode() + body

            sock.send(request)

            # Receive response
            response = b""
            while True:
                data = sock.recv(4096)
                if not data:
                    break
                response += data

            sock.close()

            # Parse response
            if b"\r\n\r\n" in response:
                headers, body = response.split(b"\r\n\r\n", 1)
                status_line = headers.decode().split('\r\n')[0]
                status_code = int(status_line.split()[1])
            else:
                status_code = 0

            # Record result
            with self.lock:
                result = {
                    'test': f'POST {path}',
                    'description': description,
                    'expected': expected_status,
                    'actual': status_code,
                    'passed': status_code == expected_status,
                    'response_size': len(response)
                }
                self.results.append(result)

                status_symbol = "✅" if result['passed'] else "❌"
                print(f"{status_symbol} {result['test']} - {description} (Expected: {expected_status}, Got: {status_code})")

            return status_code == expected_status

        except Exception as e:
            with self.lock:
                result = {
                    'test': f'POST {path}',
                    'description': description,
                    'expected': expected_status,
                    'actual': f'Error: {e}',
                    'passed': False,
                    'response_size': 0
                }
                self.results.append(result)
                print(f"❌ {result['test']} - {description} (Error: {e})")
            return False

    def test_security_violation(self, path, expected_status=403, description=""):
        return self.test_get_request(path, expected_status, description)

    def test_concurrent_requests(self, num_requests=5, path="/"):
        print(f"\n🔄 Testing {num_requests} concurrent connections...")

        threads = []
        start_time = time.time()

        def make_request(request_id):
            self.test_get_request(path, 200, f"Concurrent request {request_id}")

        # Start threads
        for i in range(num_requests):
            thread = threading.Thread(target=make_request, args=(i+1,))
            thread.start()
            threads.append(thread)

        # Wait for all threads
        for thread in threads:
            thread.join()

        end_time = time.time()
        print(f"✅ Concurrent test completed in {end_time - start_time:.2f} seconds")

    def test_file_integrity(self, path, description=""):
        try:
            # Create socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.host, self.port))

            # Send request
            request = f"GET {path} HTTP/1.1\r\nHost: {self.host}:{self.port}\r\nConnection: close\r\n\r\n"
            sock.send(request.encode())

            # Receive response
            response = b""
            while True:
                data = sock.recv(4096)
                if not data:
                    break
                response += data

            sock.close()

            # Parse response
            if b"\r\n\r\n" in response:
                headers, body = response.split(b"\r\n\r\n", 1)
                status_line = headers.decode().split('\r\n')[0]
                status_code = int(status_line.split()[1])

                if status_code == 200:
                    # Calculate checksum
                    downloaded_hash = hashlib.md5(body).hexdigest()

                    # Compare with original file if it exists locally
                    local_file_path = f"resources{path}"
                    if os.path.exists(local_file_path):
                        with open(local_file_path, 'rb') as f:
                            original_data = f.read()
                        original_hash = hashlib.md5(original_data).hexdigest()

                        integrity_ok = downloaded_hash == original_hash
                        with self.lock:
                            result = {
                                'test': f'INTEGRITY {path}',
                                'description': description,
                                'expected': 'Match',
                                'actual': 'Match' if integrity_ok else 'Mismatch',
                                'passed': integrity_ok,
                                'response_size': len(body)
                            }
                            self.results.append(result)

                            status_symbol = "✅" if integrity_ok else "❌"
                            print(f"{status_symbol} {result['test']} - {description} (Size: {len(body)} bytes)")

                        return integrity_ok
                    else:
                        print(f"⚠️  {path} - Local file not found for comparison")
                        return True

            return False

        except Exception as e:
            print(f"❌ INTEGRITY {path} - {description} (Error: {e})")
            return False

    def run_all_tests(self):
        print("🚀 Starting HTTP Server Test Suite")
        print("=" * 50)

        # Basic HTML serving tests
        print("\n📄 Testing HTML File Serving:")
        self.test_get_request("/", 200, "Root path serves index.html")
        self.test_get_request("/index.html", 200, "Direct index.html access")
        self.test_get_request("/about.html", 200, "About page")
        self.test_get_request("/contact.html", 200, "Contact page")

        # Binary file download tests
        print("\n📦 Testing Binary File Downloads:")
        self.test_get_request("/sample.txt", 200, "Text file download")
        self.test_get_request("/logo.png", 200, "PNG image download")
        self.test_get_request("/photo.jpg", 200, "JPEG image download")

        # File integrity tests
        print("\n🔍 Testing File Integrity:")
        self.test_file_integrity("/sample.txt", "Text file integrity")
        self.test_file_integrity("/logo.png", "PNG file integrity")
        self.test_file_integrity("/photo.jpg", "JPEG file integrity")

        # POST request tests
        print("\n📝 Testing POST Requests:")
        test_json = {
            "test": "data",
            "timestamp": datetime.now().isoformat(),
            "numbers": [1, 2, 3, 4, 5],
            "nested": {
                "key": "value",
                "boolean": True
            }
        }
        self.test_post_request("/upload", test_json, 201, "Valid JSON upload")

        # Error handling tests
        print("\n❌ Testing Error Handling:")
        self.test_get_request("/nonexistent.html", 404, "File not found")
        self.test_get_request("/test.xml", 415, "Unsupported file type")

        # Security tests
        print("\n🔒 Testing Security Features:")
        self.test_security_violation("/../etc/passwd", 403, "Path traversal attempt")
        self.test_security_violation("/./././../config", 403, "Complex path traversal")
        self.test_security_violation("/../../../etc/hosts", 403, "Deep path traversal")

        # Concurrent connection tests
        self.test_concurrent_requests(5, "/")

        # Generate test report
        self.generate_report()

    def generate_report(self):
        
        print("\n" + "=" * 50)
        print("📊 TEST REPORT")
        print("=" * 50)

        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r['passed'])
        failed_tests = total_tests - passed_tests

        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests} ✅")
        print(f"Failed: {failed_tests} ❌")
        print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%")

        if failed_tests > 0:
            print("\n❌ Failed Tests:")
            for result in self.results:
                if not result['passed']:
                    print(f"  - {result['test']}: {result['description']}")
                    print(f"    Expected: {result['expected']}, Got: {result['actual']}")

        print("\n🎉 Test suite completed!")


def main():
    print("HTTP Server Test Client")
    print("Make sure the server is running on localhost:8080 before starting tests")
    input("Press Enter to start testing...")

    # Create test client
    client = HTTPTestClient()

    # Run all tests
    client.run_all_tests()


if __name__ == "__main__":
    main()
