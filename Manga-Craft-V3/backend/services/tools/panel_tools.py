"""
Panel Tools
The functions the AI can ask us to run to "see" a manga panel.

Every function:
- takes project_id and user_id (injected by our server, never by the AI)
- is async (it loads the panel from MongoDB through Beanie)
- returns a plain string (easy for the AI to read back)

The AI never touches the image directly. It asks us to run a tool; we load
the panel file and ask the vision model, then hand back the text answer.
"""

import logging

from models import Panel
from services.vision_service import analyze_image

logger = logging.getLogger(__name__)

# Instructs the vision model to read tones honestly on black-and-white
# panels, instead of guessing colors it cannot actually see.
TONALITY_INSTRUCTION = (
    "This may be a black-and-white manga panel. Describe only what is "
    "visible in tones (dark, light, mid-gray). Do NOT guess or infer "
    "colors. If something cannot be determined, say 'not visible'."
)

async def _load_panel_file(project_id: str, user_id: str, panel_id: str):
    """Fetch a panel that belongs to this project and user."""
    panel = await Panel.get(panel_id)
    if not panel:
        return None, "Panel not found."
    if panel.project_id != project_id or panel.user_id != user_id:
        return None, "Panel not found or not authorized."
    return panel, None

async def analyze_panel(project_id: str, user_id: str, panel_id: str) -> str:
    """Describe a manga panel: camera angle, composition, characters, mood."""
    panel, error = await _load_panel_file(project_id, user_id, panel_id)
    if error:
        return error

    question = (
        f"{TONALITY_INSTRUCTION}\n\n"
        "Analyze this manga panel in detail: camera angle, composition, "
        "characters, and mood."
    )
    return await analyze_image(panel.file_path, question)

async def composition_analysis(project_id: str, user_id: str, panel_id: str) -> str:
    """Analyze the composition and layout of a manga panel."""
    panel, error = await _load_panel_file(project_id, user_id, panel_id)
    if error:
        return error

    question = (
        f"{TONALITY_INSTRUCTION}\n\n"
        "Analyze the composition of this manga panel: camera angle, framing, "
        "panel layout, use of negative space, and how the eye flows through "
        "the frame."
    )
    return await analyze_image(panel.file_path, question)