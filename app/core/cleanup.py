
from datetime import datetime, timezone
from app.db.session import get_db
from app.models.domain import TokenAcceso

async def delete_expired_tokens():
    db = next(get_db())
    try:
        now = datetime.now(timezone.utc)
        deleted = db.query(TokenAcceso).filter(TokenAcceso.fecha_expiracion <= now).delete()
        db.commit()
        print(f"[Cleanup] Deleted {deleted} expired tokens")
    finally:
        db.close()