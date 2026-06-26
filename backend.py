from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

from storage import (
    DEFAULT_DB_PATH,
    create_application,
    delete_application,
    get_application,
    init_db,
    list_applications,
    update_application,
)


class ApplicationIn(BaseModel):
    company: str
    position: str
    recruitment_batch: str = Field(default="正式批", alias="recruitmentBatch")
    applied_date: str = Field(default="", alias="appliedDate")
    application_link: str = Field(default="", alias="applicationLink")
    status: str = "进行中"
    stage: str = "已投递"
    written_test: str = Field(default="", alias="writtenTest")
    interview_round: str = Field(default="", alias="interviewRound")
    interview_date: str = Field(default="", alias="interviewDate")
    experience: str = ""
    termination_reason: str = Field(default="", alias="terminationReason")
    notes: str = ""

    model_config = ConfigDict(populate_by_name=True)


def to_api(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": row["id"],
        "company": row["company"],
        "position": row["position"],
        "recruitmentBatch": row["recruitment_batch"] or "正式批",
        "appliedDate": row["applied_date"] or "",
        "applicationLink": row["application_link"] or "",
        "status": row["status"],
        "stage": row["stage"],
        "writtenTest": row["written_test"] or "",
        "interviewRound": row["interview_round"] or "",
        "interviewDate": row["interview_date"] or "",
        "experience": row["experience"] or "",
        "terminationReason": row["termination_reason"] or "",
        "notes": row["notes"] or "",
        "createdAt": row["created_at"],
        "updatedAt": row["updated_at"],
    }


app = FastAPI(title="Job History API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    init_db(DEFAULT_DB_PATH)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/applications")
def applications() -> list[dict[str, Any]]:
    return [to_api(row) for row in list_applications(DEFAULT_DB_PATH)]


@app.post("/api/applications", status_code=201)
def create(payload: ApplicationIn) -> dict[str, Any]:
    try:
        application_id = create_application(payload.model_dump(), DEFAULT_DB_PATH)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    row = get_application(application_id, DEFAULT_DB_PATH)
    if row is None:
        raise HTTPException(status_code=500, detail="记录保存后无法读取")
    return to_api(row)


@app.put("/api/applications/{application_id}")
def update(application_id: int, payload: ApplicationIn) -> dict[str, Any]:
    if get_application(application_id, DEFAULT_DB_PATH) is None:
        raise HTTPException(status_code=404, detail="记录不存在")

    try:
        update_application(application_id, payload.model_dump(), DEFAULT_DB_PATH)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    row = get_application(application_id, DEFAULT_DB_PATH)
    if row is None:
        raise HTTPException(status_code=404, detail="记录不存在")
    return to_api(row)


@app.delete("/api/applications/{application_id}", status_code=204, response_class=Response)
def delete(application_id: int) -> Response:
    if get_application(application_id, DEFAULT_DB_PATH) is None:
        raise HTTPException(status_code=404, detail="记录不存在")
    delete_application(application_id, DEFAULT_DB_PATH)
    return Response(status_code=204)
