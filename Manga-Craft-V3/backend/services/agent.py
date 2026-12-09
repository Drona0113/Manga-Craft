"""
Agent Loop
Gives the AI tools and keeps calling it until it stops asking for them.

Flow:
  1. Send the conversation (+ the tool menu) to the model.
  2. If the model asks for tools, run them and send the results back.
  3. Repeat until the model replies with plain text.

This is the "agent loop": the model can use several tools across several
rounds before it produces its final answer.
"""


import logging

from services.ai_service import complete_with_tools
from services.tool_executor import execute_tool_call
from services.tool_registry import ALL_TOOLS,TOOL_MAP

logger=logging.getLogger(__name__)

MAX_TOOL_ROUNDS=5

async def run_agent(
        messages:list,
        project_id:str,
        user_id:str,
        tools:list=None,
        registry:dict=None,
)->str:
    """
    Run the conversation until the model answers with plain text.

    messages   : the initial prompt (system + recent turns)
    project_id : trusted value injected into every tool
    user_id    : trusted value injected into every tool
    """
    messages=list(messages)
    tools = tools if tools is not None else ALL_TOOLS
    registry=registry if registry is not None else TOOL_MAP

    for round_number in range(1, MAX_TOOL_ROUNDS + 1):
        assistant_message=await complete_with_tools(messages,tools)
        tool_calls=assistant_message.tool_calls

        if not tool_calls:
            logger.info("Agent finished after %s round(s)", round_number)
            return assistant_message.content or ""

        logger.info(
            "Agent round %s: model requested %s",
            round_number,
            [call.function.name for call in tool_calls],
        )

        messages.append({
            "role":"assistant",
            "content":assistant_message.content,
            "tool_calls":[call.model_dump() for call in tool_calls],
        })

        for tool_call in tool_calls:
            tool_message=await execute_tool_call(tool_call,registry,project_id,user_id)
            logger.info(
                "Tool %s -> %s",
                tool_call.function.name,
                str(tool_message.get("content"))[:200],
            )
            messages.append(tool_message)

    logger.warning("Agent hit MAX_TOOL_ROUNDS (%s)",MAX_TOOL_ROUNDS)
    return "I gathered the project information but couldn't finish.Please try asking again."
        
    
