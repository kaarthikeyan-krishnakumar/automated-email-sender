# app/logger.py
import os

def log_result(email, result):
    os.makedirs("logs", exist_ok=True)
    with open("logs/email_log.txt", "a") as f:
        f.write(f"{email}: {result}\n")
