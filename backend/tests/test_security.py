from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_gitignore_protects_secrets_and_local_db():
    gitignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in (".env", "*.db", "backend/.venv/"):
        assert pattern in gitignore


def test_frontend_has_no_aws_sdk_or_localstorage_secrets():
    src_dir = REPO_ROOT / "frontend" / "src"
    for ts_file in src_dir.rglob("*.ts*"):
        content = ts_file.read_text(encoding="utf-8")
        assert "aws-sdk" not in content
        assert "localStorage" not in content


def test_api_responses_never_leak_aws_credentials(monkeypatch):
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "AKIAIOSFODNN7EXAMPLE")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY")

    with TestClient(app) as client:
        for path in ("/api/v1/health", "/api/v1/aws/status", "/api/v1/dashboard/summary"):
            res = client.get(path)
            assert res.status_code == 200
            body = res.text
            assert "AKIAIOSFODNN7EXAMPLE" not in body
            assert "wJalrXUtnFEMI" not in body
