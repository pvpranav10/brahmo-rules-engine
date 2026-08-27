from database_service.supabase_client import get_entry_level_on_dept
from models.candidate_set import Input

def get_entry_point_for_user(input:Input):
    return get_entry_level_on_dept(input.dept, input.ceiling_level)
    