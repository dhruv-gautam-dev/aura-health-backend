from __future__ import annotations
import asyncio
import os
from unittest.mock import AsyncMock, MagicMock
import pytest
from fastapi import HTTPException

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "testsecret")

from app.api.v1.endpoints.health_records import _resolve_user  # noqa: E402


def test_resolve_user_success() -> None:
    mock_user = MagicMock()
    mock_result = MagicMock()
    mock_result.scalars().first.return_value = mock_user

    mock_db = AsyncMock()
    mock_db.execute.return_value = mock_result

    async def run_test():
        user = await _resolve_user("firebase_123", mock_db)
        assert user == mock_user
        mock_db.execute.assert_awaited_once()

    asyncio.run(run_test())


def test_resolve_user_not_found() -> None:
    mock_result = MagicMock()
    mock_result.scalars().first.return_value = None

    mock_db = AsyncMock()
    mock_db.execute.return_value = mock_result

    async def run_test():
        with pytest.raises(HTTPException) as exc_info:
            await _resolve_user("nonexistent_firebase_uid", mock_db)
        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == "User not found"
        mock_db.execute.assert_awaited_once()

    asyncio.run(run_test())
