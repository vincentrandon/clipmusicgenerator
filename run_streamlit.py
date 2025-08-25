#!/usr/bin/env python3
"""
Launch script for the Streamlit Clip Generator app.
"""

import subprocess
import sys
import os

def main():
    """Launch the Streamlit app."""
    print("🚀 Starting Clip Generator Streamlit App...")
    
    # Change to the app directory
    app_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(app_dir)
    
    try:
        # Run streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to start Streamlit app: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Shutting down Streamlit app...")
        sys.exit(0)

if __name__ == "__main__":
    main()
