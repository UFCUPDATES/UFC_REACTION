import logging
import time
import asyncio
import platform
from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient as MongoCli
from pyrogram import Client
from pyrogram.enums import ParseMode
import config

# -------------------- UVLoop Setup -------------------- #
if platform.system() != "Windows":
    import uvloop
    uvloop.install()
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        asyncio.set_event_loop(asyncio.new_event_loop())

# -------------------- Logging -------------------- #
logging.basicConfig(
    format="[%(asctime)s - %(levelname)s] - %(name)s - %(message)s",
    datefmt="%d-%b-%y %H:%M:%S",
    handlers=[logging.FileHandler("log.txt"), logging.StreamHandler()],
    level=logging.INFO,
)
logging.getLogger("pyrogram").setLevel(logging.ERROR)
LOGGER = logging.getLogger("PratikBots")

# -------------------- MongoDB -------------------- #
mongodb = MongoCli(config.MONGO_URL)
db = mongodb.Anonymous  # General DB
cloneownerdb = mongodb.clone_owners  # Clone owners DB

OWNER = config.OWNER_ID
SUDOERS = set()
CLONE_OWNERS = {}

# -------------------- Sudoers -------------------- #
def sudo():
    global SUDOERS
    if not config.MONGO_URL:
        SUDOERS.add(OWNER)
    else:
        sudoersdb = mongodb.sudoers
        sudoers = sudoersdb.find_one({"sudo": "sudo"})
        sudoers = [] if not sudoers else sudoers.get("sudoers", [])
        SUDOERS.add(OWNER)
        if OWNER not in sudoers:
            sudoers.append(OWNER)
        sudoersdb.update_one({"sudo": "sudo"}, {"$set": {"sudoers": sudoers}}, upsert=True)
        for x in sudoers:
            SUDOERS.add(x)
        print("✅ Sudoers Loaded.")

sudo()

# -------------------- Clone Owner DB Helpers -------------------- #
async def save_clonebot_owner(bot_id, user_id):
    await cloneownerdb.update_one(
        {"bot_id": bot_id},
        {"$set": {"user_id": user_id}},
        upsert=True
    )

async def get_clone_owner(bot_id):
    data = await cloneownerdb.find_one({"bot_id": bot_id})
    if data:
        return data.get("user_id")
    return None

async def delete_clone_owner(bot_id):
    await cloneownerdb.delete_one({"bot_id": bot_id})
    CLONE_OWNERS.pop(bot_id, None)

async def load_clone_owners():
    try:
        async for entry in cloneownerdb.find():
            bot_id = entry.get("bot_id")
            user_id = entry.get("user_id")
            if bot_id and user_id:
                CLONE_OWNERS[bot_id] = user_id
        print(f"✅ Loaded {len(CLONE_OWNERS)} clone owners.")
    except Exception as e:
        LOGGER.error(f"Startup failed while loading clone owners: {e}")

# -------------------- Bot Instance -------------------- #
# Important: no module should import 'app' at top level to avoid circular imports
def create_bot():
    return Client(
        name="PratikBots",
        api_id=config.API_ID,
        api_hash=config.API_HASH,
        bot_token=config.BOT_TOKEN,
        parse_mode=ParseMode.DEFAULT,
        in_memory=True
    )

# Initialize bot
app = create_bot()

# Optional boot function
async def _boot_():
    print("PratikBots Booting...")
    await load_clone_owners()
    await app.start()
    me = await app.get_me()
    print(f"✅ Bot Started as @{me.username}")

# -------------------- Exports -------------------- #
__all__ = [
    "app",
    "_boot_",
    "CLONE_OWNERS",
    "SUDOERS",
    "save_clonebot_owner",
    "get_clone_owner",
    "delete_clone_owner",
    "load_clone_owners",
    "cloneownerdb",
    "db"
]
