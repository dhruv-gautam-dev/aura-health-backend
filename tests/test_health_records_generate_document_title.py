from __future__ import annotations

import os
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "dummy_secret_key")

from app.api.v1.endpoints.health_records import _generate_document_title  # noqa: E402


def test_generate_title_direct_match():
    extraction = {"document_title": "  Custom Medical Report  "}
    assert _generate_document_title(extraction, "file.pdf") == "Custom Medical Report"


def test_generate_title_empty_extraction():
    assert _generate_document_title({}, "my_report-file.pdf") == "My Report File"
    assert _generate_document_title({}, None) == "Health Record"
    assert _generate_document_title({}, "   ") == "Health Record"


def test_generate_title_diabetes_panel():
    extraction = {"lab_results": [{"test_name": "HbA1c"}]}
    assert _generate_document_title(extraction, None) == "Diabetes Panel Report"

    extraction2 = {"lab_results": [{"test_name": "Fasting Blood Sugar"}]}
    assert _generate_document_title(extraction2, None) == "Diabetes Panel Report"


def test_generate_title_lipid_profile():
    extraction = {"lab_results": [{"test_name": "Total Cholesterol"}]}
    assert _generate_document_title(extraction, None) == "Lipid Profile Report"


def test_generate_title_thyroid_function():
    extraction = {"lab_results": [{"test_name": "TSH"}]}
    assert _generate_document_title(extraction, None) == "Thyroid Function Report"


def test_generate_title_kidney_function():
    extraction = {"lab_results": [{"test_name": "Serum Creatinine"}]}
    assert _generate_document_title(extraction, None) == "Kidney Function Report"


def test_generate_title_liver_function():
    extraction = {"lab_results": [{"test_name": "SGPT"}]}
    assert _generate_document_title(extraction, None) == "Liver Function Report"


def test_generate_title_blood_count():
    extraction = {"lab_results": [{"test_name": "Hemoglobin"}]}
    assert _generate_document_title(extraction, None) == "Blood Count (CBC) Report"


def test_generate_title_vitamin_d():
    extraction = {"lab_results": [{"test_name": "Vitamin D 25-OH"}]}
    assert _generate_document_title(extraction, None) == "Vitamin D Report"


def test_generate_title_vitamin_b12():
    extraction = {"lab_results": [{"test_name": "Vitamin B12"}]}
    assert _generate_document_title(extraction, None) == "Vitamin B12 Report"


def test_generate_title_generic_labs():
    extraction = {"lab_results": [{"test_name": "Unknown Test 1"}]}
    assert _generate_document_title(extraction, None) == "Lab Report (1 test)"

    extraction_multi = {
        "lab_results": [
            {"test_name": "Test A"},
            {"test_name": "Test B"},
        ]
    }
    assert _generate_document_title(extraction_multi, None) == "Lab Report (2 tests)"


def test_generate_title_medications():
    extraction = {"medications": [{"name": "Aspirin"}]}
    assert _generate_document_title(extraction, None) == "Prescription (1 medication)"

    extraction_multi = {
        "medications": [
            {"name": "Aspirin"},
            {"name": "Metformin"},
        ]
    }
    assert _generate_document_title(extraction_multi, None) == "Prescription (2 medications)"


def test_generate_title_diagnoses():
    extraction = {"diagnoses": ["Hypertension", "Diabetes"]}
    assert _generate_document_title(extraction, None) == "Hypertension"


def test_generate_title_file_extensions():
    for ext in [".pdf", ".jpg", ".jpeg", ".png", ".webp", ".heic", ".PDF"]:
        filename = f"test_doc_name{ext}"
        assert _generate_document_title({}, filename) == "Test Doc Name"
