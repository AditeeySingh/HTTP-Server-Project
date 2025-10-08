#!/usr/bin/env python3
# Server runner script

import subprocess
import sys
import os

def main():
    print("Multi-threaded HTTP Server Runner")
    print("=" * 40)
    print("1. Default configuration (localhost:8080, 10 threads)")
    print("2. Custom port")
    print("3. External access (0.0.0.0)")
    print("4. High concurrency (20 threads)")
    print("5. Custom configuration")
    print("0. Exit")

    while True:
        choice = input("\nSelect option (0-5): ").strip()

        if choice == "0":
            print("Goodbye!")
            break
        elif choice == "1":
            run_server()
        elif choice == "2":
            port = input("Enter port number (default 8080): ").strip()
            if not port:
                port = "8080"
            run_server([port])
        elif choice == "3":
            run_server(["8080", "0.0.0.0"])
        elif choice == "4":
            run_server(["8080", "127.0.0.1", "20"])
        elif choice == "5":
            port = input("Port (default 8080): ").strip() or "8080"
            host = input("Host (default 127.0.0.1): ").strip() or "127.0.0.1"
            threads = input("Max threads (default 10): ").strip() or "10"
            run_server([port, host, threads])
        else:
            print("Invalid option. Please try again.")

def run_server(args=None):
    if args is None:
        args = []

    try:
        cmd = [sys.executable, "server.py"] + args
        print(f"Starting server with: {' '.join(cmd)}")
        print("Press Ctrl+C to stop the server")
        subprocess.run(cmd, cwd=os.path.dirname(os.path.abspath(__file__)))
    except KeyboardInterrupt:
        print("\nServer stopped.")
    except FileNotFoundError:
        print("Error: server.py not found in current directory")
    except Exception as e:
        print(f"Error starting server: {e}")

if __name__ == "__main__":
    main()
