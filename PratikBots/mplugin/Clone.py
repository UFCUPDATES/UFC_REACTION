import logging
from pyrogram import Client, filters
from pyrogram.types import BotCommand
from pyrogram.errors import PeerIdInvalid
from pyrogram.errors.exceptions.bad_request_400 import AccessTokenExpired, AccessTokenInvalid
import config
from PratikBots.mplugin.helpers import is_owner
from config import API_HASH, API_ID, OWNER_ID
from PratikBots import CLONE_OWNERS, save_clonebot_owner, db as mongodb

CLONES = set()
cloneownerdb = mongodb.clone_owners
clonebotdb = mongodb.clonebotdb

@Client.on_message(filters.command(["clone", "host", "deploy"]))
async def clone_txt(client, message):
    from PratikBots import app  # import inside function to avoid circular import
    if len(message.command) > 1:
        bot_token = message.text.split("/clone", 1)[1].strip()
        mi = await message.reply_text("Please wait while I check the bot token...")
        try:
            ai = Client(
                f"clone_{bot_token[-5:]}",  # session name for Pyrogram
                api_id=API_ID,
                api_hash=API_HASH,
                bot_token=bot_token,
                plugins=dict(root="PratikBots/mplugin")
            )
            await ai.start()
            bot = await ai.get_me()
            user_id = message.from_user.id
            await save_clonebot_owner(bot.id, user_id)

            await ai.set_bot_commands([
                BotCommand("start", "Start the bot"),
                BotCommand("clone", "Make your own reaction bot"),
                BotCommand("ping", "Check if the bot is alive or dead"),
                BotCommand("id", "Get user's user_id"),
                BotCommand("stats", "Check bot stats"),
                BotCommand("gcast", "Broadcast message to groups/users"),
            ])
        except (AccessTokenExpired, AccessTokenInvalid):
            await mi.edit_text("**Invalid bot token. Please provide a valid one.**")
            return
        except Exception:
            cloned_bot = await clonebotdb.find_one({"token": bot_token})
            if cloned_bot:
                await mi.edit_text("**🤖 Your bot is already cloned ✅**")
                return

        await mi.edit_text("**Cloning process started. Please wait for the bot to start...**")
        try:
            details = {
                "bot_id": bot.id,
                "is_bot": True,
                "user_id": user_id,
                "name": bot.first_name,
                "token": bot_token,
                "username": bot.username,
            }

            cloned_bots_list = await clonebotdb.find().to_list(length=None)
            total_clones = len(cloned_bots_list)

            await clonebotdb.insert_one(details)
            CLONES.add(bot.id)

            await app.send_message(
                int(OWNER_ID),
                f"**#New_Clone**\n\n**Bot:- @{bot.username}**\n\n**Details:-**\n{details}\n\n**Total Cloned:-** {total_clones}"
            )

            await mi.edit_text(
                f"**Bot @{bot.username} has been successfully cloned and started ✅**\n"
                f"**Remove clone by:** /delidclone\n"
                f"**Check cloned bots list:** /cloned"
            )
        except PeerIdInvalid:
            await mi.edit_text(
                f"**Your bot successfully cloned 👍**\n**You can check by /cloned**\n"
                f"**But please start me (@{app.username}) from owner ID**"
            )
        except Exception as e:
            logging.exception("Error while cloning bot.")
            await mi.edit_text(f"⚠️ <b>Error:</b>\n\n<code>{e}</code>\n\n**Contact @FOREVER_CRUSH for help**")
    else:
        await message.reply_text(
            "**Provide Bot Token after /clone command from @BotFather.**\n\nExample: `/clone <bot_token>`"
        )
