from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_record_search_filters(
    request: Request,
    db: Session,
):

    query = db.query(models.RecordSearchFilters)

    record_search_filters_all = query.all()
    record_search_filters_all = (
        [new_data.to_dict() for new_data in record_search_filters_all]
        if record_search_filters_all
        else record_search_filters_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"record_search_filters_all": record_search_filters_all},
    }
    return res


async def get_record_search_filters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecordSearchFilters)
    query = query.filter(and_(models.RecordSearchFilters.id == id))

    record_search_filters_one = query.first()

    record_search_filters_one = (
        (
            record_search_filters_one.to_dict()
            if hasattr(record_search_filters_one, "to_dict")
            else vars(record_search_filters_one)
        )
        if record_search_filters_one
        else record_search_filters_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"record_search_filters_one": record_search_filters_one},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_profile_records(
    request: Request,
    db: Session,
):

    query = db.query(models.ProfileRecords)

    profile_records_all = query.all()
    profile_records_all = (
        [new_data.to_dict() for new_data in profile_records_all]
        if profile_records_all
        else profile_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profile_records_all": profile_records_all},
    }
    return res


async def get_profile_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProfileRecords)
    query = query.filter(and_(models.ProfileRecords.id == id))

    profile_records_one = query.first()

    profile_records_one = (
        (
            profile_records_one.to_dict()
            if hasattr(profile_records_one, "to_dict")
            else vars(profile_records_one)
        )
        if profile_records_one
        else profile_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profile_records_one": profile_records_one},
    }
    return res


async def get_import_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.ImportLogs)

    import_logs_all = query.all()
    import_logs_all = (
        [new_data.to_dict() for new_data in import_logs_all]
        if import_logs_all
        else import_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"import_logs_all": import_logs_all},
    }
    return res


async def get_export_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.ExportLogs)

    export_logs_all = query.all()
    export_logs_all = (
        [new_data.to_dict() for new_data in export_logs_all]
        if export_logs_all
        else export_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"export_logs_all": export_logs_all},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_field_templates(
    request: Request,
    db: Session,
):

    query = db.query(models.FieldTemplates)

    field_templates_all = query.all()
    field_templates_all = (
        [new_data.to_dict() for new_data in field_templates_all]
        if field_templates_all
        else field_templates_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_templates_all": field_templates_all},
    }
    return res


async def post_record_search_filters(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecordSearchFilters,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    filter_json: str = raw_data.filter_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "filter_json": filter_json,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_record_search_filters = models.RecordSearchFilters(**record_to_be_added)
    db.add(new_record_search_filters)
    db.commit()
    db.refresh(new_record_search_filters)
    record_search_filters_inserted_record = new_record_search_filters.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "record_search_filters_inserted_record": record_search_filters_inserted_record
        },
    }
    return res


async def put_record_search_filters_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecordSearchFiltersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    filter_json: str = raw_data.filter_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.RecordSearchFilters)
    query = query.filter(and_(models.RecordSearchFilters.id == id))
    record_search_filters_edited_record = query.first()

    if record_search_filters_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "filter_json": filter_json,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(record_search_filters_edited_record, key, value)

        db.commit()

        db.refresh(record_search_filters_edited_record)

        record_search_filters_edited_record = (
            record_search_filters_edited_record.to_dict()
            if hasattr(record_search_filters_edited_record, "to_dict")
            else vars(record_search_filters_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "record_search_filters_edited_record": record_search_filters_edited_record
        },
    }
    return res


async def delete_record_search_filters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecordSearchFilters)
    query = query.filter(and_(models.RecordSearchFilters.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        record_search_filters_deleted = record_to_delete.to_dict()
    else:
        record_search_filters_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"record_search_filters_deleted": record_search_filters_deleted},
    }
    return res


async def get_field_templates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FieldTemplates)
    query = query.filter(and_(models.FieldTemplates.id == id))

    field_templates_one = query.first()

    field_templates_one = (
        (
            field_templates_one.to_dict()
            if hasattr(field_templates_one, "to_dict")
            else vars(field_templates_one)
        )
        if field_templates_one
        else field_templates_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_templates_one": field_templates_one},
    }
    return res


async def post_field_templates(
    request: Request,
    db: Session,
    raw_data: schemas.PostFieldTemplates,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    fields_json: str = raw_data.fields_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "fields_json": fields_json,
        "created_at_dt": created_at_dt,
    }
    new_field_templates = models.FieldTemplates(**record_to_be_added)
    db.add(new_field_templates)
    db.commit()
    db.refresh(new_field_templates)
    field_templates_inserted_record = new_field_templates.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_templates_inserted_record": field_templates_inserted_record},
    }
    return res


async def post_profile_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfileRecords,
):
    template_id: Union[int, float] = raw_data.template_id
    data_json: str = raw_data.data_json
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "tags": tags,
        "data_json": data_json,
        "template_id": template_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_profile_records = models.ProfileRecords(**record_to_be_added)
    db.add(new_profile_records)
    db.commit()
    db.refresh(new_profile_records)
    profile_records_inserted_record = new_profile_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profile_records_inserted_record": profile_records_inserted_record},
    }
    return res


async def get_export_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExportLogs)
    query = query.filter(and_(models.ExportLogs.id == id))

    export_logs_one = query.first()

    export_logs_one = (
        (
            export_logs_one.to_dict()
            if hasattr(export_logs_one, "to_dict")
            else vars(export_logs_one)
        )
        if export_logs_one
        else export_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"export_logs_one": export_logs_one},
    }
    return res


async def post_export_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostExportLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    format: str = raw_data.format
    record_count: Union[int, float] = raw_data.record_count
    file_snapshot: str = raw_data.file_snapshot
    exported_at_dt: str = convert_to_datetime(raw_data.exported_at_dt)

    record_to_be_added = {
        "format": format,
        "user_id": user_id,
        "record_count": record_count,
        "file_snapshot": file_snapshot,
        "exported_at_dt": exported_at_dt,
    }
    new_export_logs = models.ExportLogs(**record_to_be_added)
    db.add(new_export_logs)
    db.commit()
    db.refresh(new_export_logs)
    export_logs_inserted_record = new_export_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"export_logs_inserted_record": export_logs_inserted_record},
    }
    return res


async def put_export_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutExportLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    format: str = raw_data.format
    record_count: Union[int, float] = raw_data.record_count
    file_snapshot: str = raw_data.file_snapshot
    exported_at_dt: str = convert_to_datetime(raw_data.exported_at_dt)

    query = db.query(models.ExportLogs)
    query = query.filter(and_(models.ExportLogs.id == id))
    export_logs_edited_record = query.first()

    if export_logs_edited_record:
        for key, value in {
            "id": id,
            "format": format,
            "user_id": user_id,
            "record_count": record_count,
            "file_snapshot": file_snapshot,
            "exported_at_dt": exported_at_dt,
        }.items():
            setattr(export_logs_edited_record, key, value)

        db.commit()

        db.refresh(export_logs_edited_record)

        export_logs_edited_record = (
            export_logs_edited_record.to_dict()
            if hasattr(export_logs_edited_record, "to_dict")
            else vars(export_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"export_logs_edited_record": export_logs_edited_record},
    }
    return res


async def put_profile_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfileRecordsId,
):
    id: str = raw_data.id
    template_id: Union[int, float] = raw_data.template_id
    data_json: str = raw_data.data_json
    tags: str = raw_data.tags
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ProfileRecords)
    query = query.filter(and_(models.ProfileRecords.id == id))
    profile_records_edited_record = query.first()

    if profile_records_edited_record:
        for key, value in {
            "id": id,
            "tags": tags,
            "data_json": data_json,
            "template_id": template_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(profile_records_edited_record, key, value)

        db.commit()

        db.refresh(profile_records_edited_record)

        profile_records_edited_record = (
            profile_records_edited_record.to_dict()
            if hasattr(profile_records_edited_record, "to_dict")
            else vars(profile_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profile_records_edited_record": profile_records_edited_record},
    }
    return res


async def delete_profile_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProfileRecords)
    query = query.filter(and_(models.ProfileRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profile_records_deleted = record_to_delete.to_dict()
    else:
        profile_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profile_records_deleted": profile_records_deleted},
    }
    return res


async def get_import_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ImportLogs)
    query = query.filter(and_(models.ImportLogs.id == id))

    import_logs_one = query.first()

    import_logs_one = (
        (
            import_logs_one.to_dict()
            if hasattr(import_logs_one, "to_dict")
            else vars(import_logs_one)
        )
        if import_logs_one
        else import_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"import_logs_one": import_logs_one},
    }
    return res


async def post_import_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostImportLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    template_id: Union[int, float] = raw_data.template_id
    source_format: str = raw_data.source_format
    total_rows: Union[int, float] = raw_data.total_rows
    imported_rows: Union[int, float] = raw_data.imported_rows
    failed_rows: Union[int, float] = raw_data.failed_rows
    field_mapping_json: str = raw_data.field_mapping_json
    imported_at_dt: str = convert_to_datetime(raw_data.imported_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "total_rows": total_rows,
        "failed_rows": failed_rows,
        "template_id": template_id,
        "imported_rows": imported_rows,
        "source_format": source_format,
        "imported_at_dt": imported_at_dt,
        "field_mapping_json": field_mapping_json,
    }
    new_import_logs = models.ImportLogs(**record_to_be_added)
    db.add(new_import_logs)
    db.commit()
    db.refresh(new_import_logs)
    import_logs_inserted_record = new_import_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"import_logs_inserted_record": import_logs_inserted_record},
    }
    return res


async def put_import_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutImportLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    template_id: Union[int, float] = raw_data.template_id
    source_format: str = raw_data.source_format
    total_rows: Union[int, float] = raw_data.total_rows
    imported_rows: Union[int, float] = raw_data.imported_rows
    failed_rows: Union[int, float] = raw_data.failed_rows
    field_mapping_json: str = raw_data.field_mapping_json
    imported_at_dt: str = convert_to_datetime(raw_data.imported_at_dt)

    query = db.query(models.ImportLogs)
    query = query.filter(and_(models.ImportLogs.id == id))
    import_logs_edited_record = query.first()

    if import_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "total_rows": total_rows,
            "failed_rows": failed_rows,
            "template_id": template_id,
            "imported_rows": imported_rows,
            "source_format": source_format,
            "imported_at_dt": imported_at_dt,
            "field_mapping_json": field_mapping_json,
        }.items():
            setattr(import_logs_edited_record, key, value)

        db.commit()

        db.refresh(import_logs_edited_record)

        import_logs_edited_record = (
            import_logs_edited_record.to_dict()
            if hasattr(import_logs_edited_record, "to_dict")
            else vars(import_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"import_logs_edited_record": import_logs_edited_record},
    }
    return res


async def delete_import_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ImportLogs)
    query = query.filter(and_(models.ImportLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        import_logs_deleted = record_to_delete.to_dict()
    else:
        import_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"import_logs_deleted": import_logs_deleted},
    }
    return res


async def put_field_templates_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFieldTemplatesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    fields_json: str = raw_data.fields_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FieldTemplates)
    query = query.filter(and_(models.FieldTemplates.id == id))
    field_templates_edited_record = query.first()

    if field_templates_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "fields_json": fields_json,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(field_templates_edited_record, key, value)

        db.commit()

        db.refresh(field_templates_edited_record)

        field_templates_edited_record = (
            field_templates_edited_record.to_dict()
            if hasattr(field_templates_edited_record, "to_dict")
            else vars(field_templates_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_templates_edited_record": field_templates_edited_record},
    }
    return res


async def delete_field_templates_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FieldTemplates)
    query = query.filter(and_(models.FieldTemplates.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        field_templates_deleted = record_to_delete.to_dict()
    else:
        field_templates_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"field_templates_deleted": field_templates_deleted},
    }
    return res


async def delete_export_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ExportLogs)
    query = query.filter(and_(models.ExportLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        export_logs_deleted = record_to_delete.to_dict()
    else:
        export_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"export_logs_deleted": export_logs_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """q_pOHoDEfyU6y_ORWdj5PEz5FtldYbbuDeBbgiM2L5s="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhbmFuZC5yb2xsMUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJlZjNkYmE2ZTk1ODE0M2Y5YTlhODJlMWE0M2RlN2E2YiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBbmFuZG4iLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODIyNzU1ODUsICJleHBpcnlfdGltZSI6IDE3ODIyNzU1ODV9FoHYbsEjeO3lVEW_wtYRY8x7_QciBSXuTT8tzUWyEMU-lPfa2RTwH5tWunCAZHjF263r0bvEefi9XS5DfbzCCA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_f02c390f468d45088668aa9c43e5b750",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """q_pOHoDEfyU6y_ORWdj5PEz5FtldYbbuDeBbgiM2L5s="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """q_pOHoDEfyU6y_ORWdj5PEz5FtldYbbuDeBbgiM2L5s=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
