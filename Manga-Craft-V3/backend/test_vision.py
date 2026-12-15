"""
Temporary check for M2: do the panel tools return a description?
Run with: python test_vision.py  (from the backend/ directory)
"""

import asyncio
from config.database import Database
from models import User, Project, Conversation, Message, ProjectMemory, Panel
from services.tools.panel_tools import analyze_panel

PROJECT_ID = "6afabdcc54a64deb6be61623"   # your Haikyu Story project
USER_ID = "6afabc2e54a64deb6be61622"      # replace with the real user id
PANEL_ID = "6b06a78ec7417a3a1f20fec2"     # from MongoDB panels collection

async def main():
    await Database.connect()
    await Database.init_models([User, Project, Conversation, Message, ProjectMemory, Panel])
    result = await analyze_panel(PROJECT_ID, USER_ID, PANEL_ID)
    print(result)
    await Database.close()

asyncio.run(main())