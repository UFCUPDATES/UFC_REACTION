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
import config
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
    while True:  # Auto-restart loop
        try:
            # Start bot
            await PratikBots.start()

            # Notify owner
            try:
                await PratikBots.send_message(
                    int(OWNER_ID),
                    f"**{getattr(PratikBots, 'mention', 'Bot')} is started ✅**"
                )
            except Exception:
                LOGGER.info("Bot started, but failed to notify owner.")

            # Load clone owners
            await load_clone_owners()
            asyncio.create_task(restart_bots())

            # Import all modules dynamically
            for all_module in ALL_MODULES:
                importlib.import_module(f"PratikBots.modules.{all_module}")
                LOGGER.info(f"Imported module: {all_module}")

            # Set bot commands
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
            
            # Keep bot running
            await idle()

        except Exception as ex:
            LOGGER.error(f"Startup failed: {ex}")
            await asyncio.sleep(5)  # Wait before restarting
        finally:
            try:
                await PratikBots.stop()
            except:
                pass
            await asyncio.sleep(2)  # Small delay before restart

# -------------------- Main -------------------- #
if __name__ == "__main__":
    # Flask in background
    threading.Thread(target=run_flask, daemon=True).start()

    # Setup uvloop / asyncio event loop properly
    if platform.system() != "Windows":
        import uvloop
        loop = uvloop.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(anony_boot())
    else:
        asyncio.run(anony_boot())
