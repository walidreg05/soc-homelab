import json
import random
import time
import urllib.request
from datetime import datetime, timezone

OPENSEARCH_URL = "http://localhost:9200"

AGENTS = [
    {"id": "001", "name": "ubuntu-soc-host", "ip": "192.168.1.10"},
    {"id": "002", "name": "web-server-01", "ip": "192.168.1.25"},
    {"id": "003", "name": "db-internal", "ip": "192.168.1.40"},
]

ATTACKER_IPS = ["185.220.101.4", "45.155.205.93", "103.21.244.12", "192.168.1.99"]

WAZUH_SCENARIOS = [
    {"rule_id": "5710", "level": 5, "desc": "sshd: Attempt to login using a non-existent user", "mitre": "T1110"},
    {"rule_id": "5712", "level": 10, "desc": "sshd: Brute force trying to get access to the system", "mitre": "T1110.001"},
    {"rule_id": "550", "level": 7, "desc": "Integrity checksum changed (/etc/passwd)", "mitre": "T1098"},
    {"rule_id": "5402", "level": 3, "desc": "Successful sudo to ROOT executed", "mitre": "T1548.003"},
    {"rule_id": "31151", "level": 12, "desc": "Multiple web server 400 error codes from same source IP", "mitre": "T1190"},
]

DEVICES = [
    {"mac": "AA:BB:CC:11:22:33", "vendor": "Apple", "name": "iPhone-Lab", "status": "Online"},
    {"mac": "DE:AD:BE:EF:00:01", "vendor": "Unknown", "name": "Unknown-Device", "status": "New"},
    {"mac": "00:1A:2B:3C:4D:5E", "vendor": "Cisco", "name": "Gateway-Router", "status": "Online"},
    {"mac": "B8:27:EB:44:55:66", "vendor": "Raspberry Pi", "name": "Pi-Sensor", "status": "Offline"},
]

def post_doc(index_name, doc):
    url = f"{OPENSEARCH_URL}/{index_name}/_doc"
    data = json.dumps(doc).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=5) as resp:
        return resp.status

def generate_wazuh_alert():
    scenario = random.choice(WAZUH_SCENARIOS)
    agent = random.choice(AGENTS)
    return {
        "@timestamp": datetime.now(timezone.utc).isoformat(),
        "agent": agent,
        "rule": {
            "id": scenario["rule_id"],
            "level": scenario["level"],
            "description": scenario["desc"],
            "mitre_id": scenario["mitre"],
        },
        "data": {"srcip": random.choice(ATTACKER_IPS)},
        "source": "wazuh",
    }

def generate_netalertx_event():
    dev = random.choice(DEVICES)
    return {
        "@timestamp": datetime.now(timezone.utc).isoformat(),
        "mac": dev["mac"],
        "vendor": dev["vendor"],
        "device_name": dev["name"],
        "ip": f"192.168.1.{random.randint(10, 250)}",
        "event_type": "NEW_DEVICE" if dev["status"] == "New" else "STATE_CHANGE",
        "status": dev["status"],
        "source": "netalertx",
    }

if __name__ == "__main__":
    print("Génération de logs initiaux (60 Wazuh + 25 NetAlertX)...")
    for _ in range(60):
        post_doc("wazuh-alerts-simulated", generate_wazuh_alert())
    for _ in range(25):
        post_doc("netalertx-events", generate_netalertx_event())
    print("Injection initiale terminée. Mode continu activé (Ctrl+C pour arrêter).")

    while True:
        post_doc("wazuh-alerts-simulated", generate_wazuh_alert())
        if random.random() < 0.4:
            post_doc("netalertx-events", generate_netalertx_event())
        time.sleep(5)
