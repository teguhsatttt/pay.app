Edit config.json:

telegram.bot_token, telegram.vip_chat_id

provider.auth.username, provider.auth.token (isi token valid)

provider.merchant = "1130455" dan provider.codeqr pakai QR statis kamu

Install:

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python bot.py


Di Telegram:

/order → pilih durasi, tekan Lanjutkan → bot kirim nominal unik + QR/URL.

Bot polling cekstatus. Jika paid → kirim invite, simpan membership, auto-reminder H-3, auto-kick saat expired.

/status → cek sisa masa aktif.

Kalau setelah ini kamu butuh helper untuk login OTP dan get-token otomatis, bilang. Saya tempelin vendor_api.py tambahan, tapi inti yang kamu mau sudah siap jalan: full struktur + provider yang benar.
