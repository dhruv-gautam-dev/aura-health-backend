from __future__ import annotations

import asyncio
import os
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi import HTTPException

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "dummy-secret")

from app.api.v1.endpoints.auth import get_current_user_profile  # noqa: E402


def test_get_current_user_profile_success() -> None:
    token_data = {"uid": "firebase-123"}
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.firebase_uid = "firebase-123"

    mock_result = MagicMock()
    mock_result.scalars().first.return_value = mock_user

    mock_db = AsyncMock()
    mock_db.execute.return_value = mock_result

    async def run_test() -> None:
        response = await get_current_user_profile(token_data=token_data, db=mock_db)
        assert response == mock_user
        mock_db.execute.assert_awaited_once()

    asyncio.run(run_test())


def test_get_current_user_profile_not_found() -> None:
    token_data = {"uid": "firebase-unknown"}

    mock_result = MagicMock()
    mock_result.scalars().first.return_value = None

    mock_db = AsyncMock()
    mock_db.execute.return_value = mock_result

    async def run_test() -> None:
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user_profile(token_data=token_data, db=mock_db)
        assert exc_info.value.status_code == 404
        assert "User profile not found" in exc_info.value.detail
        mock_db.execute.assert_awaited_once()

    asyncio.run(run_test())


def test_get_current_user_profile_missing_uid() -> None:
    token_data = {}

    mock_result = MagicMock()
    mock_result.scalars().first.return_value = None

    mock_db = AsyncMock()
    mock_db.execute.return_value = mock_result

    async def run_test() -> None:
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user_profile(token_data=token_data, db=mock_db)
        assert exc_info.value.status_code == 404

    asyncio.run(run_test())
