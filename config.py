from os import getenv
from dotenv import load_dotenv

load_dotenv()

API_ID = "27139681"
API_HASH = "476018a0d8c7bce26eff25dd6f93b951"

BOT_TOKEN = getenv("BOT_TOKEN", None)
MONGO_URL = getenv("MONGO_URL", None)
OWNER_ID = int(getenv("OWNER_ID", "8195333063"))

SUPPORT_GRP = "https://t.me/addlist/XHStnNoVPw9lZDll"
UPDATE_CHNL = "https://t.me/addlist/XHStnNoVPw9lZDll"            
OWNER_USERNAME = "l_HEART_BEAT_l"
