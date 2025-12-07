"""
Web application launcher for Quant Backtest Framework
"""

import subprocess
import sys
import os
from pathlib import Path


def main():
    """Launch the Streamlit web application"""
    try:
        # Get the directory containing this script
        script_dir = Path(__file__).parent

        # Path to the app.py file
        app_path = script_dir / "app.py"

        if not app_path.exists():
            print(f"Error: {app_path} not found!")
            sys.exit(1)

        print("🚀 Starting Quant Backtest Web Application...")
        print("📊 Visit http://localhost:8501 in your browser")
        print("❌ Press Ctrl+C to stop the application")
        print("-" * 50)

        # Launch Streamlit
        cmd = [sys.executable, "-m", "streamlit", "run", str(app_path)]
        subprocess.run(cmd, cwd=str(script_dir))

    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()