import logging
from pyrogram import Client, filters
from pyrogram.types import BotCommand
from pyrogram.errors import PeerIdInvalid
from pyrogram.errors.exceptions.bad_request_400 import AccessTokenExpired, AccessTokenInvalid
import config
from PratikBots.mplugin.helpers import is_owner
from config import API_HASH, API_ID, OWNER_ID
from PratikBots import CLONE_OWNERS, save_clonebot_owner, app, db as mongodb

CLONES = set()
cloneownerdb = mongodb.cloneownerdb
clonebotdb = mongodb.clonebotdb

@Client.on_message(filters.command(["clone", "host", "deploy"]))
async def clone_txt(client, message):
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

# LIST ALL CLONED BOTS
@Client.on_message(filters.command("cloned"))
async def list_cloned_bots(client, message):
    try:
        cloned_bots_list = await clonebotdb.find().to_list(length=None)
        if not cloned_bots_list:
            await message.reply_text("No bots have been cloned yet.")
            return
        text = f"**Total Cloned Bots:** {len(cloned_bots_list)}\n\n"
        for bot in cloned_bots_list:
            text += f"**Bot ID:** `{bot['bot_id']}`\n"
            text += f"**Bot Name:** {bot['name']}\n"
            text += f"**Bot Username:** @{bot['username']}\n\n"
        await message.reply_text(text)
    except Exception as e:
        logging.exception(e)
        await message.reply_text("**An error occurred while listing cloned bots.**")

# DELETE SPECIFIC CLONED BOT
@Client.on_message(filters.command(["deletecloned", "delcloned", "delclone", "deleteclone", "removeclone", "cancelclone"]))
async def delete_cloned_bot(client, message):
    if len(message.command) < 2:
        await message.reply_text(
            "**Provide Bot Token after /delclone command from @BotFather.**\n\nExample: `/delclone <bot_token>`"
        )
        return

    bot_token = " ".join(message.command[1:])
    ok = await message.reply_text("**Checking the bot token...**")
    cloned_bot = await clonebotdb.find_one({"token": bot_token})
    if cloned_bot:
        await clonebotdb.delete_one({"token": bot_token})
        CLONES.discard(cloned_bot["bot_id"])
        await ok.edit_text(
            f"**🤖 Your cloned bot has been removed from my database ✅**\n"
            f"**🔄 Kindly revoke your bot token from @BotFather to stop it when @{app.username} restarts.**"
        )
    else:
        await ok.edit_text("**⚠️ The provided bot token is not in the cloned list.**")

# DELETE ALL CLONED BOTS (OWNER ONLY)
@Client.on_message(filters.command("delallclone") & filters.user(int(OWNER_ID)))
async def delete_all_cloned_bots(client, message):
    try:
        msg = await message.reply_text("**Deleting all cloned bots...**")
        await clonebotdb.delete_many({})
        CLONES.clear()
        await msg.edit_text("**All cloned bots have been deleted successfully ✅**")
    except Exception as e:
        await msg.edit_text(f"**An error occurred while deleting all cloned bots:** {e}")
        logging.exception(e)
