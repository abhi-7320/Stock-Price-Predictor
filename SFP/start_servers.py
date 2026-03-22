import subprocess
import time
import sys
import os

def start_servers():
    base_path = os.getcwd()
    print(f"[INFO] Starting servers in {base_path}")
    
    # Start Backend
    backend_log = open("backend.log", "w")
    print("[INFO] Starting Backend (uvicorn)...")
    try:
        backend_proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"],
            stdout=backend_log,
            stderr=backend_log,
            cwd=base_path
        )
        print(f"[INFO] Backend PID: {backend_proc.pid}")
    except Exception as e:
        print(f"[ERROR] Failed to start backend: {e}")
        return

    # Start Frontend
    frontend_log = open("frontend.log", "w")
    print("[INFO] Starting Frontend (http.server)...")
    try:
        frontend_proc = subprocess.Popen(
            [sys.executable, "-m", "http.server", "8080"],
            stdout=frontend_log,
            stderr=frontend_log,
            cwd=base_path
        )
        print(f"[INFO] Frontend PID: {frontend_proc.pid}")
    except Exception as e:
        print(f"[ERROR] Failed to start frontend: {e}")
        backend_proc.terminate()
        return

    print("[INFO] Both servers started. Waiting for initialization...")
    time.sleep(5)
    
    # Check if they are still running
    if backend_proc.poll() is not None:
        print("[ERROR] Backend exited prematurely. Check backend.log")
    if frontend_proc.poll() is not None:
        print("[ERROR] Frontend exited prematurely. Check frontend.log")
    
    print("[INFO] Setup check complete.")

if __name__ == "__main__":
    start_servers()
