from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader
from core.database import get_settings

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def check_api_key(api_key: str = Security(api_key_header)) -> str:
    settings = get_settings()

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Нужен API ключ в заголовке X-API-Key",
        )

    if api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный API ключ"
        )

    return api_key
