import csv
import uuid
from pathlib import Path

from fastapi import UploadFile

from app.config import settings

from backend.app.config import settings


ALLOWED_EXTENSIONS={".csv"}

MAX_SIZE_BYTES=settings.MAX_UPLOAD_SIZE_MB*1024*1024

def validate_and_save_csv(file:UploadFile)->Path:
    extension=Path(file.filename or"").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("only CSV files are allowed")

    settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    file_id=uuid.uuid4().hex
    destination=settings.UPLOAD_DIR / f"{file_id}.csv"

    with destination.open("wb") as output:
        total_size=0

        while chunk:= file.file.read(1024*1024):
            total_size+=len(chunk)

            if total_size> MAX_SIZE_BYTES:
                destination.unlink(missing_ok=True)
                raise ValueError(
                    f"File exceeds maximum size of {settings.MAX_UPLOAD_SIZE_MB} MB"
                )
            output.write(chunk)

    return destination


def read_csv_summary(path:Path)-> dict:

    with path.open("r", encoding="utf-8-sig", newline="")as csv_file:
        reader=csv.reader(csv_file)

        try:
            headers=next(reader)
        except StopIteration:
            raise ValueError("CSV file is empty")

        if not headers:
            raise ValueError("CSV file has no headers")

        row_count=0
        sample_rows=[]

        for row in reader:
            row_count+=1

            if len(sample_rows)<5:
                sample_rows.append(row)

        if row_count==0:
            raise ValueError("CSV file has no data rows")

        return{
            "row_count": row_count,
            "column_count": len(headers),
            "columns": headers,
            "sample_rows": sample_rows,
        }