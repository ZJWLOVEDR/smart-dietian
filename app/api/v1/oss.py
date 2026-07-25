import os
import uuid
from datetime import timedelta
from pathlib import PurePath
from urllib.parse import quote

import alibabacloud_oss_v2 as oss
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, Query

load_dotenv()
router = APIRouter()

ALLOWED_IMAGE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".gif": "image/gif",
    ".webp": "image/webp",
}


def _client() -> oss.Client:
    cfg = oss.config.load_default()
    cfg.credentials_provider = oss.credentials.EnvironmentVariableCredentialsProvider()
    cfg.region = os.getenv("OSS_REGION", "cn-beijing")
    return oss.Client(cfg)


@router.get("/oss/presign")
def create_upload_url(
    filename: str = Query(..., min_length=1, max_length=255),
    size: int = Query(..., gt=0, le=10 * 1024 * 1024),
):
    """Create a collision-resistant, image-only OSS upload URL."""
    suffix = PurePath(filename).suffix.lower()
    content_type = ALLOWED_IMAGE_TYPES.get(suffix)
    if content_type is None:
        raise HTTPException(status_code=400, detail="Unsupported image type")

    bucket = os.getenv("OSS_BUCKET")
    endpoint = os.getenv("OSS_ENDPOINT", "oss-cn-beijing.aliyuncs.com")
    if not bucket:
        raise HTTPException(status_code=503, detail="OSS is not configured")

    object_key = f"uploads/{uuid.uuid4().hex}{suffix}"
    try:
        result = _client().presign(
            oss.PutObjectRequest(
                bucket=bucket,
                key=object_key,
                content_type=content_type,
                content_length=size,
                forbid_overwrite=True,
            ),
            expires=timedelta(minutes=15),
        )
    except Exception:
        raise HTTPException(status_code=503, detail="Unable to create upload URL")

    return {
        "uploadUrl": result.url.strip('"'),
        "contentType": content_type,
        "accessUrl": f"https://{bucket}.{endpoint}/{quote(object_key)}",
    }
