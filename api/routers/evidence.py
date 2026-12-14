"""Evidence management endpoints."""

from fastapi import APIRouter, Depends

from api.dependencies import require_roles
from common.db import DatabaseManager

router = APIRouter()

@router.get("/")
def get_evidence(current_user: dict = Depends(require_roles(["admin", "lead_examiner", "examiner", "reviewer"]))):
    db = DatabaseManager()
    return db.get_all_artifacts()

@router.get("/audit")
def get_audit_entries(current_user: dict = Depends(require_roles(["admin", "auditor"]))):
    db = DatabaseManager()
    return db.get_all_audit_entries()
