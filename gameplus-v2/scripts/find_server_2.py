import psutil
import os

with open(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'server_output.txt'), 'w') as f:
    found = False
    for p in psutil.process_iter(['pid', 'name', 'cmdline', 'cwd']):
        try:
            if p.info['cmdline'] and 'run.py' in ' '.join(p.info['cmdline']):
                f.write(f"PID: {p.info['pid']}\n")
                f.write(f"CWD: {p.info['cwd']}\n")
                f.write(f"CMD: {p.info['cmdline']}\n")
                f.write("-" * 40 + "\n")
                found = True
        except:
            pass
    if not found:
        f.write("NO RUN.PY FOUND!\n")
