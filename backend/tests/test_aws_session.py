from moto import mock_aws

from app.core.config import settings
from app.services.aws.session import get_aws_connection_status, mask_account_id


def test_mask_account_id():
    assert mask_account_id("123456789012") == "1234-****-9012"
    assert mask_account_id("invalid") == "****-****-****"


def test_aws_status_mock_mode(monkeypatch):
    monkeypatch.setattr(settings, "app_mode", "mock")
    status = get_aws_connection_status()
    assert status["mode"] == "mock"
    assert status["connected"] is True
    assert status["accountIdMasked"] == "1234-****-9012"


@mock_aws
def test_aws_status_live_sts_with_moto(monkeypatch):
    monkeypatch.setattr(settings, "app_mode", "aws")
    monkeypatch.setattr(settings, "aws_profile", None)
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_SECURITY_TOKEN", "testing")
    monkeypatch.setenv("AWS_SESSION_TOKEN", "testing")

    status = get_aws_connection_status()
    assert status["mode"] == "aws"
    assert status["connected"] is True
    assert status["accountIdMasked"] == "1234-****-9012"
    assert status["error"] is None
