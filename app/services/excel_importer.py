import pandas as pd
from datetime import datetime
from sqlalchemy.orm import Session

from app.database.models.person import Person
from app.database.models.meal_authorization import MealAuthorization


def time_to_str(value):
    if value is None or pd.isna(value):
        return None
    if hasattr(value, "strftime"):
        return value.strftime("%H:%M:%S")
    return str(value).strip()


def normalize_text(value):
    if value is None or pd.isna(value):
        return None
    text = str(value).strip()
    return text if text else None


def normalize_document(value) -> int:
    if pd.isna(value):
        raise ValueError("La cédula está vacía")

    text = str(value).strip()

    if text.endswith(".0"):
        text = text[:-2]

    text = text.replace(",", "").replace(" ", "")

    if not text.isdigit():
        raise ValueError(f"Cédula inválida: {value}")

    return int(text)


def detect_date_column(columns):
    for col in columns:
        if isinstance(col, (pd.Timestamp, datetime)):
            return col, col.date() if hasattr(col, "date") else col

        if isinstance(col, str):
            for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
                try:
                    parsed_date = datetime.strptime(col.split(" ")[0], fmt).date()
                    return col, parsed_date
                except ValueError:
                    continue

    raise ValueError(f"No se encontró columna de fecha válida. Columnas recibidas: {list(columns)}")


def import_excel_service(file_path: str, db: Session):
    df = pd.read_excel(file_path)

    # NORMALIZAR NOMBRES (sin romper espacios internos)
    df.columns = [str(c).strip() for c in df.columns]

    required_columns = [
        "CEDULA",
        "NOMBRE",
        "CARGO",
        "UNIDAD DIRECTIVA",
        "UNIDAD ESTRATEGICA",
        "UNIDAD ORGANIZATIVA",
        "HORARIO",
        "HORARIO INICIAL",
        "HORARIO INICIAL MACRO",
        "HORA FINAL",
        "HORARIO FINAL MACRO",
        "GRUPO",
        "LUGAR DE ENTREGA DE ALMUERZO"
    ]

    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(f"Faltan columnas obligatorias: {missing}")

    date_column, auth_date = detect_date_column(df.columns)

    try:
        records = df.to_dict(orient="records")

        # Obtener cédulas del Excel
        excel_documents = set()
        for row in records:
            document = normalize_document(row["CEDULA"])
            excel_documents.add(document)

        # Precargar personas existentes por ID (que en tu modelo es la cédula)
        persons_map = {
            p.id: p
            for p in db.query(Person)
            .filter(Person.id.in_(list(excel_documents)))
            .all()
        }

        # Precargar autorizaciones del día
        existing_auths = {
            a.person_id: a
            for a in db.query(MealAuthorization)
            .filter(MealAuthorization.date == auth_date)
            .all()
        }

        for row in records:
            document = normalize_document(row["CEDULA"])

            # =========================
            # PERSONA
            # =========================
            person = persons_map.get(document)

            if not person:
                person = Person(
                    id=document,
                    full_name=normalize_text(row["NOMBRE"]),
                    role=normalize_text(row["CARGO"]) or "user",
                    management_unit=normalize_text(row["UNIDAD DIRECTIVA"]),
                    strategic_unit=normalize_text(row["UNIDAD ESTRATEGICA"]),
                    organizational_unit=normalize_text(row["UNIDAD ORGANIZATIVA"]),
                    schedule=time_to_str(row["HORARIO"]),
                    start_time=time_to_str(row["HORARIO INICIAL"]),
                    macro_start_schedule=time_to_str(row["HORARIO INICIAL MACRO"]),
                    end_time=time_to_str(row["HORA FINAL"]),
                    macro_end_schedule=time_to_str(row["HORARIO FINAL MACRO"]),
                    cluster=normalize_text(row["GRUPO"]),
                    is_active=True
                )

                db.add(person)
                db.flush()  # importante para garantizar que la persona exista antes de la autorización
                persons_map[document] = person
            else:
                # Mantener datos sincronizados sin alterar tu lógica general
                person.full_name = normalize_text(row["NOMBRE"]) or person.full_name
                person.role = normalize_text(row["CARGO"]) or person.role
                person.management_unit = normalize_text(row["UNIDAD DIRECTIVA"])
                person.strategic_unit = normalize_text(row["UNIDAD ESTRATEGICA"])
                person.organizational_unit = normalize_text(row["UNIDAD ORGANIZATIVA"])
                person.schedule = time_to_str(row["HORARIO"])
                person.start_time = time_to_str(row["HORARIO INICIAL"])
                person.macro_start_schedule = time_to_str(row["HORARIO INICIAL MACRO"])
                person.end_time = time_to_str(row["HORA FINAL"])
                person.macro_end_schedule = time_to_str(row["HORARIO FINAL MACRO"])
                person.cluster = normalize_text(row["GRUPO"])
                person.is_active = True

            # =========================
            # AUTORIZACIÓN
            # =========================
            raw_value = row[date_column]
            allowed = str(raw_value).strip().upper() in [
                "SI", "SÍ", "AUTORIZADO", "PERMITIDO", "TRUE", "1"
            ]

            existing = existing_auths.get(document)

            if existing:
                existing.allowed = allowed
                existing.delivery_place = normalize_text(row["LUGAR DE ENTREGA DE ALMUERZO"])
                existing.valid = True
                existing.weekday = auth_date.weekday()
            else:
                new_auth = MealAuthorization(
                    person_id=document,
                    date=auth_date,
                    weekday=auth_date.weekday(),
                    allowed=allowed,
                    valid=True,
                    delivery_place=normalize_text(row["LUGAR DE ENTREGA DE ALMUERZO"])
                )
                db.add(new_auth)
                existing_auths[document] = new_auth

        db.commit()

    except Exception as e:
        db.rollback()
        raise e