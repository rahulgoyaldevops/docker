import os
import socket
from fastapi import FastAPI

SERVICE_NAME = os.getenv("SERVICE_NAME", "api-python")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

app = FastAPI(title=SERVICE_NAME, version=APP_VERSION)


def is_rootfs_readonly() -> bool:
    test_path = "/.rootfs_write_probe"
    try:
        with open(test_path, "w", encoding="utf-8") as fh:
            fh.write("probe")
        os.remove(test_path)
        return False
    except OSError:
        return True


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/readyz")
def readyz():
    return {"status": "ready"}


@app.get("/api/v1/info")
def runtime_posture():
    return {
        "service": SERVICE_NAME,
        "version": APP_VERSION,
        "hostname": socket.gethostname(),
        "uid": os.getuid(),
        "non_root": os.getuid() != 0,
        "read_only_rootfs": is_rootfs_readonly(),
    }
