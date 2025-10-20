import os
import asyncio
import importlib
import threading
import platform
from flask import Flask
from pyrogram import idle
from pyrogram.types import BotCommand
from PratikBots import LOGGER, PratikBots, load_clone_owners
from PratikBots.modules import ALL_MODULES
from PratikBots.modules.Clone import restart_bots
from config import OWNER_ID

# -------------------- Flask Setup -------------------- #
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running fine ✅"

def run_flask():
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))

# -------------------- Async Boot with Watchdog -------------------- #
async def anony_boot():
    while True:
        try:
            # ✅ Only start if not connected
            if not PratikBots.is_connected:
                await PratikBots.start()

            try:
                await PratikBots.send_message(int(OWNER_ID), f"**{getattr(PratikBots, 'mention', 'Bot')} is started ✅**")
            except Exception:
                LOGGER.info("Bot started, but failed to notify owner.")

            await load_clone_owners()
            asyncio.create_task(restart_bots())

            for all_module in ALL_MODULES:
                importlib.import_module(f"PratikBots.modules.{all_module}")
                LOGGER.info(f"Imported module: {all_module}")

            try:
                await PratikBots.set_bot_commands([
                    BotCommand("start", "Start the bot"),
                    BotCommand("clone", "Make your own reaction bot"),
                    BotCommand("cloned", "Get cloned bot list"),
                    BotCommand("ping", "Check bot status"),
                    BotCommand("id", "Get user ID"),
                    BotCommand("stats", "Bot stats"),
                    BotCommand("gcast", "Broadcast message"),
                ])
            except Exception as ex:
                LOGGER.error(f"Failed to set bot commands: {ex}")

            LOGGER.info(f"@{getattr(PratikBots, 'username', 'Unknown')} started successfully.")
            await idle()

        except Exception as ex:
            LOGGER.error(f"Bot crashed or disconnected: {ex}")
            await asyncio.sleep(5)

        finally:
            if PratikBots.is_connected:
                await PratikBots.stop()
            await asyncio.sleep(2)

# -------------------- Main -------------------- #
if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()

    if platform.system() != "Windows":
        import uvloop
        loop = uvloop.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(anony_boot())
    else:
        asyncio.run(anony_boot())
