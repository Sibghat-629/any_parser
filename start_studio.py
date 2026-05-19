#!/usr/bin/env python3
"""
Anyparser Studio launcher script.
Checks dependencies, installs missing packages, and boots up both the FastAPI backend
and Vite React frontend concurrently.
"""

import os
import sys
import subprocess
import time
import threading
from pathlib import Path

if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

def print_banner():
    banner = """
========================================================================
             ✨ ANYPARSER STUDIO PREMIUM DEVELOPMENT SANDBOX ✨
========================================================================
    A premium multi-modal OCR, crawler, and CrewAI agent playground.
========================================================================
"""
    print(banner)

def check_and_install_dependencies():
    print("[Launcher] Checking backend dependencies...")
    required_packages = {
        "fastapi": "fastapi",
        "uvicorn": "uvicorn",
        "multipart": "python-multipart",
        "dotenv": "python-dotenv",
        "llama_parse": "llama-parse",
        "pypdf": "pypdf"
    }
    
    missing_packages = []
    for module_name, pip_name in required_packages.items():
        try:
            # Handle modules with different import vs pip names
            if module_name == "llama_parse":
                import llama_parse
            else:
                __import__(module_name)
        except ImportError:
            missing_packages.append(pip_name)
            
    # Also check if anyparser-core or crewai are installed
    try:
        import anyparser_core
    except ImportError:
        missing_packages.append("anyparser-core")
        
    try:
        import crewai
    except ImportError:
        missing_packages.append("crewai")

    if missing_packages:
        print(f"\n[Launcher] ⚠️ Missing dependencies found: {', '.join(missing_packages)}")
        print("[Launcher] Auto-installing missing packages via pip...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install"] + missing_packages, check=True)
            print("[Launcher] ✅ Dependencies successfully installed!\n")
        except subprocess.CalledProcessError as e:
            print(f"[Launcher] ❌ Installation failed: {str(e)}")
            print("[Launcher] Please install the dependencies manually using poetry or pip.")
    else:
        print("[Launcher] ✅ All dependencies are already met.")

def run_process_in_thread(cmd, cwd, prefix):
    """Run a subprocess and stream its output with a colored prefix."""
    try:
        # Use shell=True for windows command execution
        process = subprocess.Popen(
            cmd,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            shell=True
        )
        
        while True:
            line = process.stdout.readline()
            if not line:
                break
            # Print with prefix
            print(f"{prefix} {line.strip()}")
            
        process.wait()
    except Exception as e:
        print(f"{prefix} ❌ Process failed: {str(e)}")

def main():
    print_banner()
    
    # Check dependencies first
    check_and_install_dependencies()
    
    workspace_root = Path(__file__).parent.absolute()
    backend_dir = workspace_root / "studio" / "backend"
    frontend_dir = workspace_root / "studio" / "frontend"
    
    # Define start commands
    backend_cmd = f'"{sys.executable}" -m uvicorn main:app --host 127.0.0.1 --port 8000'
    frontend_cmd = "npm run dev"
    
    print("\n[Launcher] Launching Anyparser Studio services...")
    
    # Start Backend Thread
    backend_thread = threading.Thread(
        target=run_process_in_thread,
        args=(backend_cmd, backend_dir, "\033[95m[API-Backend]\033[0m"),
        daemon=True
    )
    
    # Start Frontend Thread
    frontend_thread = threading.Thread(
        target=run_process_in_thread,
        args=(frontend_cmd, frontend_dir, "\033[96m[Vite-React]\033[0m"),
        daemon=True
    )
    
    backend_thread.start()
    time.sleep(2) # Give FastAPI a moment to bind to port 8000
    
    frontend_thread.start()
    
    print("\n========================================================================")
    print("🚀 Anyparser Studio is now booting up!")
    print("   👉 API Backend:   http://127.0.0.1:8000/docs")
    print("   👉 Frontend App:  http://localhost:5173")
    print("========================================================================")
    print("   * Press Ctrl+C in this terminal window to stop all services.")
    print("========================================================================\n")
    
    # Keep the main process alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[Launcher] 🛑 Shutting down Anyparser Studio. Goodbye!")
        sys.exit(0)

if __name__ == "__main__":
    main()
