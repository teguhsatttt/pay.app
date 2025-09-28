
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler, CallbackQueryHandler
import json
from datetime import datetime, timedelta
from services.pricing import clamp, subtotal
from services.payment import create_order, poll_until_paid
from services.membership import async_grant_and_record

CFG = json.load(open("config.json","r",encoding="utf-8"))
UI = json.load(open("ui.json","r",encoding="utf-8"))

def format_rp(x:int) -> str: return "Rp" + f"{x:,}".replace(",", ".")
def estimate_end(m:int) -> str: return (datetime.utcnow()+timedelta(days=30*clamp(m))).strftime("%a, %d %b %Y")

def keyboard(m):
    m = clamp(m)
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(UI["buttons"]["minus"], callback_data=f"m:{m-1}"),
        InlineKeyboardButton(f"{m}", callback_data="noop"),
        InlineKeyboardButton(UI["buttons"]["plus"], callback_data=f"m:{m+1}")
    ], [
        InlineKeyboardButton(UI["buttons"]["cancel"], callback_data="cancel"),
        InlineKeyboardButton(UI["buttons"]["continue"], callback_data=f"pay:{m}")
    ]])

def render_summary(m:int) -> str:
    return (f"{UI['texts']['headline']}\n{UI['texts']['start_price']}\n{UI['texts']['prompt_choose']}\n\n" +
            UI["texts"]["summary_template"].format(months=m, end_date=estimate_end(m), total_formatted=format_rp(subtotal(CFG['pricing']['price_per_month'], m))))

async def order_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    months = 1
    await update.effective_chat.send_message(render_summary(months), reply_markup=keyboard(months))

async def order_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    if data == "cancel":
        await q.edit_message_text("Dibatalkan."); return
    if data.startswith("m:"):
        m = clamp(int(data.split(":")[1]))
        await q.edit_message_text(render_summary(m), reply_markup=keyboard(m)); return
    if data.startswith("pay:"):
        m = clamp(int(data.split(":")[1]))
        cfg = CFG
        order = create_order(cfg, q.from_user.id, m)
        text = f"Nominal unik: {order['amount']}\nKey: {order.get('key') or '-'}"
        if order.get("qr"): text += f"\nQR/URL: {order['qr']}"
        await q.edit_message_text(text)

        async def go(_):
            ok, st = poll_until_paid(cfg, order)
            if ok:
                rec = await async_grant_and_record(context.application, cfg, q.from_user.id, m, q.message.chat_id)
                await context.bot.send_message(q.message.chat_id, f"Pembayaran sukses. Invite: {rec['invite_link']}")
            else:
                await context.bot.send_message(q.message.chat_id, "Pembayaran belum match sampai timeout.")
        context.job_queue.run_once(lambda c: context.application.create_task(go(c)), when=0)

def register(app):
    app.add_handler(CommandHandler("order", order_cmd))
    app.add_handler(CallbackQueryHandler(order_cb))
