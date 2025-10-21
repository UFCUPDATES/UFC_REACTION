import logging
import asyncio
import platform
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
sudoersdb = mongodb.sudoers  # Sudoers DB

OWNER = config.OWNER_ID
SUDOERS = set()
CLONE_OWNERS = {}

# -------------------- Sudoers -------------------- #
async def sudo():
    global SUDOERS
    if not config.MONGO_URL:
        SUDOERS.add(OWNER)
    else:
        sudoers_data = await sudoersdb.find_one({"sudo": "sudo"})
        sudoers_list = [] if not sudoers_data else sudoers_data.get("sudoers", [])
        SUDOERS.add(OWNER)
        if OWNER not in sudoers_list:
            sudoers_list.append(OWNER)
        await sudoersdb.update_one(
            {"sudo": "sudo"},
            {"$set": {"sudoers": sudoers_list}},
            upsert=True
        )
        for x in sudoers_list:
            SUDOERS.add(x)
        print("✅ Sudoers Loaded.")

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
class PratikBots(Client):
    def __init__(self):
        super().__init__(
            name="PratikBots",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            bot_token=config.BOT_TOKEN,
            in_memory=True,
            parse_mode=ParseMode.DEFAULT,
        )

    async def start(self):
        await super().start()
        self.id = self.me.id
        self.name = self.me.first_name + " " + (self.me.last_name or "")
        self.username = self.me.username
        self.mention = self.me.mention
        
    async def stop(self):
        await super().stop()

# -------------------- Boot Function -------------------- #
async def _boot_():
    print("PratikBots Booting...")
    await load_clone_owners()
    await sudo()  # ✅ Async Sudoers load
    await app.start()
    me = await app.get_me()
    print(f"✅ Bot Started as @{me.username}")

# -------------------- Exports -------------------- #
__all__ = [
    "PratikBots",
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
