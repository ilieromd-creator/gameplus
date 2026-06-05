import psutil

found = False
for p in psutil.process_iter(['pid', 'name', 'cmdline', 'cwd']):
    try:
        if p.info['cmdline'] and 'run.py' in ' '.join(p.info['cmdline']):
            print(f"PID: {p.info['pid']}")
            print(f"CWD: {p.info['cwd']}")
            print(f"CMD: {p.info['cmdline']}")
            print("-" * 40)
            found = True
    except:
        pass

if not found:
    print("No process running 'run.py' was found.")
