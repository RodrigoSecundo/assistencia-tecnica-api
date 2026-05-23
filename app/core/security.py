from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
from pwdlib import PasswordHash

from app.core.config import settings
from app.core.exceptions import UnauthorizedException

password_hasher = PasswordHash.recommended()


def gerar_hash_senha(password: str) -> str:
    return password_hasher.hash(password)


def verificar_senha(password: str, password_hash: str) -> bool:
    return password_hasher.verify(password, password_hash)


def criar_token_acesso(subject: str, role: str, expires_delta: timedelta | None = None) -> tuple[str, str, datetime]:
    agora = datetime.now(timezone.utc)
    expire = agora + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    jti = uuid4().hex
    payload = {
        "sub": subject,
        "role": role,
        "jti": jti,
        "iat": int(agora.timestamp()),
        "exp": int(expire.timestamp()),
    }
    token = jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)
    return token, jti, expire


def decodificar_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except jwt.PyJWTError as exc:
        raise UnauthorizedException("Token inválido ou expirado") from exc
