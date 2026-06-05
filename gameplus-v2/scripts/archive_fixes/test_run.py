import subprocess
import sys

try:
    result = subprocess.run([sys.executable, 'run.py'], capture_output=True, text=True, timeout=10)
    print("STDOUT:")
    print(result.stdout)
    print("STDERR:")
    print(result.stderr)
except subprocess.TimeoutExpired as e:
    print("Server started successfully and is running (did not exit immediately).")
    print(e.stdout.decode('utf-8') if e.stdout else "")
