import os

log_path = r"C:\Users\tinek\.gemini\antigravity\brain\f34e0f3e-fd8d-4d7c-9555-34cf02f7721d\.system_generated\tasks\task-1337.log"
if os.path.exists(log_path):
    with open(log_path, "r", encoding='utf-8', errors='ignore') as f:
        text = f.read()
    with open("task1337_log.txt", "w", encoding='utf-8') as f:
        f.write(text[-2000:])
else:
    with open("task1337_log.txt", "w", encoding='utf-8') as f:
        f.write("Log file not found.")
