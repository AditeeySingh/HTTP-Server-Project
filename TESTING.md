# HTTP Server Testing Guide

This guide provides comprehensive instructions for testing all aspects of the multi-threaded HTTP server implementation.

Note: these instructions are intentionally concise — I wrote them as a quick checklist while developing the server. Tweak paths/ports to match your environment.

## 🧪 Testing Overview

The server includes multiple testing approaches:
1. **Automated Test Suite** (`test_client.py`)
2. **Interactive Demo** (`demo.py`) 
3. **Manual Testing** (curl commands)
4. **Load Testing** (concurrent connections)

## 🔧 Prerequisites

### Starting the Server
```bash
# Navigate to project directory
cd http_server_project

# Start server with default settings
python server.py

# Or with custom settings
python server.py 8000 0.0.0.0 20  # port, host, max_threads
```

### Verify Server is Running
```bash
curl -I http://localhost:8080/
# Should return: HTTP/1.1 200 OK
```

## 🤖 Automated Testing

### Full Test Suite
```bash
python test_client.py
```

**What it tests:**
- ✅ HTML file serving (GET /, /about.html, /contact.html)
- ✅ Binary file downloads (PNG, JPEG, TXT files)
- ✅ File integrity verification (checksum comparison)
- ✅ JSON POST uploads with various payloads
- ✅ Error handling (404, 415, 405, 400, 403)
- ✅ Security violations (path traversal, host validation)
- ✅ Concurrent connections (5 simultaneous requests)
- ✅ Performance metrics and timing

### Expected Output
```
🚀 Starting HTTP Server Test Suite
==================================================

📄 Testing HTML File Serving:
✅ GET / - Root path serves index.html (Expected: 200, Got: 200)
✅ GET /about.html - About page (Expected: 200, Got: 200)
...

📊 TEST REPORT
==================================================
Total Tests: 25
Passed: 25 ✅
Failed: 0 ❌
Success Rate: 100.0%
```

## 🎭 Interactive Demo

### Running the Demo
```bash
# Requires requests library: pip install requests
python demo.py
```

**Features demonstrated:**
- GET request examples with response analysis
- POST request examples with various JSON payloads
- Error handling with expected status codes
- Concurrent request performance testing

## 🧪 Manual Testing

### Basic GET Requests

#### HTML Pages
```bash
# Home page
curl http://localhost:8080/
curl -I http://localhost:8080/  # Headers only

# Other pages
curl http://localhost:8080/about.html
curl http://localhost:8080/contact.html

# Verbose output for debugging
curl -v http://localhost:8080/about.html
```

#### Binary File Downloads
```bash
# Download text file
curl -O http://localhost:8080/sample.txt
ls -la sample.txt  # Check file was downloaded

# Download images
curl -O http://localhost:8080/logo.png
curl -O http://localhost:8080/photo.jpg

# Check downloaded file integrity
md5sum resources/logo.png logo.png  # Should match
```

### POST Requests

#### Valid JSON Upload
```bash
curl -X POST http://localhost:8080/upload \
  -H "Content-Type: application/json" \
  -d '{"test": "data", "timestamp": "2024-03-15", "numbers": [1,2,3]}'

# Check created file
ls -la resources/uploads/
cat resources/uploads/upload_*.json
```

#### Complex JSON
```bash
curl -X POST http://localhost:8080/upload \
  -H "Content-Type: application/json" \
  -d '{
    "user": "test_user",
    "actions": ["login", "view", "download"],
    "metadata": {
      "browser": "curl",
      "timestamp": "2024-03-15T10:30:00Z"
    },
    "data": [
      {"id": 1, "value": "test1"},
      {"id": 2, "value": "test2"}
    ]
  }'
```

### Error Testing

#### File Not Found (404)
```bash
curl -I http://localhost:8080/nonexistent.html
# Expected: HTTP/1.1 404 Not Found
```

#### Unsupported Media Type (415)
```bash
curl -I http://localhost:8080/test.xml
# Expected: HTTP/1.1 415 Unsupported Media Type
```

#### Method Not Allowed (405)
```bash
curl -X PUT http://localhost:8080/index.html
# Expected: HTTP/1.1 405 Method Not Allowed

curl -X DELETE http://localhost:8080/sample.txt
# Expected: HTTP/1.1 405 Method Not Allowed
```

#### Bad Request (400)
```bash
# Invalid JSON in POST
curl -X POST http://localhost:8080/upload \
  -H "Content-Type: application/json" \
  -d '{"invalid": json}'
# Expected: HTTP/1.1 400 Bad Request

# Missing Host header (requires telnet or raw socket)
```

#### Security Violations (403)
```bash
# Path traversal attempts
curl -I "http://localhost:8080/../etc/passwd"
curl -I "http://localhost:8080/../../etc/hosts"  
curl -I "http://localhost:8080/.././../config"
# All should return: HTTP/1.1 403 Forbidden

# Invalid host header
curl -H "Host: malicious.com" http://localhost:8080/
# Expected: HTTP/1.1 403 Forbidden
```

### Keep-Alive Connection Testing

```bash
# Test persistent connections
curl -v -H "Connection: keep-alive" http://localhost:8080/
# Look for: Connection: keep-alive in response

# Test connection close
curl -v -H "Connection: close" http://localhost:8080/
# Look for: Connection: close in response
```

## 🚀 Load Testing

### Concurrent Connections
```bash
# 5 simultaneous requests
for i in {1..5}; do 
  curl http://localhost:8080/ &
done
wait

# 10 simultaneous downloads
for i in {1..10}; do 
  curl -o "sample_$i.txt" http://localhost:8080/sample.txt &
done
wait
```

### Stress Testing
```bash
# High concurrency test (use with caution)
for i in {1..50}; do 
  curl -s http://localhost:8080/ > /dev/null &
done
wait

# Monitor server logs during test
# Should see thread pool status messages
```

### Large File Testing
```bash
# Test large text file download
curl -o large_download.txt http://localhost:8080/large_sample.txt

# Verify integrity
diff resources/large_sample.txt large_download.txt
# Should show no differences
```

## 📊 Performance Testing

### Response Time Measurement
```bash
# Measure response time
time curl -s http://localhost:8080/ > /dev/null

# Multiple requests with timing
for i in {1..10}; do 
  echo "Request $i:"
  time curl -s http://localhost:8080/ > /dev/null
done
```

### Throughput Testing
```bash
# Test requests per second (requires apache bench)
ab -n 100 -c 10 http://localhost:8080/

# Test with file downloads
ab -n 50 -c 5 http://localhost:8080/sample.txt
```

## 🔍 Server Monitoring

### Log Analysis
Monitor server logs for:
- Connection establishment and closure
- Request processing details  
- File transfer progress
- Thread pool status
- Security violations
- Error conditions

### Expected Log Patterns
```
[2024-03-15 10:30:00] HTTP Server started on http://127.0.0.1:8080
[2024-03-15 10:30:15] [Thread-1] Connection from 127.0.0.1:54321
[2024-03-15 10:30:15] [Thread-1] Request: GET /logo.png HTTP/1.1
[2024-03-15 10:30:15] [Thread-1] Host validation: localhost:8080 ✓
[2024-03-15 10:30:15] [Thread-1] Sending binary file: logo.png (1247 bytes)
[2024-03-15 10:30:15] [Thread-1] Response: 200 OK (1247 bytes transferred)
[2024-03-15 10:30:15] [Thread-1] Connection: keep-alive
```

## ✅ Test Checklist

### Basic Functionality
- [ ] Server starts without errors
- [ ] Default port (8080) accessible
- [ ] Root path (/) serves index.html
- [ ] HTML files render in browser
- [ ] Binary files download correctly
- [ ] POST uploads create files
- [ ] JSON parsing works correctly

### Error Handling
- [ ] 404 for missing files
- [ ] 405 for unsupported methods
- [ ] 415 for unsupported file types
- [ ] 400 for malformed requests
- [ ] 403 for security violations

### Security Features
- [ ] Path traversal blocked
- [ ] Host header validation works
- [ ] Security events logged
- [ ] No unauthorized file access

### Performance
- [ ] Multiple concurrent connections handled
- [ ] Keep-alive connections work
- [ ] Thread pool operates correctly
- [ ] Large files transfer without issues
- [ ] Memory usage remains stable

### Protocol Compliance
- [ ] HTTP/1.1 responses formatted correctly
- [ ] Proper headers included
- [ ] Content-Length calculated correctly
- [ ] Connection management working
- [ ] Status codes appropriate

## 🐛 Troubleshooting

### Common Issues

**Server won't start:**
- Check if port is already in use: `netstat -an | grep 8080`
- Try different port: `python server.py 8081`
- Check file permissions

**Connection refused:**
- Verify server is running: `ps aux | grep python`
- Check firewall settings
- Confirm correct host/port

**Files not found:**
- Verify resources directory exists
- Check file permissions
- Ensure correct file paths

**Test failures:**
- Check server logs for errors
- Verify test client connectivity
- Compare expected vs actual responses
- Review security settings

### Debugging Tips
1. Use `-v` flag with curl for verbose output
2. Monitor server logs in real-time
3. Check file permissions and ownership
4. Test with different browsers/clients
5. Verify network connectivity
6. Use packet capture tools if needed

---

**Remember**: Always stop the server gracefully with Ctrl+C to ensure proper cleanup of threads and sockets.
