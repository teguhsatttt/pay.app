
import json, logging
from telegram.ext import Application, CommandHandler
from handlers.start import start
from handlers.order import register as order_register
from handlers.join_request import register as joinreq_register
from handlers.chat_member import register as chatmember_register
from handlers.status import register as status_register

def main():
    logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)
    cfg = json.load(open("config.json","r",encoding="utf-8"))
    app = Application.builder().token(cfg["telegram"]["bot_token"]).build()
    app.add_handler(CommandHandler("start", start))
    order_register(app)
    joinreq_register(app)
    chatmember_register(app)
    status_register(app)
    logging.info("Bot started.")
    app.run_polling(allowed_updates=["message","callback_query","chat_join_request","chat_member","my_chat_member"])

if __name__ == "__main__":
    main()
