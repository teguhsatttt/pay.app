
from telegram import Update
from telegram.ext import ContextTypes
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_chat.send_message("OrderKuota — /order untuk mulai. Gunakan /status untuk cek sisa masa aktif.")
