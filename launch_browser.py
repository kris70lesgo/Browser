# launch_browser.py - Smart Browser Launcher

import sys
import subprocess
import os

def main():
    print("🌐 Advanced Browser Launcher")
    print("=" * 40)
    
    # Check Python version
    python_version = sys.version_info
    print(f"Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # Try CEF Python first (if compatible)
    if python_version < (3, 13):  # CEF Python supports up to 3.12
        print("✅ Python version compatible with CEF Python")
        print("🚀 Launching Advanced Browser (CEF Mode)...")
        
        try:
            # Check if CEF Python is installed
            import cefpython3
            subprocess.run([sys.executable, "browser_main.py"])
            return
        except ImportError:
            print("⚠️ CEF Python not installed")
            print("   Install with: pip install cefpython3")
        except Exception as e:
            print(f"❌ Error running CEF browser: {e}")
    else:
        print("⚠️ Python 3.13+ detected - CEF Python not compatible")
    
    # Fall back to compatible version
    print("🔄 Switching to fallback mode...")
    print("🚀 Launching Advanced Browser (Fallback Mode)...")
    
    try:
        subprocess.run([sys.executable, "browser_main_fallback.py"])
    except Exception as e:
        print(f"❌ Error running fallback browser: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()