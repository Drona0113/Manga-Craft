"""
Tool Executor
Runs a tool the AI asked for and returns the result in the shape the model
expects back.

The AI never touches the database directly -- it only *asks* us to run a tool.
This file decides whether to obey, runs the matching function, and formats the
result as a "tool" message the model can read.
"""

import json
import logging
logger=logging.getLogger(__name__)

PROTECTED_ARGUMENTS=("project_id","user_id")

def build_tool_message(tool_call_id:str,content:str)->dict:
    """
    Build a "tool" message the model can read.
    """
    return {
        "role":"tool",
        "tool_call_id":tool_call_id,
        "content":content,
    }

async def execute_tool_call(
    tool_call,
    registry:dict,
    project_id:str,
    user_id:str,
)->dict:
    """
    Run one tool call requested by the AI.

    tool_call  : the model's request (.function.name and .function.arguments)
    registry   : {tool_name: async_function}
    project_id : trusted value injected by our server (never from the model)
    user_id    : trusted value injected by our server (never from the model)
    """

    tool_name=tool_call.function.name
    tool_fn=registry.get(tool_name)

    if tool_fn is None:
        logger.warning("AI requested unknown tool : %s",tool_name)
        return build_tool_message(tool_call.id,f"Unknown tool:{tool_name}")
    try:
        raw_arguments=tool_call.function.arguments or "{}"
        arguments=json.loads(raw_arguments)
    except json.JSONDecodeError:
        logger.warning("Invalid JSON arguments for tool %s", tool_name)
        return build_tool_message(tool_call.id, "Invalid tool arguments.")

    for key in PROTECTED_ARGUMENTS:
        arguments.pop(key,None)

    try:
        result=await tool_fn(project_id=project_id,user_id=user_id,**arguments)
    except Exception as error:
        logger.error("Tool %s failes: %s",tool_name,error)
        return build_tool_message(tool_call.id,f"Tool failed: {error}")

    return build_tool_message(tool_call.id,str(result))
