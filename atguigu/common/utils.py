from datetime import UTC, datetime
from uuid import uuid4


def get_uid(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex}"


def get_utcnow() -> datetime:
    return datetime.now(UTC)

def normalize_resource_id(resource_id) -> str:
    print("担心模型幻觉将商品id弄错，规范化资源id...")
    return resource_id.strip().upper().replace("-", "_")
