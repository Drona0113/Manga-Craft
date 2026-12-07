"""
Memory Tools
The actual functions the AI can ask us to run for project memory.

Every function:
- takes project_id and user_id (injected by our server, never by the AI)
- is async (it queries MongoDB through Beanie)
- returns a plain string (easy for the AI to read back)
"""

import re
import logging
from typing import Optional
from models import ProjectMemory,Project
from services.context_builder import build_project_context

logger=logging.getLogger(__name__)

MAX_SEARCH_RESULTS=20

def _format(memory)->str:
    return f"[{memory.type}] {memory.title}:{memory.content}"

async def get_project_memory(
        project_id:str,
        user_id:str,
        memory_type:Optional[str]=None,
)->str:
    query={"project_id":project_id,"user_id":user_id}
    if memory_type:
        query["type"]=memory_type

    memories=await ProjectMemory.find(query).to_list()

    if not memories:
        if memory_type:
            return f"No memories of type '{memory_type}' found."
        return "No project memories found."

    lines=[f"Project memories ({len(memories)}):"]
    lines.extend(_format(memory) for memory in memories[:MAX_SEARCH_RESULTS])
    return "\n".join(lines)

async def search_project(
        project_id:str,
        user_id:str,
        query:str,
)->str:

    pattern={"$regex":re.escape(query), "$options":"i"}
    filters={
        "project_id":project_id,
        "user_id":user_id,
        "$or":[
            {"title":pattern},
            {"content":pattern},
            {"tags":pattern},
        ],
    }
    memories=await ProjectMemory.find(filters).to_list()
    if not memories:
        return f"No memories matched '{query}'."
    lines=[f"Project memories ({len(memories)}):"]
    lines.extend(_format(memory) for memory in memories[:MAX_SEARCH_RESULTS])
    return "\n".join(lines)

async def get_project_context(project_id:str,user_id:str)->str:
    project=await Project.get(project_id)
    if not project or project.user_id!=user_id:
        return "Project not found or not authorized."
    content=await build_project_context(project_id)
    return content or "This project has no content yet."

async def save_project_memory(
  project_id:str,
  user_id:str,
  memory_type:str,
  title:str,
  content:str,
)->str:
    """
    Save a new memory.

    NOT registered with the AI yet -- it is a write tool and waits for the
    approval UI so it cannot pollute project memory.
    """
    memory=ProjectMemory(
        project_id=project_id,
        user_id=user_id,
        type=memory_type,
        title=title,
        content=content,
    )
    await memory.insert()
    return f"Memory saved: [{memory_type}] {title}"
