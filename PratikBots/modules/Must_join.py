from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from pyrogram.errors import ChatAdminRequired, UserNotParticipant, ChatWriteForbidden
from PratikBots import PratikBots as app
from config import UPDATE_CHNL_1, UPDATE_CHNL_2  # Import दोनों चैनल

@app.on_message(filters.incoming & filters.private, group=-1)
async def must_join_channel(app: Client, msg: Message):
    if not UPDATE_CHNL_1 or not UPDATE_CHNL_2:
        return

    try:
        missing_channels = []

        for channel in [UPDATE_CHNL_1, UPDATE_CHNL_2]:
            try:
                await app.get_chat_member(channel, msg.from_user.id)
            except UserNotParticipant:
                if channel.isalpha():
                    link = f"https://t.me/{channel}"
                else:
                    chat_info = await app.get_chat(channel)
                    link = chat_info.invite_link
                missing_channels.append((channel, link))

        if missing_channels:
            buttons = [
                [InlineKeyboardButton(f"⌯ ᴊᴏɪɴ {i+1} ⌯", url=link)]
                for i, (ch, link) in enumerate(missing_channels)
            ]

            await msg.reply_photo(
                photo="https://files.catbox.moe/6f9rgp.jpg",
                caption=(f"**𝐇ᴇʟʟᴏ ʙᴀʙʏ {msg.from_user.mention},**\n\n"
                         f"**ᴛᴏ ᴜsᴇ ᴍʏ ғᴇᴀᴛᴜʀᴇs ʏᴏᴜ ᴍᴜsᴛ ᴊᴏɪɴ ᴀʟʟ ᴛʜᴇ ʀᴇǫᴜɪʀᴇᴅ ᴄʜᴀɴɴᴇʟs.**\n\n"
                         f"**ᴀғᴛᴇʀ ᴊᴏɪɴɪɴɢ, ʀᴇᴛᴜʀɴ ᴛᴏ ᴛʜᴇ ʙᴏᴛ ᴀɴᴅ ᴛʏᴘᴇ /start ᴀɢᴀɪɴ.**"),
                reply_markup=InlineKeyboardMarkup(buttons)
            )

            await msg.stop_propagation()

    except ChatAdminRequired as e:
        print(f"⌯ ᴘʀᴏᴍᴏᴛᴇ ᴍᴇ ᴀs ᴀɴ ᴀᴅᴍɪɴ ɪɴ ᴛʜᴇ ᴄʜᴀɴɴᴇʟ: {e.chat_id} ⌯")
