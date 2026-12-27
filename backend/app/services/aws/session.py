import boto3
from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError, ProfileNotFound

from app.core.config import settings


def mask_account_id(account_id: str) -> str:
    """Mask middle digits of a 12-digit AWS account ID for safe display."""
    cleaned = account_id.strip()
    if len(cleaned) != 12 or not cleaned.isdigit():
        return "****-****-****"
    return f"{cleaned[:4]}-****-{cleaned[-4:]}"


def create_boto3_session() -> boto3.Session:
    """Create a Boto3 session using configured profile or default credential chain."""
    if settings.aws_profile:
        return boto3.Session(
            profile_name=settings.aws_profile,
            region_name=settings.aws_default_region,
        )
    return boto3.Session(region_name=settings.aws_default_region)


def get_aws_connection_status() -> dict[str, str | bool | None]:
    """Verify AWS connectivity via sts:GetCallerIdentity without logging secrets."""
    if settings.app_mode == "mock":
        return {
            "mode": "mock",
            "connected": True,
            "accountIdMasked": "1234-****-9012",
            "region": settings.aws_default_region,
            "error": None,
        }

    try:
        session = create_boto3_session()
        sts = session.client("sts")
        identity = sts.get_caller_identity()
        account_id = str(identity.get("Account", ""))
        return {
            "mode": "aws",
            "connected": True,
            "accountIdMasked": mask_account_id(account_id),
            "region": settings.aws_default_region,
            "error": None,
        }
    except (NoCredentialsError, ProfileNotFound):
        return {
            "mode": "aws",
            "connected": False,
            "accountIdMasked": None,
            "region": settings.aws_default_region,
            "error": "AWS credentials or named profile not found. Configure local AWS CLI profile.",
        }
    except (ClientError, BotoCoreError) as exc:
        # Never expose raw credentials or full exception traces
        return {
            "mode": "aws",
            "connected": False,
            "accountIdMasked": None,
            "region": settings.aws_default_region,
            "error": f"AWS STS verification failed: {type(exc).__name__}",
        }
