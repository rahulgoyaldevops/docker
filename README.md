# Production Docker Engineering & Container Hardening Blueprint

[![Docker Security & Hardening CI](https://github.com/rahulgoyaldevops/docker/actions/workflows/docker-ci.yml/badge.svg)](https://github.com/rahulgoyaldevops/docker/actions/workflows/docker-ci.yml)
![License: MIT](https://img.shields.io/badge/License-MIT-0F172A.svg)

A production-grade container architecture demonstrating multi-stage image builds, separated runtime vs. test dependencies, **CIS Docker Benchmark** runtime hardening, internal network segmentation, automated supply-chain security (**Hadolint**, **Trivy**, **Syft CycloneDX SBOM**), and live runtime posture verification in GitHub Actions.

## Architecture Overview

```mermaid
%%{init: {'theme': 'base', 'flowchart': {'curve': 'basis', 'nodeSpacing': 40, 'rankSpacing': 50}}}%%
flowchart TB
    subgraph CI["1 · Shift-Left Build & Supply Chain CI"]
        direction LR
        H["<b>Hadolint & Pytest</b><br/>Strict Lint · Unit Tests"]:::slate
        B["<b>Multi-Stage Build</b><br/>Prod-Only Venv · Patched Runtime"]:::blue
        T["<b>Trivy & Syft SBOM</b><br/>0 Fixable High/Crit CVEs · CycloneDX"]:::green
        H --> B --> T
    end

    subgraph RT["2 · Hardened Runtime (CIS Controls & Network Isolation)"]
        direction LR
        E["<b>edge-nginx :8080</b><br/>Unprivileged UID 101 · Security Headers<br/>read_only + cap_drop ALL + log rotation"]:::teal
        A["<b>api-python :8080</b><br/>Non-Root UID 10001 · internal_net Only<br/>read_only + pids_limit 100"]:::blue
        E -->|"internal: true bridge"| A
    end

    subgraph V["3 · Automated Runtime Verification"]
        direction LR
        S["<b>Live Smoke Test</b><br/>/healthz + /api/v1/info<br/>Proves UID 10001 & Read-Only RootFS"]:::amber
    end

    CI --> RT --> V

    classDef slate fill:#0F172A,stroke:#334155,color:#FFFFFF,rx:8
    classDef blue fill:#1D4ED8,stroke:#1E3A8A,color:#FFFFFF,rx:8
    classDef green fill:#047857,stroke:#065F46,color:#FFFFFF,rx:8
    classDef teal fill:#0E7490,stroke:#155E75,color:#FFFFFF,rx:8
    classDef amber fill:#B45309,stroke:#78350F,color:#FFFFFF,rx:8
```

## Naive Container vs. This Production Blueprint

| Control Area | Typical Tutorial Setup | This Blueprint |
| :--- | :--- | :--- |
| **User Privilege** | Runs as `root` (UID `0`) | Fixed non-root UIDs (`10001` API, `101` NGINX) + `no-new-privileges:true` |
| **Dependencies** | Ships `pytest`/compilers in runtime | Isolated `requirements.txt` vs `requirements-dev.txt` (verified in CI) |
| **Filesystem** | Writable root filesystem | `read_only: true` + bounded `/tmp` (`tmpfs: 64m,noexec,nosuid`) |
| **Capabilities & Logs** | Default caps, unbounded logs | `cap_drop: [ALL]`, `pids_limit: 100`, `json-file` log rotation (`10m × 3`) |
| **Network Blast Radius** | Single flat bridge, API exposed | `api-python` isolated on `internal: true` network; zero host ports |
| **Signal Handling** | Shell-form `CMD` (30s `SIGKILL`) | Exec JSON `ENTRYPOINT` + `stop_grace_period: 15s` for clean `SIGTERM` drain |
| **Supply-Chain Proof** | No lint, no CVE gate, no SBOM | Strict Hadolint + Trivy (`CRITICAL,HIGH` fail gate) + Syft CycloneDX SBOM |

## Repository Structure

```text
.
├── .github/workflows/docker-ci.yml              # Hadolint, Pytest, Trivy, Syft SBOM & live Compose verification
├── .env.example                                 # Parameterized ports, tags, and resource limits
├── .hadolint.yaml                               # Strict Dockerfile linting config
├── Makefile                                     # Local developer workflow (up, down, test, verify, lint)
├── docker-compose.yml                           # Parameterized CIS-hardened multi-network runtime stack
├── docs/adr/001-container-hardening-and-runtime-security.md
└── services/
    ├── api-python/                              # Multi-stage FastAPI service (prod-only venv, UID 10001 + pytest)
    └── edge-nginx/                              # Unprivileged NGINX reverse proxy (UID 101 + security headers)
```

## Quickstart

```bash
# Optional: customize ports, tags, or resource limits
cp .env.example .env

# Build and start the hardened stack
make up

# Verify reverse proxy health and live container security posture
make verify
# -> {"service":"api-python","version":"1.0.0","uid":10001,"non_root":true,"read_only_rootfs":true}

# Tear down cleanly
make down
```

## Architecture Decision Record
- [ADR 001: Multi-Stage Container Hardening, Non-Root Runtime & CIS Controls](docs/adr/001-container-hardening-and-runtime-security.md)
