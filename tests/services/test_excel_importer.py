from datetime import datetime
from types import SimpleNamespace

import pandas as pd
import pytest

from tests.helpers.fakes import FakeQuery, FakeSession


def test_time_to_str_returns_none_for_empty_values():
    from app.services.excel_importer import time_to_str

    assert time_to_str(None) is None
    assert time_to_str(pd.NaT) is None


def test_time_to_str_formats_time_like_objects():
    from app.services.excel_importer import time_to_str

    value = datetime(2026, 4, 7, 12, 30, 45)

    assert time_to_str(value) == "12:30:45"


def test_normalize_text_cleans_and_preserves_non_empty_values():
    from app.services.excel_importer import normalize_text

    assert normalize_text("  Cafetería Central  ") == "Cafetería Central"
    assert normalize_text("   ") is None


@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        ("123456789", 123456789),
        ("123456789.0", 123456789),
        ("123,456,789", 123456789),
        ("123 456 789", 123456789),
    ],
)
def test_normalize_document_accepts_supported_formats(raw_value, expected):
    from app.services.excel_importer import normalize_document

    assert normalize_document(raw_value) == expected


def test_normalize_document_raises_for_invalid_value():
    from app.services.excel_importer import normalize_document

    with pytest.raises(ValueError, match="Cédula inválida"):
        normalize_document("ABC-123")


def test_detect_date_column_supports_string_format():
    from app.services.excel_importer import detect_date_column

    column_name, parsed_date = detect_date_column(["CEDULA", "2026-04-07"])

    assert column_name == "2026-04-07"
    assert str(parsed_date) == "2026-04-07"


def test_detect_date_column_raises_when_no_valid_date_exists():
    from app.services.excel_importer import detect_date_column

    with pytest.raises(ValueError, match="No se encontró columna de fecha válida"):
        detect_date_column(["CEDULA", "NOMBRE"])


def test_import_excel_service_creates_person_and_authorization(monkeypatch):
    from app.services.excel_importer import import_excel_service

    dataframe = pd.DataFrame(
        [
            {
                "CEDULA": "123456",
                "NOMBRE": "Carlos Lozano",
                "CARGO": "Analista",
                "UNIDAD DIRECTIVA": "Unidad A",
                "UNIDAD ESTRATEGICA": "Estrategia",
                "UNIDAD ORGANIZATIVA": "Operaciones",
                "HORARIO": datetime(2026, 4, 7, 8, 0, 0),
                "HORARIO INICIAL": datetime(2026, 4, 7, 8, 0, 0),
                "HORARIO INICIAL MACRO": datetime(2026, 4, 7, 8, 5, 0),
                "HORA FINAL": datetime(2026, 4, 7, 17, 0, 0),
                "HORARIO FINAL MACRO": datetime(2026, 4, 7, 17, 5, 0),
                "GRUPO": "A",
                "LUGAR DE ENTREGA DE ALMUERZO": "Cafetería",
                "2026-04-07": "SI",
            }
        ]
    )

    monkeypatch.setattr("app.services.excel_importer.pd.read_excel", lambda _: dataframe)

    db = FakeSession(
        queries=[
            FakeQuery(all_result=[]),
            FakeQuery(all_result=[]),
        ]
    )

    import_excel_service("archivo.xlsx", db)

    assert db.committed is True
    assert db.flushed is True
    assert len(db.added) == 2


def test_import_excel_service_rolls_back_when_reading_fails(monkeypatch):
    from app.services.excel_importer import import_excel_service

    monkeypatch.setattr(
        "app.services.excel_importer.pd.read_excel",
        lambda _: (_ for _ in ()).throw(ValueError("archivo inválido")),
    )

    db = FakeSession()

    with pytest.raises(ValueError, match="archivo inválido"):
        import_excel_service("archivo.xlsx", db)
