"""Autenticación del admin: HTTP Basic contra ADMIN_USER / ADMIN_PASSWORD.

El dominio no sabe nada de esto. Solo el router de admin depende de
`require_admin`; las rutas públicas no la llevan.
"""

import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from app.config import get_settings

# `auto_error=False`: si falta la cabecera Authorization no queremos el 403 por
# defecto de FastAPI, sino responder 401 nosotros (con WWW-Authenticate).
_basic = HTTPBasic(auto_error=False)

_UNAUTHORIZED = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Credenciales de administrador inválidas o ausentes",
    headers={"WWW-Authenticate": "Basic"},
)


def require_admin(
    credentials: Annotated[HTTPBasicCredentials | None, Depends(_basic)],
) -> str:
    """Valida las credenciales Basic. Devuelve el usuario si son correctas;
    si no, lanza 401."""
    if credentials is None:
        raise _UNAUTHORIZED

    settings = get_settings()
    # Comparación en tiempo constante y sin cortocircuito: se evalúan las dos
    # antes del `and` para no filtrar por tiempo cuál de las dos falló.
    user_ok = secrets.compare_digest(
        credentials.username.encode(), settings.admin_user.encode()
    )
    password_ok = secrets.compare_digest(
        credentials.password.encode(), settings.admin_password.encode()
    )
    if not (user_ok and password_ok):
        raise _UNAUTHORIZED

    return credentials.username
