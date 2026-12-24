"""Simulates an embedded device sending readings to the API.

Usage (Linux / macOS / Windows):
    python simulator/device_simulator.py --email ana@example.com --password s3cretpass --count 10
"""
import argparse
import random
import time

import requests


def main() -> None:
    p = argparse.ArgumentParser(description="Fake sensor that posts temperature/humidity readings")
    p.add_argument("--base-url", default="http://localhost:8000")
    p.add_argument("--email", required=True)
    p.add_argument("--password", required=True)
    p.add_argument("--device-name", default="simulated-sensor")
    p.add_argument("--count", type=int, default=10, help="how many readings to send")
    p.add_argument("--interval", type=float, default=1.0, help="seconds between readings")
    args = p.parse_args()

    # register (ignore "already exists"), then log in
    requests.post(f"{args.base_url}/auth/register",
                  json={"email": args.email, "password": args.password}, timeout=10)
    r = requests.post(f"{args.base_url}/auth/login",
                      data={"username": args.email, "password": args.password}, timeout=10)
    r.raise_for_status()
    headers = {"Authorization": f"Bearer {r.json()['access_token']}"}

    device = requests.post(f"{args.base_url}/devices", json={"name": args.device_name},
                           headers=headers, timeout=10).json()
    print(f"Device #{device['id']} created")

    temp, hum = 22.0, 55.0
    for i in range(args.count):
        temp = round(temp + random.uniform(-0.5, 0.5), 2)
        hum = round(min(100, max(0, hum + random.uniform(-1, 1))), 2)
        resp = requests.post(f"{args.base_url}/devices/{device['id']}/readings",
                             json={"temperature": temp, "humidity": hum}, headers=headers, timeout=10)
        print(f"[{i + 1}/{args.count}] {resp.status_code} temp={temp} hum={hum}")
        time.sleep(args.interval)

    summary = requests.get(f"{args.base_url}/devices/{device['id']}/readings/summary",
                           headers=headers, timeout=10).json()
    print("Summary:", summary)


if __name__ == "__main__":
    main()
