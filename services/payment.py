
import time
from services.provider import OrkutProvider
from services.pricing import amount, clamp, order_ref
from repo import orders, payments, audit

def create_order(cfg, user_id: int, months: int):
    months = clamp(months)
    amt = amount(cfg["pricing"]["price_per_month"], months)
    pv = OrkutProvider(cfg)
    resp = pv.create_payment(amt, note=f"VIP {months}m user {user_id}")
    key, qr = pv.extract_key_qr(resp)
    ref = order_ref(user_id, months)
    rec = {"ref": ref, "user_id": user_id, "months": months, "amount": amt, "key": key, "qr": qr, "resp": resp}
    orders.save(ref, rec)
    audit.log("order_created", order_ref=ref, user_id=user_id, amount=amt, key=key)
    return rec

def poll_until_paid(cfg, order_rec):
    pv = OrkutProvider(cfg)
    key = order_rec.get("key")
    deadline = time.time() + int(cfg["order"]["window_sec"])
    interval = int(cfg["order"]["poll_interval_sec"])
    while time.time() < deadline:
        st = pv.cek_status(key)
        if pv.is_paid(st):
            payments.save(order_rec["ref"], {"order": order_rec, "status": st})
            audit.log("payment_matched", order_ref=order_rec["ref"], user_id=order_rec["user_id"])
            return True, st
        time.sleep(interval)
    audit.log("payment_timeout", order_ref=order_rec["ref"])
    return False, None
