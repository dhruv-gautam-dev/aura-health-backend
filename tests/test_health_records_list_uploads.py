from __future__ import annotations

import asyncio
import os
from datetime import date
from unittest.mock import AsyncMock, MagicMock, patch

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "dummy-secret-key")

from app.api.v1.endpoints.health_records import list_uploads  # noqa: E402


def test_list_uploads_normal_case() -> None:
    async def run_test() -> None:
        token_data = {"uid": "firebase-uid-123"}
        db = AsyncMock()

        mock_user = MagicMock()
        mock_user.id = 1
        mock_user.medical_profile = {
            "health_records": [
                {
                    "upload_id": "up-1",
                    "document_title": "Blood Test",
                    "file_name": "blood.pdf",
                    "file_url": "http://example.com/blood.pdf",
                    "uploaded_at": "2023-01-01T00:00:00",
                    "extracted_data": {
                        "medications": ["aspirin"],
                        "diagnoses": ["hypertension"],
                        "doctor_name": "Dr. Smith",
                        "clinic_name": "Clinic A",
                        "document_date": "2023-01-01",
                        "notes": "All good",
                    },
                }
            ]
        }

        mock_lab = MagicMock()
        mock_lab.id = 10
        mock_lab.user_id = 1
        mock_lab.upload_id = "up-1"
        mock_lab.test_name = "Glucose"
        mock_lab.value = "90"
        mock_lab.unit = "mg/dL"
        mock_lab.reference_range = "70-99"
        mock_lab.flag = None
        mock_lab.date_taken = date(2023, 1, 1)

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_lab]
        db.execute = AsyncMock(return_value=mock_result)

        with patch("app.api.v1.endpoints.health_records._resolve_user", new_callable=AsyncMock) as mock_resolve:
            mock_resolve.return_value = mock_user

            response = await list_uploads(token_data=token_data, db=db)

            assert response["total"] == 1
            assert len(response["uploads"]) == 1
            upload = response["uploads"][0]
            assert upload["upload_id"] == "up-1"
            assert upload["document_title"] == "Blood Test"
            assert upload["lab_count"] == 1
            assert len(upload["labs"]) == 1
            assert upload["labs"][0]["test_name"] == "Glucose"

    asyncio.run(run_test())


def test_list_uploads_empty_and_unlinked() -> None:
    async def run_test() -> None:
        token_data = {"uid": "firebase-uid-456"}
        db = AsyncMock()

        mock_user = MagicMock()
        mock_user.id = 2
        mock_user.medical_profile = {}

        mock_lab = MagicMock()
        mock_lab.id = 20
        mock_lab.user_id = 2
        mock_lab.upload_id = None
        mock_lab.test_name = "Cholesterol"
        mock_lab.value = "200"
        mock_lab.unit = "mg/dL"
        mock_lab.reference_range = "<200"
        mock_lab.flag = "HIGH"
        mock_lab.date_taken = None

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_lab]
        db.execute = AsyncMock(return_value=mock_result)

        with patch("app.api.v1.endpoints.health_records._resolve_user", new_callable=AsyncMock) as mock_resolve, \
             patch("app.api.v1.endpoints.health_records._generate_document_title", return_value="Generated Title") as mock_gen_title:
            mock_resolve.return_value = mock_user

            response = await list_uploads(token_data=token_data, db=db)

            assert response["total"] == 0
            assert response["uploads"] == []
            mock_gen_title.assert_not_called()

    asyncio.run(run_test())


def test_list_uploads_fallback_title() -> None:
    async def run_test() -> None:
        token_data = {"uid": "firebase-uid-789"}
        db = AsyncMock()

        mock_user = MagicMock()
        mock_user.id = 3
        mock_user.medical_profile = {
            "health_records": [
                {
                    "upload_id": "up-2",
                    "document_title": None,
                    "file_name": "scan.pdf",
                    "extracted_data": {},
                }
            ]
        }

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        db.execute = AsyncMock(return_value=mock_result)

        with patch("app.api.v1.endpoints.health_records._resolve_user", new_callable=AsyncMock) as mock_resolve, \
             patch("app.api.v1.endpoints.health_records._generate_document_title", return_value="Fallback Title") as mock_gen_title:
            mock_resolve.return_value = mock_user

            response = await list_uploads(token_data=token_data, db=db)

            assert response["total"] == 1
            assert response["uploads"][0]["document_title"] == "Fallback Title"
            mock_gen_title.assert_called_once_with({}, "scan.pdf")

    asyncio.run(run_test())
