import logging
import time
import asyncio
import platform
import os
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
boot = time.time()
mongodb = MongoCli(config.MONGO_URL)
db = mongodb.Anonymous
mongo = MongoClient(config.MONGO_URL)
mongodb = mongo.VIP
OWNER = config.OWNER_ID
clonedb = None

SUDOERS = set()
CLONE_OWNERS = {}

# -------------------- Helper Functions -------------------- #
def dbb():
    global db, clonedb
    clonedb = {}
    db = {}

def sudo():
    global SUDOERS
    OWNER = config.OWNER_ID
    if config.MONGO_URL is None:
        SUDOERS.add(OWNER)
    else:
        sudoersdb = mongodb.sudoers
        sudoers = sudoersdb.find_one({"sudo": "sudo"})
        sudoers = [] if not sudoers else sudoers.get("sudoers", [])
        SUDOERS.add(OWNER)
        if OWNER not in sudoers:
            sudoers.append(OWNER)
        sudoersdb.update_one(
            {"sudo": "sudo"},
            {"$set": {"sudoers": sudoers}},
            upsert=True,
        )
        for x in sudoers:
            SUDOERS.add(x)
        print("✅ Sudoers Loaded.")

cloneownerdb = db.clone_owners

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

async def save_idclonebot_owner(clone_id, user_id):
    await cloneownerdb.update_one(
        {"clone_id": clone_id},
        {"$set": {"user_id": user_id}},
        upsert=True
    )

async def get_idclone_owner(clone_id):
    data = await cloneownerdb.find_one({"clone_id": clone_id})
    if data:
        return data.get("user_id")
    return None

async def load_clone_owners():
    try:
        async for entry in cloneownerdb.find():
            bot_id = entry.get("bot_id")
            user_id = entry.get("user_id")
            if not bot_id or not user_id:
                continue
            CLONE_OWNERS[bot_id] = user_id
        print(f"✅ Loaded {len(CLONE_OWNERS)} clone owners.")
    except Exception as e:
        LOGGER.error(f"Startup failed while loading clone owners: {e}")

# -------------------- Bot Class -------------------- #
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
        if not self.is_connected:
            await super().start()
            self.id = self.me.id
            self.name = self.me.first_name + " " + (self.me.last_name or "")
            self.username = self.me.username
            self.mention = self.me.mention
            LOGGER.info(f"✅ {self.name} Started as @{self.username}")

    async def stop(self):
        if self.is_connected:
            await super().stop()
            LOGGER.info("🛑 Bot Stopped.")

# -------------------- Boot -------------------- #
sudo()
PratikBots = PratikBots()

# -------------------- Exports -------------------- #
__all__ = [
    "PratikBots",
    "load_clone_owners",
    "save_clonebot_owner",
    "get_clone_owner",
    "delete_clone_owner",
    "save_idclonebot_owner",
    "get_idclone_owner",
]
