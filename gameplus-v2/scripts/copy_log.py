import shutil

src = r"C:\Users\tinek\.gemini\antigravity\brain\f34e0f3e-fd8d-4d7c-9555-34cf02f7721d\.system_generated\tasks\task-1301.log"
dst = r"C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\task_1301_log.txt"
shutil.copyfile(src, dst)
print("Copied successfully.")
