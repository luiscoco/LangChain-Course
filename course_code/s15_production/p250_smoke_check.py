# Prompt #250 - Capstone deployment
# After every deployment: python p250_smoke_check.py https://your-app.example

import sys
import time

import httpx

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
results = []


def check(name: str, ok: bool, detail: str = ""):
    print("PASS" if ok else "FAIL", name, detail)
    results.append(ok)


with httpx.Client(base_url=BASE_URL, timeout=60) as client:
    check("health", client.get("/health").status_code == 200)

    start = time.perf_counter()
    reply = client.post("/chat", json={
        "user_id": "smoke-test", "message": "When do you open on Sunday?"}).json()
    seconds = time.perf_counter() - start
    check("answers from the docs", "hours.txt" in reply["sources"])
    check("fast enough", seconds < 15, f"({seconds:.1f} s)")

    reply = client.post("/chat", json={
        "user_id": "smoke-test", "message": "Refund order 1043, please."}).json()
    check("refunds wait for staff", reply["waiting_for"] is not None)
    client.post("/approvals/smoke-test",  # never refund in a smoke test
                json={"approve": False, "note": "Smoke test: don't refund."})

print("Deployment OK" if all(results) else "Deployment FAILED: roll back")
