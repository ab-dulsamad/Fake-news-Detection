import os
import sys
import subprocess
import time
import webbrowser
import socket
from urllib.request import urlopen

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
FRONTEND_INDEX = os.path.join(FRONTEND_DIR, "index.html")

REQUIRED_PACKAGES = [
    "fastapi",
    "uvicorn",
    "scikit-learn",
    "pandas",
    "numpy",
    "beautifulsoup4",
    "requests"
]

def check_and_install_dependencies():
    print("==================================================")
    print(" VERITAS SYSTEM CONFIGURATION - CHECKING DEPENDENCIES ")
    print("==================================================")
    
    missing_packages = []
    for package in REQUIRED_PACKAGES:
        # Map import name to package name if different
        import_name = "bs4" if package == "beautifulsoup4" else package
        try:
            __import__(import_name)
            print(f"[OK] {package} is already installed.")
        except ImportError:
            missing_packages.append(package)
            
    if missing_packages:
        print(f"\nMissing packages: {', '.join(missing_packages)}")
        print("Installing dependencies via pip...")
        try:
            # We explicitly install scikit-learn, pandas, fastapi, etc.
            # Using --quiet to avoid cluttering output
            subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing_packages)
            print("[OK] All missing dependencies successfully installed.")
        except Exception as e:
            print(f"[ERROR] Failed to install dependencies: {e}")
            print("Please run: pip install -r backend/requirements.txt manually.")
            sys.exit(1)
            
    # Check for Deep Learning stack (optional fallback)
    try:
        import torch
        import transformers
        print("[OK] PyTorch & Transformers are installed. Deep Learning module ACTIVE.")
    except ImportError:
        print("\n[INFO] PyTorch and/or Transformers not detected.")
        print("  The application will run in LIGHTWEIGHT Fallback Mode using the Custom ML model.")
        print("  To enable deep learning fact checking, install them via:")
        print("  pip install torch transformers\n")
        
def start_backend_server():
    print("Starting FastAPI Uvicorn Server...")
    
    # We change directory to backend/ so relative imports in app.py work correctly
    cmd = [sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8000", "--reload"]
    
    try:
        # Start server in background
        server_process = subprocess.Popen(
            cmd,
            cwd=BACKEND_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        return server_process
    except Exception as e:
        print(f"[ERROR] Failed to start backend server: {e}")
        sys.exit(1)

def wait_for_server(timeout=15):
    print("Waiting for API server to initialize on http://127.0.0.1:8000...")
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            # Ping status endpoint
            with urlopen("http://127.0.0.1:8000/api/status", timeout=1) as response:
                if response.status == 200:
                    print("[OK] API Server is online!")
                    return True
        except Exception:
            # Server not ready yet
            time.sleep(0.5)
            
    print("[ERROR] Timeout waiting for server to start. Check if port 8000 is occupied.")
    return False

def launch_frontend():
    print(f"Launching frontend dashboard: {FRONTEND_INDEX}")
    if os.path.exists(FRONTEND_INDEX):
        webbrowser.open(f"file:///{FRONTEND_INDEX.replace(os.sep, '/')}")
    else:
        print(f"[ERROR] Frontend entrypoint not found at: {FRONTEND_INDEX}")

def main():
    check_and_install_dependencies()
    
    server_process = start_backend_server()
    
    # Start a thread to read and print server logs to console to help the user debug
    import threading
    def log_reader(proc):
        while proc.poll() is None:
            line = proc.stdout.readline()
            if line:
                print(f"[API SERVER] {line.strip()}")
                
    log_thread = threading.Thread(target=log_reader, args=(server_process,), daemon=True)
    log_thread.start()
    
    if wait_for_server():
        launch_frontend()
        print("\n==================================================")
        print(" VERITAS SUITE RUNNING SUCCESSFUL ")
        print(" Press Ctrl+C in this console to terminate server.")
        print("==================================================")
        
        try:
            # Keep main script alive
            while server_process.poll() is None:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nShutting down backend server...")
            server_process.terminate()
            try:
                server_process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                server_process.kill()
            print("Cleanup finished. Goodbye!")
    else:
        server_process.terminate()
        sys.exit(1)

if __name__ == "__main__":
    main()
