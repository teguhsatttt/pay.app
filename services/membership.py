
from datetime import datetime, timedelta
from repo import members, audit
import json

def _load_ui():
    try:
        return json.load(open("ui.json","r",encoding="utf-8"))
    except Exception:
        return {"texts":{"expired_notice":"Masa aktif berakhir.","renewal_reminder":"Perpanjang sekarang."}}

def calc_expiry(months:int): return datetime.utcnow()+timedelta(days=30*months)

async def async_grant_and_record(app, cfg, user_id: int, months: int, user_chat_id: int):
    vip_chat_id = cfg["telegram"]["vip_chat_id"]
    expire_ts = calc_expiry(months)
    invite_exp = datetime.utcnow() + timedelta(minutes=5)
    link = await app.bot.create_chat_invite_link(chat_id=vip_chat_id, expire_date=invite_exp, member_limit=1)
    rec = {
        "user_id": user_id,
        "vip_chat_id": vip_chat_id,
        "invite_link": link.invite_link,
        "invite_expire": invite_exp.isoformat()+"Z",
        "membership_expire": expire_ts.isoformat()+"Z",
        "months": months,
        "chat_id": user_chat_id
    }
    members.save(user_id, rec)
    audit.log("membership_granted", user_id=user_id, invite=link.invite_link, months=months)

    await schedule_membership_jobs(app, cfg, user_id, months, user_chat_id, expire_ts)
    return rec

async def schedule_membership_jobs(app, cfg, user_id: int, months: int, chat_id: int, expire_dt):
    jq = app.job_queue
    remind_before = int(cfg.get("membership",{}).get("reminder_before_sec", 24*3600))
    ui = _load_ui()

    async def remind(_):
        text = ui["texts"]["renewal_reminder"].format(end_date=expire_dt.strftime("%a, %d %b %Y"))
        await app.bot.send_message(chat_id, text + "\nKetik /order untuk perpanjang.")

    async def expire(_):
        vip_chat_id = cfg["telegram"]["vip_chat_id"]
        try:
            await app.bot.ban_chat_member(vip_chat_id, user_id)
            await app.bot.unban_chat_member(vip_chat_id, user_id)
        except Exception as e:
            audit.log("kick_error", user_id=user_id, err=str(e))
        text = ui["texts"]["expired_notice"]
        await app.bot.send_message(chat_id, text + "\nKetik /order untuk perpanjang.")
        audit.log("membership_expired", user_id=user_id, months=months)

    now = datetime.utcnow()
    remind_at = expire_dt - timedelta(seconds=remind_before)
    if remind_at > now:
        jq.run_once(lambda c: app.create_task(remind(c)), when=(remind_at - now).total_seconds(),
                    name=f"remind:{user_id}")
    jq.run_once(lambda c: app.create_task(expire(c)), when=max(0,(expire_dt - now).total_seconds()),
                name=f"expire:{user_id}")
