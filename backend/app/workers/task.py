import json
import time
from datetime import datetime, timezone
from pathlib import Path

from celery import shared_task
from sqlalchemy import select

from app.config import settings
from app.database import SessionLocal
from app.models.job import Job, JobStatus
from app.utils.files import read_csv_summary

MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = 5


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def process_text(text: str) -> dict:
    words = text.split()
    characters = len(text)
    unique_words = len({
        word.lower().strip(".,!?;:()[]{}\"'") 
        for word in words
        })

    return {
        "word_count": len(words),
        "character_count": characters,
        "unique_word_count": unique_words,
        "summary": {
            "average_word_length": round(
                sum(len(word) for word in words) / len(words), 2
            ) if words else 0,
            "longest_word": max(words, key=len) if words else "",
        },
    }


def generate_report(payload: dict) -> dict:
    metrics = payload["metrics"]
    total = sum(metrics.values())
    count = len(metrics)
    average = total / count if count else 0
    maximum_key = max(metrics, key=metrics.get)
    minimum_key = min(metrics, key=metrics.get)

    report = {
        "title": payload["title"],
        "generated_at": utc_now().isoformat(),
        "metric_count": count,
        "total": total,
        "average": round(average, 4),
        "highest_metric": {
            "key": maximum_key,
            "value": metrics[maximum_key],
        },
        "lowest_metric": {
            "key": minimum_key,
            "value": metrics[minimum_key],
        },
        "notes": payload.get("notes"),
    }

    reports_dir = settings.UPLOAD_DIR / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    report_path = reports_dir / f"{payload['title'].replace(' ', '_')}.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    report["saved_to"] = str(report_path)

    return report


@shared_task(
    bind=True,
    name="app.workers.tasks.execute_job",
    max_retries=MAX_RETRIES,
    autoretry_for=(ConnectionError, TimeoutError),
    retry_backoff=True,
    retry_backoff_max=60,
    retry_jitter=True,
)
def execute_job(self, job_id: str):
    db = SessionLocal()

    try:
        job = db.execute(
            select(Job).where(Job.id == job_id)
        ).scalar_one_or_none()

        if job is None:
            return {"status": "JOB_NOT_FOUND"}

        # Do not restart or overwrite a terminal job.
        if job.status in {
            JobStatus.SUCCESS,
            JobStatus.FAILED,
            JobStatus.CANCELLED,
        }:
            return {"status": job.status.value}

        job.status = JobStatus.PROCESSING
        job.started_at = utc_now()
        db.commit()

        try:
            if job.task_type == "TEXT_PROCESSING":
                result = process_text(job.payload["text"])

            elif job.task_type == "FILE_PROCESSING":
                file_path = Path(job.payload["file_path"])
                result = read_csv_summary(file_path)

            elif job.task_type == "REPORT_GENERATION":
                result = generate_report(job.payload)

            else:
                raise ValueError("Unsupported task type")

            job.result = result
            job.status = JobStatus.SUCCESS
            job.completed_at = utc_now()
            db.commit()

            return {"status": "SUCCESS", "job_id": job.id}

        except ValueError as exc:
            # Permanent validation error: no retry.
            job.status = JobStatus.FAILED
            job.error_message = str(exc)
            job.completed_at = utc_now()
            db.commit()

            return {"status": "FAILED", "reason": str(exc)}

        except (ConnectionError, TimeoutError) as exc:
            job.retry_count += 1
            db.commit()

            if self.request.retries >= MAX_RETRIES:
                job.status = JobStatus.FAILED
                job.error_message = f"Retry limit reached: {exc}"
                job.completed_at = utc_now()
                db.commit()

                return {"status": "FAILED", "reason": str(exc)}

            raise

        except Exception as exc:
            job.status = JobStatus.FAILED
            job.error_message = f"Unexpected task failure: {type(exc).__name__}"
            job.completed_at = utc_now()
            db.commit()

            return {"status": "FAILED", "reason": str(exc)}

    finally:
        db.close()