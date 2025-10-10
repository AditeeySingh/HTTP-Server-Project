# Multi-threaded HTTP Server

A from-scratch implementation of a multi-threaded HTTP server using Python socket programming, designed to handle concurrent connections with advanced features and security measures.

## 🎯 Project Overview

This project implements a fully-featured HTTP server that demonstrates:
- **Multi-threading architecture** with configurable thread pool
- **Binary file transfer** capabilities for images and documents
- **JSON POST request processing** with file creation
- **Security features** including path traversal protection and host validation
- **HTTP/1.1 compliance** with connection persistence (keep-alive)
- **Comprehensive logging** with timestamps and thread tracking

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- No additional dependencies required (uses only standard library)

### Installation
1. Clone or download the project files
2. Navigate to the project directory
```bash
cd http_server_project
```

### Running the Server
```bash
# Default configuration (localhost:8080, 10 threads)
python server.py

# Custom configuration
python server.py [port] [host] [max_threads]

# Examples:
python server.py 8000                    # Port 8000, default host and threads
python server.py 8000 0.0.0.0          # Port 8000, all interfaces
python server.py 8000 0.0.0.0 20       # Port 8000, all interfaces, 20 threads
```

### Testing the Server
```bash
# Run comprehensive test suite
python test_client.py

# Manual testing with curl
curl http://localhost:8080/              # Get home page
curl http://localhost:8080/sample.txt    # Download text file
curl -O http://localhost:8080/logo.png   # Download image

# POST request test
curl -X POST http://localhost:8080/upload \
  -H "Content-Type: application/json" \
  -d '{"test": "data", "timestamp": "2024-03-15"}'
```

## 📁 Project Structure

```
http_server_project/
├── server.py              # Main HTTP server implementation
├── test_client.py         # Comprehensive test suite
├── README.md             # This file
├── requirements.txt      # Python dependencies (none required)
└── resources/           # Static files directory
    ├── index.html       # Homepage
    ├── about.html       # About page
    ├── contact.html     # Contact/testing page
    ├── sample.txt       # Sample text file
    ├── readme.txt       # Documentation text
    ├── large_sample.txt # Large text file for testing
    ├── logo.png         # Sample PNG image
    ├── photo.jpg        # Sample JPEG image
    ├── logo(1mb).png    # Sample PNG image >1Mb
    ├── photo1.jpg       # Sample JPEG image
    └── uploads/         # Directory for POST uploads
```

## 🔧 Features

### Core HTTP Server Features
- ✅ **TCP Socket Communication** - Low-level socket programming
- ✅ **HTTP/1.1 Protocol Support** - Proper request/response handling
- ✅ **Multi-threaded Architecture** - Configurable thread pool (default: 10)
- ✅ **Connection Management** - Keep-alive support with timeouts
- ✅ **Request Size Limits** - 8KB maximum request size
- ✅ **Connection Queue** - Handles up to 50 pending connections

### File Serving Capabilities
- ✅ **HTML File Serving** - Direct browser rendering
- ✅ **Binary File Downloads** - Images (PNG, JPEG) and text files
- ✅ **Content-Type Handling** - Proper MIME types and headers
- ✅ **File Integrity** - Binary mode reading preserves data
- ✅ **Download Headers** - Content-Disposition for file downloads

### POST Request Processing
- ✅ **JSON Data Handling** - Parse and validate JSON payloads
- ✅ **File Creation** - Save uploads with unique timestamps
- ✅ **Content-Type Validation** - Only accepts application/json
- ✅ **Error Handling** - Proper HTTP status codes for errors

### Security Measures
- ✅ **Path Traversal Protection** - Prevents directory traversal attacks
- ✅ **Host Header Validation** - Validates request host headers
- ✅ **Request Sanitization** - URL decoding and path canonicalization
- ✅ **Connection Limits** - Maximum requests per connection (100)
- ✅ **Security Logging** - Logs security violations

### Logging & Monitoring
- ✅ **Comprehensive Logging** - Timestamps, thread names, request details
- ✅ **Thread Pool Monitoring** - Active/queued connection status
- ✅ **File Transfer Logging** - Binary transfer progress and sizes
- ✅ **Error Logging** - Detailed error information
- ✅ **Security Event Logging** - Track security violations

## 🌐 Supported HTTP Methods

### GET Requests
| File Type | Content-Type | Behavior |
|-----------|--------------|----------|
| `.html` | `text/html; charset=utf-8` | Render in browser |
| `.txt` | `application/octet-stream` | Download as file |
| `.png` | `application/octet-stream` | Download as file |
| `.jpg/.jpeg` | `application/octet-stream` | Download as file |
| Other | N/A | `415 Unsupported Media Type` |

### POST Requests
- **Endpoint**: `/upload`
- **Content-Type**: `application/json` (required)
- **Response**: `201 Created` with file path
- **File Storage**: `resources/uploads/upload_[timestamp]_[id].json`

## 🔒 Security Features

### Path Traversal Protection
Blocks malicious paths:
- `/../etc/passwd` → `403 Forbidden`
- `/../../sensitive.txt` → `403 Forbidden`
- `//etc/hosts` → `403 Forbidden`

### Host Header Validation
Accepts only valid hosts:
- ✅ `localhost:8080`
- ✅ `127.0.0.1:8080`
- ❌ `evil.com:8080` → `403 Forbidden`
- ❌ Missing host header → `400 Bad Request`

## 📊 HTTP Response Codes

| Code | Status | Description |
|------|--------|-------------|
| 200 | OK | Successful file retrieval |
| 201 | Created | Successful JSON upload |
| 400 | Bad Request | Malformed request or missing Host header |
| 403 | Forbidden | Security violation |
| 404 | Not Found | File doesn't exist |
| 405 | Method Not Allowed | Unsupported HTTP method |
| 415 | Unsupported Media Type | Wrong content type or file type |
| 500 | Internal Server Error | Server-side errors |
| 503 | Service Unavailable | Thread pool exhausted |

## 🧪 Testing

### Automated Testing
The included `test_client.py` performs comprehensive testing:

```bash
python test_client.py
```

**Test Categories:**
- ✅ HTML file serving
- ✅ Binary file downloads
- ✅ File integrity verification (checksum comparison)
- ✅ JSON POST uploads
- ✅ Error handling (404, 415, etc.)
- ✅ Security violations (path traversal, host validation)
- ✅ Concurrent connections
- ✅ Performance metrics

### Manual Testing Commands

**Basic GET requests:**
```bash
curl http://localhost:8080/
curl http://localhost:8080/about.html
curl -v http://localhost:8080/sample.txt
```

**Binary file downloads:**
```bash
curl -O http://localhost:8080/logo.png
curl -O http://localhost:8080/photo.jpg
```

**POST requests:**
```bash
curl -X POST http://localhost:8080/upload \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, World!", "timestamp": "2024-03-15"}'
```

**Concurrent testing:**
```bash
# Test 5 simultaneous connections
for i in {1..5}; do curl http://localhost:8080/ & done; wait
```

**Security testing:**
```bash
curl http://localhost:8080/../etc/passwd  # Should return 403
curl -H "Host: malicious.com" http://localhost:8080/  # Should return 403
```

## 💡 Implementation Details

### Thread Pool Architecture
```python
class ThreadPool:
    - Maintains pool of worker threads
    - Connection queue for pending requests
    - Thread-safe operation with locks
    - Graceful shutdown handling
```

### Binary File Handling
```python
# Files read in binary mode
with open(file_path, 'rb') as f:
    content = f.read()

# Proper headers for downloads
Content-Type: application/octet-stream
Content-Disposition: attachment; filename="file.png"
Content-Length: [file_size]
```

### Connection Management
```python
# Keep-alive support
Connection: keep-alive
Keep-Alive: timeout=30, max=100

# Connection limits enforced
- Maximum 100 requests per connection
- 30-second timeout for idle connections
```

## 🐛 Known Limitations

1. **File Size**: No explicit limit on file uploads (limited by available memory)
2. **MIME Detection**: Simple extension-based content type detection
3. **HTTPS**: No SSL/TLS support (HTTP only)
4. **Compression**: No gzip/deflate compression support
5. **Caching**: No HTTP caching headers implemented
6. **Range Requests**: No support for partial content/resume downloads

## 📝 Logging Output Example

```
[2024-03-15 10:30:00] HTTP Server started on http://127.0.0.1:8080
[2024-03-15 10:30:00] Thread pool size: 10
[2024-03-15 10:30:00] Serving files from 'resources' directory
[2024-03-15 10:30:15] [Thread-1] Connection from 127.0.0.1:54321
[2024-03-15 10:30:15] [Thread-1] Request: GET /logo.png HTTP/1.1
[2024-03-15 10:30:15] [Thread-1] Host validation: localhost:8080 ✓
[2024-03-15 10:30:15] [Thread-1] Sending binary file: logo.png (1247 bytes)
[2024-03-15 10:30:15] [Thread-1] Response: 200 OK (1247 bytes transferred)
[2024-03-15 10:30:15] [Thread-1] Connection: keep-alive
```

## 🤝 Contributing

This is a educational project demonstrating HTTP server implementation. Feel free to:
- Report bugs or issues
- Suggest improvements
- Submit pull requests
- Use as learning material

## 📄 License

This project is created for educational purposes. Feel free to use and modify as needed.

## 🔗 References

- [HTTP/1.1 Specification (RFC 7230-7237)](https://tools.ietf.org/html/rfc7230)
- [Python Socket Programming](https://docs.python.org/3/library/socket.html)
- [Threading in Python](https://docs.python.org/3/library/threading.html)

---

**Author**: Aditeey Singh Jadon
**Date**: October 2025  
**Purpose**: Small educational HTTP server — hand-crafted examples and notes
