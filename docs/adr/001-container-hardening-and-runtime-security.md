# ADR 001: Multi-Stage Container Hardening, Non-Root Runtime & CIS Controls

- **Status:** Accepted
- **Date:** 2026-12-02
- **Author:** Rahul Goyal

## Context
Default Dockerfiles frequently run as `root`, install test/build tools inside runtime layers, leave root filesystems writable, skip log rotation, and ignore `SIGTERM` due to shell-form `CMD` instructions. In production, these defaults inflate CVE counts, enable post-exploitation persistence, fill host disks with unbounded stdout logs, and trigger HTTP 502 bursts during rolling deploys.

## Decisions
1. **Multi-Stage `python:3.12-slim-bookworm` (glibc) over Alpine for Python:** Python packages ship pre-compiled `manylinux` wheels for `glibc`. Using a multi-stage `slim-bookworm` build keeps wheel installation fast, avoids Alpine `musl` C-compilation bloat, strictly excludes `requirements-dev.txt` (`pytest`, `httpx`) from the runtime image, and patches OS packages via `apt-get upgrade --no-install-recommends`.
2. **CIS Docker Benchmark Runtime Controls:** Both `edge-nginx` and `api-python` run with fixed non-root UIDs (`101` and `10001`), `read_only: true`, bounded `tmpfs` (`/tmp:size=64m,noexec,nosuid`), `cap_drop: [ALL]`, `no-new-privileges:true`, `pids_limit: 100`, `stop_grace_period: 15s`, JSON log rotation (`max-size: 10m`, `max-file: 3`), and parameterized resource caps.
3. **Network Segmentation:** `api-python` sits strictly on an `internal: true` Docker bridge (`internal_net`) with zero host ports exposed; only `edge-nginx` bridges `edge_net` and `internal_net`.
4. **Exec-Form Entrypoints for PID 1 Signal Handling:** `ENTRYPOINT ["uvicorn", ...]` runs the application directly as PID 1 (no `/bin/sh -c` wrapper) so `SIGTERM` drains in-flight requests cleanly instead of hanging until `SIGKILL` (exit 137).
5. **Supply-Chain & Runtime Verification in CI:** Every push runs strict Hadolint (`.hadolint.yaml`), unit tests, a check proving `pytest` is absent from the prod image, Trivy CVE gating (`CRITICAL,HIGH`, `ignore-unfixed: true`), CycloneDX SBOM generation via Syft, and a live `docker compose` smoke test verifying `uid == 10001` and read-only rootfs enforcement.

## Consequences
- Any transient writes (such as NGINX proxy buffers or PID files) must explicitly target `/tmp`.
- Build-time private registry credentials (when added) must use BuildKit secret mounts (`RUN --mount=type=secret`) rather than `ARG` or `ENV` so secrets never persist in image layer history.
