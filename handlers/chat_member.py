
from telegram.ext import ChatMemberHandler, ContextTypes
from telegram import Update
from repo import members, audit
import json

def _extract_status(change):
    old, new = change.old_chat_member, change.new_chat_member
    return old.status, new.status

async def on_member_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.chat_member: return
    change = update.chat_member
    chat = change.chat
    old_s, new_s = _extract_status(change)

    cfg = json.load(open("config.json","r",encoding="utf-8"))
    vip_id = cfg["telegram"]["vip_chat_id"]
    if chat.id != vip_id: return

    user = change.new_chat_member.user
    if new_s in ("member","administrator") and old_s in ("left","kicked","restricted"):
        rec = members.load(user.id)
        if rec:
            audit.log("joined_via_invite", user_id=user.id)
        else:
            audit.log("joined_unknown", user_id=user.id)

def register(app):
    app.add_handler(ChatMemberHandler(on_member_update, chat_member_types=["member"]))
