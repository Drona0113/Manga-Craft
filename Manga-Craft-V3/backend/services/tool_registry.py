"""
Tool Registry
Links tool names to the functions that run them, and lists the schemas we
hand to the AI.

save_project_memory is intentionally NOT in TOOL_MAP or ALL_TOOLS. It is a
write tool; it stays dormant until the approval UI exists, so the AI cannot
pollute project memory.
"""

from services.tool_schemas import (
    GET_PROJECT_MEMORY_TOOL,
    SEARCH_PROJECT_TOOL,
    GET_PROJECT_CONTEXT_TOOL,
    ANALYZE_PANEL_TOOL,
    COMPOSITION_ANALYSIS_TOOL,
)

from services.tools.memory_tools import (
    get_project_memory,
    search_project,
    get_project_context,
)

from services.tools.panel_tools import (
    analyze_panel,
    composition_analysis,
)

TOOL_MAP={
    "get_project_memory":get_project_memory,
    "search_project":search_project,
    "get_project_context":get_project_context,
    "analyze_panel":analyze_panel,
    "composition_analysis":composition_analysis,
}

ALL_TOOLS=[
    GET_PROJECT_MEMORY_TOOL,
    SEARCH_PROJECT_TOOL,
    GET_PROJECT_CONTEXT_TOOL,
    ANALYZE_PANEL_TOOL,
    COMPOSITION_ANALYSIS_TOOL,
]