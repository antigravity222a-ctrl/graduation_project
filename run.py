import os
import sys
import time
import threading
import webbrowser
import subprocess

def open_browser():
    time.sleep(2.0)
    url = "http://127.0.0.1:8000/"
    print(f"\n[ASEEL] تم فتح المتصفح على: {url}")
    webbrowser.open(url)

if __name__ == '__main__':
    current_dir = os.path.dirname(os.path.abspath(__file__))
    manage_py = os.path.join(current_dir, 'back-end', 'manage.py')
    
    if not os.path.exists(manage_py):
        manage_py = os.path.join(current_dir, 'manage.py')

    # Start browser opener in background thread
    threading.Thread(target=open_browser, daemon=True).start()

    print("=" * 60)
    print("        متجر أسيل لمنتجات التخرج — ASEEL Senior")
    print("=" * 60)
    print("جاري تشغيل السيرفر على: http://127.0.0.1:8000/")
    print("(اضغط Ctrl + C لإيقاف السيرفر في أي وقت)\n")

    # Detect virtual environment python if available
    venv_python = os.path.join(current_dir, 'back-end', 'venv', 'Scripts', 'python.exe')
    if not os.path.exists(venv_python):
        venv_python = os.path.join(current_dir, 'venv', 'Scripts', 'python.exe')
    
    python_bin = venv_python if os.path.exists(venv_python) else sys.executable

    # Run Django development server
    try:
        subprocess.run([python_bin, manage_py, 'runserver', '8000'])
    except KeyboardInterrupt:
        print("\nتم إيقاف السيرفر بنجاح.")
