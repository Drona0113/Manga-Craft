"""
Tool Schemas
JSON descriptions of the tools we offer the AI.

These schemas do not run anything. They are a "menu" we hand the model so
it can learn which tools exist and how to call them. The model reads a
schema, then asks us to run the matching tool.

Shape required by the API:
    {"type": "function", "function": {"name", "description", "parameters"}}

Note: project_id / user_id are intentionally NOT here. The AI must never
choose whose project it touches -- our server injects those two values.
"""

from schemas.memory import MEMORY_TYPES

GET_PROJECT_MEMORY_TOOL={
    "type":"function",
    "function":{
        "name":"get_project_memory",
        "description":(
            "Retrieve the project's stored memories, optionally filtered by type. "
            "Use this for broad requests such as 'what is remembered about this "
            "project', 'show me the character information', or 'what has been "
            "established so far'. For a single targeted fact, use search_project."
        ),
        "parameters":{
            "type":"object",
            "properties":{
                "memory_type":{
                    "type":["string","null"],
                    "enum":MEMORY_TYPES,
                    "description":(
                        "Optional category to filter by. If omitted, all "
                        "memories are returned."
                    ),
                }
            },
            "required":[],
        },
    },
}

SEARCH_PROJECT_TOOL={
    "type":"function",
    "function":{
        "name":"search_project",
        "description": (
            "Search the project's stored memories for a specific piece of "
            "information, such as 'what is Kageyama's jersey number?'. Use this "
            "for targeted questions about facts already established in the project."
        ),
        "parameters":{
            "type":"object",
            "properties":{
                "query":{
                    "type":"string",
                    "description":"The topic or fact to search for."
                }
            },
            "required":["query"],
        },
    },
}

GET_PROJECT_CONTEXT_TOOL={
    "type":"function",
    "function":{
        "name":"get_project_context",
        "description": (
            "Return a full summary of the project: its name, description, and "
            "all stored memories grouped by type. Use this when the user wants a "
            "complete overview of the whole project rather than one detail."
        ),
        "parameters":{
            "type":"object",
            "properties":{},
            "required":[],
        },
    },
}

SAVE_PROJECT_MEMORY_TOOL={
    "type":"function",
    "function":{
        "name":"save_project_memory",
        "description": (
            "Save a new project fact or decision to persistent memory. Use this "
            "when the user establishes, declares, corrects, or updates project "
            "information (for example 'Kageyama fights with arrogance'). Do not "
            "use this to answer questions."
        ),
        "parameters":{
            "type":"object",
            "properties":{
                "memory_type":{
                    "type":"string",
                    "enum":MEMORY_TYPES,
                    "description":"The category of information to save.",
                },
                "title":{
                    "type":"string",
                    "description":"A short title for this memory",
                },
                "content":{
                    "type":"string",
                    "description":"The fact or information to remember..",
                },
            },
            "required":["memory_type","title","content"],
        },
    },
}