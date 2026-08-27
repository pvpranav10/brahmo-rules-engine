from pydantic import BaseModel
from typing import List

class Input(BaseModel):
    org_id: str = "supra"
    role: str
    ceiling_level: int
    dept: str
    write_ceiling: int | None = None
    compliance_clearing: List[str] = []