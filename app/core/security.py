import hmac
from app.config import ADMIN_PASSWORD

def verify_admin_password(input_password: str) -> bool:
    """Constant-time comparison to prevent timing attacks."""
    if not input_password or not ADMIN_PASSWORD:
        return False
    return hmac.compare_digest(input_password.encode("utf-8"), ADMIN_PASSWORD.encode("utf-8"))
