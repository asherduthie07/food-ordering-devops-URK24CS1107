import subprocess
import sys
from pathlib import Path

SCRIPTS = ["user_service.py", "menu_service.py", "order_service.py",
           "payment_service.py", "delivery_service.py", "billing_service.py", "gateway.py"]
processes = []
try:
    for script in SCRIPTS:
        processes.append(subprocess.Popen([sys.executable, script], cwd=Path(__file__).resolve().parent))
    print("Gateway: http://127.0.0.1:5000 (Ctrl+C to stop)", flush=True)
    while all(p.poll() is None for p in processes):
        import time
        time.sleep(0.5)
    print("A server stopped; shutting down the group.", flush=True)
except KeyboardInterrupt:
    pass
finally:
    for p in processes:
        if p.poll() is None:
            p.terminate()
    for p in processes:
        p.wait()
