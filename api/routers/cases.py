"""Case management endpoints."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from api.dependencies import require_roles

router = APIRouter()

class CaseCreate(BaseModel):
    case_number: str
    title: str
    description: str | None = None

MOCK_CASES = []

@router.post("/", dependencies=[Depends(require_roles(["admin", "lead_examiner"]))])
def create_case(case: CaseCreate, current_user: dict = Depends(require_roles(["admin", "lead_examiner"]))):
    new_case = case.model_dump()
    new_case["created_by"] = current_user.get("sub")
    MOCK_CASES.append(new_case)
    return new_case

@router.get("/")
def list_cases(current_user: dict = Depends(require_roles(["admin", "lead_examiner", "examiner", "reviewer"]))):
    return MOCK_CASES
