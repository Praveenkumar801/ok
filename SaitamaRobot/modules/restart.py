import os
import sys

from pyrogram import filters
from pyrogram.types import Message

from SaitamaRobot import pbot, DEV_USERS


@pbot.on_message(filters.command("restartash") & filters.user(DEV_USERS))
async def restart(_: pbot, m: Message):
    await m.reply_text("Restarting...")
    args = [sys.executable, "-m", "SaitamaRobot"]
    os.execl(sys.executable, *args)
