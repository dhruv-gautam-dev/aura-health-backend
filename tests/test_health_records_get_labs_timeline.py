from __future__ import annotations

import asyncio
import os
from unittest.mock import AsyncMock, MagicMock, patch

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test_secret")
os.environ.setdefault("API_KEY", "test_api_key")

from app.api.v1.endpoints.health_records import get_labs_timeline  # noqa: E402


def test_get_labs_timeline_normal() -> None:
    async def run_test() -> None:
        mock_user = MagicMock()
        mock_user.id = 123

        mock_lab = MagicMock()
        mock_lab.id = 1
        mock_lab.test_name = "Glucose"
        mock_lab.value = 95.0
        mock_lab.unit = "mg/dL"
        mock_lab.reference_range = "70-99"
        mock_lab.flag = "normal"
        mock_lab.date_taken = None

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_lab]

        mock_db = AsyncMock()
        mock_db.execute.return_value = mock_result

        with patch("app.api.v1.endpoints.health_records._resolve_user", new_callable=AsyncMock) as mock_resolve:
            mock_resolve.return_value = mock_user
            response = await get_labs_timeline(
                test_name="glucose",
                token_data={"uid": "firebase-uid-123"},
                db=mock_db,
            )

        assert response["total"] == 1
        assert len(response["results"]) == 1
        assert response["results"][0]["test_name"] == "Glucose"
        assert response["results"][0]["date"] is None

    asyncio.run(run_test())


def test_get_labs_timeline_empty() -> None:
    async def run_test() -> None:
        mock_user = MagicMock()
        mock_user.id = 456

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []

        mock_db = AsyncMock()
        mock_db.execute.return_value = mock_result

        with patch("app.api.v1.endpoints.health_records._resolve_user", new_callable=AsyncMock) as mock_resolve:
            mock_resolve.return_value = mock_user
            response = await get_labs_timeline(
                test_name=None,
                token_data={"uid": "firebase-uid-456"},
                db=mock_db,
            )

        assert response["total"] == 0
        assert response["results"] == []

    asyncio.run(run_test())
