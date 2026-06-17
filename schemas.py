from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ExportLogs(BaseModel):
    user_id: int
    format: str
    record_count: int
    file_snapshot: Optional[str]=None
    exported_at_dt: Optional[Any]=None


class ReadExportLogs(BaseModel):
    user_id: int
    format: str
    record_count: int
    file_snapshot: Optional[str]=None
    exported_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FieldTemplates(BaseModel):
    user_id: int
    name: str
    fields_json: str
    created_at_dt: Optional[Any]=None


class ReadFieldTemplates(BaseModel):
    user_id: int
    name: str
    fields_json: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ImportLogs(BaseModel):
    user_id: int
    template_id: int
    source_format: str
    total_rows: int
    imported_rows: int
    failed_rows: int
    field_mapping_json: Optional[str]=None
    imported_at_dt: Optional[Any]=None


class ReadImportLogs(BaseModel):
    user_id: int
    template_id: int
    source_format: str
    total_rows: int
    imported_rows: int
    failed_rows: int
    field_mapping_json: Optional[str]=None
    imported_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProfileRecords(BaseModel):
    template_id: int
    data_json: str
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfileRecords(BaseModel):
    template_id: int
    data_json: str
    tags: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RecordSearchFilters(BaseModel):
    user_id: int
    name: str
    filter_json: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRecordSearchFilters(BaseModel):
    user_id: int
    name: str
    filter_json: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecordSearchFilters(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    filter_json: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRecordSearchFiltersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    filter_json: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFieldTemplates(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    fields_json: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfileRecords(BaseModel):
    template_id: Union[int, float] = Field(...)
    data_json: str = Field(..., max_length=100)
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostExportLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    format: str = Field(..., max_length=10)
    record_count: Union[int, float] = Field(...)
    file_snapshot: Optional[str]=None
    exported_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutExportLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    format: str = Field(..., max_length=10)
    record_count: Union[int, float] = Field(...)
    file_snapshot: Optional[str]=None
    exported_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfileRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    template_id: Union[int, float] = Field(...)
    data_json: str = Field(..., max_length=100)
    tags: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostImportLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    template_id: Union[int, float] = Field(...)
    source_format: str = Field(..., max_length=10)
    total_rows: Union[int, float] = Field(...)
    imported_rows: Union[int, float] = Field(...)
    failed_rows: Union[int, float] = Field(...)
    field_mapping_json: Optional[str]=None
    imported_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutImportLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    template_id: Union[int, float] = Field(...)
    source_format: str = Field(..., max_length=10)
    total_rows: Union[int, float] = Field(...)
    imported_rows: Union[int, float] = Field(...)
    failed_rows: Union[int, float] = Field(...)
    field_mapping_json: Optional[str]=None
    imported_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFieldTemplatesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    fields_json: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetRecordSearchFiltersIdQueryParams(BaseModel):
    """Query parameter validation for get_record_search_filters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfileRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_profile_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecordSearchFiltersIdQueryParams(BaseModel):
    """Query parameter validation for delete_record_search_filters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFieldTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for get_field_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetExportLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_export_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfileRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_profile_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetImportLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_import_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteImportLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_import_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFieldTemplatesIdQueryParams(BaseModel):
    """Query parameter validation for delete_field_templates_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteExportLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_export_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
