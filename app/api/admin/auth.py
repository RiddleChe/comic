import logging

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.exceptions import UnauthorizedError
from app.core.security import create_access_token, verify_password
from app.database import get_db
from app.middleware.rate_limit import check_rate_limit
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse, UserMe

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/auth/login", response_model=TokenResponse, tags=["Admin: Auth"])
def login(request: Request, body: LoginRequest, db: Session = Depends(get_db)):
    ip = request.client.host if request.client else "unknown"
    check_rate_limit(ip)
    user = db.query(User).filter(User.login == body.login).first()
    if not user or not verify_password(body.password, user.password):
        logger.warning("LOGIN_FAIL login=%s ip=%s", body.login, ip)
        raise UnauthorizedError("Неверный логин или пароль")
    logger.info("LOGIN_SUCCESS login=%s role=%s ip=%s", user.login, user.role, ip)
    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(access_token=token)


@router.get("/admin/me", response_model=UserMe, tags=["Admin: Auth"])
def me(current_user: User = Depends(get_current_user)):
    return current_user
