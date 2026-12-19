# soc-homelab

A mini SOC (Security Operations Center) running entirely on a single Ubuntu host via Docker Compose.

## Stack

| Service | Role | Port |
|---|---|---|
| Wazuh Manager | Host supervision & alert generation | 1514, 1515, 55000 |
| OpenSearch | Log indexing & SIEM storage | 9200 |
| NetAlertX | Network discovery & asset inventory (ARP scan) | 20211 |
| Grafana | Unified dashboard | 3000 |

## Architecture

```
Ubuntu host (network_mode: host)

  Wazuh Manager ──► OpenSearch ──► Grafana ──► Analyst
  NetAlertX (arp-scan) ──────────► OpenSearch
```

All containers share the host network stack (`network_mode: host`) so NetAlertX can run ARP scans on the physical interface.

## Quick Start

```bash
# 1. Required kernel setting for OpenSearch
sudo sysctl -w vm.max_map_count=262144

# 2. Set your Grafana password (optional)
cp .env.example .env
# edit .env

# 3. Validate and start
docker compose config -q && echo "YAML OK"
docker compose up -d

# 4. Health check
curl -s http://localhost:9200 | grep -E "cluster_name|version"
```

## Access

- Grafana: http://localhost:3000 (admin / see `.env`)
- NetAlertX: http://localhost:20211
- OpenSearch: http://localhost:9200

## Simulate Events

```bash
python3 scripts/generate_logs.py
```

Injects demo Wazuh alerts and NetAlertX events into OpenSearch for dashboard testing.

## Security Notes

- `network_mode: host` exposes all ports on every interface — do not run on untrusted networks without a firewall.
- OpenSearch security plugin is disabled for simplicity. Enable TLS + auth before any production use.
- Change default credentials in `.env` before deploying.

## Author

Regragui Walid
