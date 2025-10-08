#!/usr/bin/env python3
# Multi-threaded HTTP Server module

import socket
import threading
import queue
import sys
import os
import json
import time
import hashlib
import urllib.parse
from datetime import datetime
from pathlib import Path


class ThreadPool:

    def __init__(self, max_threads=10):
        self.max_threads = max_threads
        self.threads = []
        self.connection_queue = queue.Queue()
        self.shutdown_event = threading.Event()
        self.active_connections = 0
        self.lock = threading.Lock()

        # Start worker threads
        for i in range(max_threads):
            thread = threading.Thread(target=self._worker, name=f"Thread-{i+1}")
            thread.daemon = True
            thread.start()
            self.threads.append(thread)

    def _worker(self):
        while not self.shutdown_event.is_set():
            try:
                client_socket, client_addr = self.connection_queue.get(timeout=1)
                if client_socket is None:  # Shutdown signal
                    break

                with self.lock:
                    self.active_connections += 1

                self._log(f"[{threading.current_thread().name}] Connection from {client_addr[0]}:{client_addr[1]}")

                # Handle the connection
                server = HTTPServer.get_instance()
                server.handle_client(client_socket, client_addr)

                with self.lock:
                    self.active_connections -= 1

            except queue.Empty:
                continue
            except Exception as e:
                self._log(f"[{threading.current_thread().name}] Error: {e}")
                with self.lock:
                    self.active_connections -= 1

    def submit(self, client_socket, client_addr):
        if self.connection_queue.qsize() >= 50:  # Connection queue limit
            self._log("Warning: Connection queue full, rejecting connection")
            try:
                response = "HTTP/1.1 503 Service Unavailable\r\nRetry-After: 5\r\n\r\n"
                client_socket.send(response.encode())
            finally:
                client_socket.close()
            return False

        if self.connection_queue.qsize() > 0:
            self._log("Warning: Thread pool saturated, queuing connection")

        self.connection_queue.put((client_socket, client_addr))
        return True

    def get_status(self):
        with self.lock:
            return {
                'active': self.active_connections,
                'total': self.max_threads,
                'queued': self.connection_queue.qsize()
            }

    def shutdown(self):
        self.shutdown_event.set()
        # Send shutdown signals to all threads
        for _ in self.threads:
            self.connection_queue.put((None, None))

        # Wait for threads to finish
        for thread in self.threads:
            thread.join(timeout=2)

    @staticmethod
    def _log(message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] {message}")


class HTTPRequest:

    def __init__(self, raw_data):
        self.raw_data = raw_data
        self.method = None
        self.path = None
        self.version = None
        self.headers = {}
        self.body = b""
        self.valid = False

        self._parse()

    def _parse(self):
        try:
            # Split headers and body
            if b"\r\n\r\n" in self.raw_data:
                headers_data, body_data = self.raw_data.split(b"\r\n\r\n", 1)
                self.body = body_data
            else:
                headers_data = self.raw_data

            headers_text = headers_data.decode('utf-8', errors='ignore')
            lines = headers_text.split('\r\n')

            if not lines:
                return

            # Parse request line
            request_line = lines[0].strip()
            parts = request_line.split(' ')

            if len(parts) != 3:
                return

            self.method, self.path, self.version = parts

            # Parse headers
            for line in lines[1:]:
                if ':' in line:
                    key, value = line.split(':', 1)
                    self.headers[key.strip().lower()] = value.strip()

            # Handle POST body length
            if self.method == 'POST' and 'content-length' in self.headers:
                content_length = int(self.headers['content-length'])
                while len(self.body) < content_length:
                    # Need to read more data - this is handled by the server
                    break

            self.valid = True

        except Exception as e:
            HTTPServer._log(f"Request parsing error: {e}")

    def is_valid(self):
        return self.valid


class HTTPResponse:

    def __init__(self, status_code=200, status_text="OK"):
        self.status_code = status_code
        self.status_text = status_text
        self.headers = {
            'Date': self._get_date_header(),
            'Server': 'Multi-threaded HTTP Server',
            'Connection': 'keep-alive'
        }
        self.body = b""

    def set_header(self, key, value):
        self.headers[key] = value

    def set_body(self, body):
        if isinstance(body, str):
            self.body = body.encode('utf-8')
        else:
            self.body = body
        self.headers['Content-Length'] = str(len(self.body))

    def build(self):
        response = f"HTTP/1.1 {self.status_code} {self.status_text}\r\n"

        for key, value in self.headers.items():
            response += f"{key}: {value}\r\n"

        response += "\r\n"

        return response.encode('utf-8') + self.body

    @staticmethod
    def _get_date_header():
        return datetime.utcnow().strftime("%a, %d %b %Y %H:%M:%S GMT")


class HTTPServer:

    _instance = None

    def __init__(self, host='127.0.0.1', port=8080, max_threads=10):
        self.host = host
        self.port = port
        self.max_threads = max_threads
        self.socket = None
        self.thread_pool = None
        self.resources_dir = Path('resources')
        self.uploads_dir = self.resources_dir / 'uploads'
        self.running = False

        # Ensure directories exist
        self.uploads_dir.mkdir(parents=True, exist_ok=True)

        # Connection tracking for keep-alive
        self.connections = {}
        self.connection_lock = threading.Lock()

        HTTPServer._instance = self

    @classmethod
    def get_instance(cls):
        return cls._instance

    def start(self):
        try:
            # Create and configure socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind((self.host, self.port))
            self.socket.listen(50)  # Queue size of 50 as required

            self.running = True

            # Initialize thread pool
            self.thread_pool = ThreadPool(self.max_threads)

            self._log(f"HTTP Server started on http://{self.host}:{self.port}")
            self._log(f"Thread pool size: {self.max_threads}")
            self._log(f"Serving files from '{self.resources_dir}' directory")
            self._log("Press Ctrl+C to stop the server")

            # Start status monitoring thread
            status_thread = threading.Thread(target=self._status_monitor, daemon=True)
            status_thread.start()

            # Accept connections
            while self.running:
                try:
                    client_socket, client_addr = self.socket.accept()

                    # Submit to thread pool
                    if not self.thread_pool.submit(client_socket, client_addr):
                        continue

                except socket.error:
                    if self.running:
                        self._log("Socket error occurred")
                    break
                except KeyboardInterrupt:
                    self._log("\nShutdown requested by user")
                    break

        except Exception as e:
            self._log(f"Server error: {e}")
        finally:
            self.stop()

    def stop(self):
        self.running = False

        if self.thread_pool:
            self._log("Shutting down thread pool...")
            self.thread_pool.shutdown()

        if self.socket:
            self.socket.close()

        self._log("HTTP Server stopped")

    def handle_client(self, client_socket, client_addr):
        client_socket.settimeout(30)  # 30 second timeout
        connection_count = 0
        max_requests = 100

        try:
            while connection_count < max_requests and self.running:
                # Receive request
                raw_data = self._receive_request(client_socket)
                if not raw_data:
                    break

                connection_count += 1

                # Parse request
                request = HTTPRequest(raw_data)

                if not request.is_valid():
                    self._send_error(client_socket, 400, "Bad Request")
                    break

                self._log(f"[{threading.current_thread().name}] Request: {request.method} {request.path} {request.version}")

                # Security validations
                security_response = self._validate_security(request)
                if security_response:
                    client_socket.send(security_response.build())
                    if security_response.status_code == 403:
                        break  # Close connection on security violation
                    continue

                # Route request
                response = self._route_request(request)

                # Set connection header based on request and limits
                if request.headers.get('connection', '').lower() == 'close' or connection_count >= max_requests:
                    response.set_header('Connection', 'close')
                    should_close = True
                else:
                    response.set_header('Connection', 'keep-alive')
                    response.set_header('Keep-Alive', f'timeout=30, max={max_requests - connection_count}')
                    should_close = False

                # Send response
                try:
                    client_socket.send(response.build())
                    self._log(f"[{threading.current_thread().name}] Response: {response.status_code} {response.status_text} ({len(response.body)} bytes transferred)")
                except socket.error as e:
                    self._log(f"[{threading.current_thread().name}] Send error: {e}")
                    break

                if should_close:
                    self._log(f"[{threading.current_thread().name}] Connection: close")
                    break
                else:
                    self._log(f"[{threading.current_thread().name}] Connection: keep-alive")

        except socket.timeout:
            self._log(f"[{threading.current_thread().name}] Connection timeout")
        except Exception as e:
            self._log(f"[{threading.current_thread().name}] Client handling error: {e}")
        finally:
            try:
                client_socket.close()
            except:
                pass

    def _receive_request(self, client_socket):
        try:
            # Receive initial data
            data = client_socket.recv(8192)
            if not data:
                return None

            # Check if we have complete headers
            if b"\r\n\r\n" not in data:
                # Need more data for headers
                while b"\r\n\r\n" not in data:
                    more_data = client_socket.recv(4096)
                    if not more_data:
                        return data
                    data += more_data

            # Check if we need to receive body (for POST)
            headers_part = data.split(b"\r\n\r\n")[0].decode('utf-8', errors='ignore')
            content_length = 0

            for line in headers_part.split('\r\n'):
                if line.lower().startswith('content-length:'):
                    content_length = int(line.split(':', 1)[1].strip())
                    break

            if content_length > 0:
                body_start = data.find(b"\r\n\r\n") + 4
                current_body_length = len(data) - body_start

                # Receive remaining body data
                while current_body_length < content_length:
                    more_data = client_socket.recv(min(4096, content_length - current_body_length))
                    if not more_data:
                        break
                    data += more_data
                    current_body_length += len(more_data)

            return data

        except Exception as e:
            self._log(f"Error receiving request: {e}")
            return None

    def _validate_security(self, request):
        # Host header validation
        host_header = request.headers.get('host', '')

        if not host_header:
            self._log(f"[{threading.current_thread().name}] Security violation: Missing Host header")
            return HTTPResponse(400, "Bad Request")

        # Validate host matches server
        expected_hosts = [
            f"{self.host}:{self.port}",
            f"localhost:{self.port}",
            f"127.0.0.1:{self.port}"
        ]

        if host_header not in expected_hosts:
            self._log(f"[{threading.current_thread().name}] Security violation: Host mismatch - {host_header}")
            return HTTPResponse(403, "Forbidden")

        self._log(f"[{threading.current_thread().name}] Host validation: {host_header} ✓")

        # Path traversal protection
        if self._is_path_traversal(request.path):
            self._log(f"[{threading.current_thread().name}] Security violation: Path traversal attempt - {request.path}")
            return HTTPResponse(403, "Forbidden")

        return None

    def _is_path_traversal(self, path):
        # Decode URL encoding
        decoded_path = urllib.parse.unquote(path)

        # Check for dangerous patterns
        dangerous_patterns = [
            '..',
            '//',
            '\\',
            '../',
            '..\\',
            '/./',
            '\\.\\',
        ]

        for pattern in dangerous_patterns:
            if pattern in decoded_path:
                return True

        # Check if path starts with /
        if not decoded_path.startswith('/'):
            return True

        # Resolve path and ensure it stays within resources
        try:
            requested_path = (self.resources_dir / decoded_path[1:]).resolve()
            return not str(requested_path).startswith(str(self.resources_dir.resolve()))
        except:
            return True

    def _route_request(self, request):
        if request.method == 'GET':
            return self._handle_get(request)
        elif request.method == 'POST':
            return self._handle_post(request)
        else:
            return HTTPResponse(405, "Method Not Allowed")

    def _handle_get(self, request):
        # Handle root path
        if request.path == '/' or request.path == '':
            request.path = '/index.html'

        # Remove leading slash
        file_path = request.path[1:] if request.path.startswith('/') else request.path
        full_path = self.resources_dir / file_path

        # Check if file exists
        if not full_path.exists() or not full_path.is_file():
            return HTTPResponse(404, "Not Found")

        # Get file extension
        file_ext = full_path.suffix.lower()

        # Determine content type and handling
        if file_ext == '.html':
            return self._serve_html_file(full_path)
        elif file_ext in ['.txt', '.png', '.jpg', '.jpeg']:
            return self._serve_binary_file(full_path)
        else:
            return HTTPResponse(415, "Unsupported Media Type")

    def _serve_html_file(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            response = HTTPResponse(200, "OK")
            response.set_header('Content-Type', 'text/html; charset=utf-8')
            response.set_body(content)

            return response

        except Exception as e:
            self._log(f"Error serving HTML file: {e}")
            return HTTPResponse(500, "Internal Server Error")

    def _serve_binary_file(self, file_path):
        try:
            with open(file_path, 'rb') as f:
                content = f.read()

            file_size = len(content)
            filename = file_path.name

            self._log(f"[{threading.current_thread().name}] Sending binary file: {filename} ({file_size} bytes)")

            response = HTTPResponse(200, "OK")
            response.set_header('Content-Type', 'application/octet-stream')
            response.set_header('Content-Disposition', f'attachment; filename="{filename}"')
            response.body = content
            response.headers['Content-Length'] = str(file_size)

            return response

        except Exception as e:
            self._log(f"Error serving binary file: {e}")
            return HTTPResponse(500, "Internal Server Error")

    def _handle_post(self, request):
        # Check content type
        content_type = request.headers.get('content-type', '')

        if content_type != 'application/json':
            return HTTPResponse(415, "Unsupported Media Type")

        # Parse JSON
        try:
            json_data = json.loads(request.body.decode('utf-8'))
        except json.JSONDecodeError:
            return HTTPResponse(400, "Bad Request")

        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_id = hashlib.md5(str(time.time()).encode()).hexdigest()[:4]
        filename = f"upload_{timestamp}_{random_id}.json"

        # Save file
        try:
            file_path = self.uploads_dir / filename
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, indent=2)

            # Prepare response
            response_data = {
                "status": "success",
                "message": "File created successfully",
                "filepath": f"/uploads/{filename}"
            }

            response = HTTPResponse(201, "Created")
            response.set_header('Content-Type', 'application/json')
            response.set_body(json.dumps(response_data))

            self._log(f"[{threading.current_thread().name}] File created: {filename}")

            return response

        except Exception as e:
            self._log(f"Error saving file: {e}")
            return HTTPResponse(500, "Internal Server Error")

    def _send_error(self, client_socket, status_code, status_text):
        response = HTTPResponse(status_code, status_text)
        response.set_body(f"<h1>{status_code} {status_text}</h1>")
        response.set_header('Content-Type', 'text/html')

        try:
            client_socket.send(response.build())
        except:
            pass

    def _status_monitor(self):
        while self.running:
            time.sleep(30)  # Check every 30 seconds
            if self.running and self.thread_pool:
                status = self.thread_pool.get_status()
                if status['active'] > 0 or status['queued'] > 0:
                    self._log(f"Thread pool status: {status['active']}/{status['total']} active, {status['queued']} queued")

    @staticmethod
    def _log(message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] {message}")


def main():
    # Parse command line arguments
    host = '127.0.0.1'
    port = 8080
    max_threads = 10

    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print("Invalid port number")
            sys.exit(1)

    if len(sys.argv) > 2:
        host = sys.argv[2]

    if len(sys.argv) > 3:
        try:
            max_threads = int(sys.argv[3])
        except ValueError:
            print("Invalid thread pool size")
            sys.exit(1)

    # Create and start server
    server = HTTPServer(host, port, max_threads)

    try:
        server.start()
    except KeyboardInterrupt:
        print("\nShutting down server...")
    except Exception as e:
        print(f"Server error: {e}")
    finally:
        server.stop()


if __name__ == "__main__":
    main()
