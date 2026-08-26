"""Shared fixtures for the backend-archive-item E2E test.

Starts a throwaway postgres cluster (via pg_ctl, no external service needed) so the
FastAPI app's real SessionDep/engine work unmodified -- app.core.config.Settings
requires a PostgresDsn, there is no sqlite fallback in this repo.

Run against a project checkout with PYTHONPATH pointing at /project (the FastAPI
app root, not just src/), e.g.:
    PYTHONPATH=/project pytest tasks/large/backend-archive-item/tests
Needs `postgres`/`initdb`/`pg_ctl` on PATH (installed by this task's Dockerfile).
"""
import os
import shutil
import subprocess
import tempfile
import time
from collections.abc import Generator
from pathlib import Path

import pytest


def _pg_bin() -> Path:
    for candidate in Path("/usr/lib/postgresql").glob("*/bin"):
        if (candidate / "pg_ctl").exists():
            return candidate
    found = shutil.which("pg_ctl")
    if found:
        return Path(found).parent
    raise RuntimeError("pg_ctl not found; install postgresql in the task Dockerfile")


@pytest.fixture(scope="session", autouse=True)
def _postgres() -> Generator[None]:
    bindir = _pg_bin()
    with tempfile.TemporaryDirectory(prefix="benchmark-pg-") as tmp:
        datadir = Path(tmp) / "data"
        sockdir = Path(tmp) / "sock"
        sockdir.mkdir()
        subprocess.run(
            [str(bindir / "initdb"), "-D", str(datadir), "-U", "postgres", "-A", "trust"],
            check=True, capture_output=True,
        )
        proc = subprocess.Popen(
            [str(bindir / "postgres"), "-D", str(datadir),
             "-k", str(sockdir), "-h", "127.0.0.1", "-p", "5433"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        try:
            for _ in range(50):
                probe = subprocess.run(
                    [str(bindir / "pg_isready"), "-h", "127.0.0.1", "-p", "5433"],
                    capture_output=True,
                )
                if probe.returncode == 0:
                    break
                time.sleep(0.2)
            else:
                raise RuntimeError("postgres did not become ready in time")
            subprocess.run(
                [str(bindir / "createdb"), "-h", "127.0.0.1", "-p", "5433",
                 "-U", "postgres", "app"],
                check=True, capture_output=True,
            )
            os.environ["DATABASE_URL"] = (
                "postgresql://postgres@127.0.0.1:5433/app"
            )
            os.environ.setdefault("SECRET_KEY", "benchmark-test-secret-key-not-for-prod")
            os.environ.setdefault("PROJECT_NAME", "benchmark")
            os.environ.setdefault("FIRST_SUPERUSER", "admin@example.com")
            os.environ.setdefault("FIRST_SUPERUSER_PASSWORD", "changethis123")
            os.environ.setdefault("EMAIL_TEST_USER", "test@example.com")
            os.environ.setdefault("POSTGRES_PASSWORD", "changethis123")
            yield
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=10)


@pytest.fixture(scope="session")
def _tables(_postgres):
    """Create tables directly (no Alembic migration run needed for the benchmark).

    Imports app.main first (not just app.core.db): app/models.py has a forward
    reference (User.items: list[Item]) that only resolves correctly once the whole
    app package finishes loading in its normal boot order, which app.main drives.
    Importing app.core.db in isolation can hit that forward ref before Item exists.
    """
    from sqlmodel import SQLModel

    import app.main  # noqa: F401  (import order, see docstring)
    from app.core.db import engine

    SQLModel.metadata.create_all(engine)
    yield engine


@pytest.fixture()
def client(_tables):
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as c:
        yield c


@pytest.fixture()
def settings(_postgres):
    """app.core.config.settings, imported only after env vars are set (module-level
    import would build Settings() too early and fail validation)."""
    from app.core.config import settings as _settings

    return _settings


@pytest.fixture()
def auth_headers(client):
    """Register + log in a fresh user for this test, return its Authorization header."""
    import uuid

    email = f"bench-{uuid.uuid4().hex[:12]}@example.com"
    password = "benchmarkpass123"
    resp = client.post(
        "/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": "Bench User"},
    )
    assert resp.status_code in (200, 201), resp.text
    login = client.post(
        "/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert login.status_code == 200, login.text
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
