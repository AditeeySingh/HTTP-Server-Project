HTTP Server Project README

OVERVIEW
========
This project implements a multi-threaded HTTP server from scratch using
Python socket programming. The server handles multiple concurrent clients
and supports both HTML serving and binary file transfers.

FEATURES
========
✓ Multi-threaded architecture with thread pool
✓ Binary file transfer (PNG, JPEG, TXT)
✓ JSON POST request handling
✓ Security features (path traversal protection)
✓ Host header validation
✓ HTTP/1.1 keep-alive connections
✓ Comprehensive logging with timestamps
✓ Connection timeout handling
✓ Request size limits (8KB)

SUPPORTED FILE TYPES
====================
HTML files (.html) - Served for browser display
Text files (.txt) - Binary download
Image files (.png, .jpg, .jpeg) - Binary download

SECURITY MEASURES
=================
- Path traversal attack prevention
- Host header validation
- Connection timeout enforcement
- Request size limits
- Proper error handling

TESTING
=======
Use the provided test files to verify:
- HTML page rendering
- Binary file downloads
- JSON POST uploads
- Concurrent connection handling
- Security violation responses

FILE SIZE: This file is approximately 1.2KB for testing purposes.