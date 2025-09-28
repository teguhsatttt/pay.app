
import json, httpx
from urllib.parse import urljoin

def dig(obj, path: str):
    cur = obj
    for p in path.split("."):
        if not isinstance(cur, dict) or p not in cur:
            return None
        cur = cur[p]
    return cur

class OrkutProvider:
    """
    Klien untuk flow bot:
      - POST /api/orkut/createpayment
      - POST /api/orkut/cekstatus
    Auth: username + token (body JSON), sesuai dok vendor.
    """
    def __init__(self, cfg: dict):
        pv = cfg["provider"]
        self.base = pv.get("base_url", "https://orkut.bhm-store.site").rstrip("/") + "/"
        self.paths = pv.get("paths", {"create": "/api/orkut/createpayment", "status": "/api/orkut/cekstatus"})
        self.http_method = {
            "create": pv.get("http_method", {}).get("create", "POST").upper(),
            "status": pv.get("http_method", {}).get("status", "POST").upper(),
        }
        self.merchant = pv.get("merchant")
        self.codeqr = pv.get("codeqr")
        self.auth = pv.get("auth", {})
        self.key_param = pv.get("key_param", "keyorkut")
        self.key_candidates = pv.get("key_candidates", ["keyorkut"])
        self.qr_candidates = pv.get("qr_candidates", ["qrcode"])
        self.success_markers = [s.lower() for s in pv.get("success_markers", ["paid","success"])]
        self.http = httpx.Client(timeout=20)

        self.username = (self.auth or {}).get("username")
        self.token = (self.auth or {}).get("token")
        self.uname_field = (self.auth or {}).get("username_field", "username")
        self.token_field = (self.auth or {}).get("token_field", "token")

    def _url(self, path): return urljoin(self.base, path.lstrip("/"))
    def _is_paid(self, resp: dict) -> bool:
        s = json.dumps(resp, ensure_ascii=False).lower()
        return any(x in s for s in self.success_markers)

    def _auth_inject(self, payload: dict):
        if self.username: payload[self.uname_field] = self.username
        if self.token: payload[self.token_field] = self.token

    def create_payment(self, amount: int, note: str = "") -> dict:
        url = self._url(self.paths["create"])
        body = {"amount": amount, "note": note}
        if self.codeqr: body["codeqr"] = self.codeqr
        if self.merchant: body["merchant"] = self.merchant
        self._auth_inject(body)
        r = self.http.post(url, json=body); r.raise_for_status(); return r.json()

    def cek_status(self, key_value: str) -> dict:
        url = self._url(self.paths["status"])
        body = { self.key_param: key_value }
        if self.merchant: body["merchant"] = self.merchant
        self._auth_inject(body)
        r = self.http.post(url, json=body); r.raise_for_status(); return r.json()

    def extract_key_qr(self, resp: dict):
        key, qr = None, None
        for k in self.key_candidates:
            v = dig(resp, k) if "." in k else resp.get(k)
            if v: key = v; break
        for k in self.qr_candidates:
            v = dig(resp, k) if "." in k else resp.get(k)
            if v: qr = v; break
        return key, qr

    def is_paid(self, status_resp: dict) -> bool:
        s = json.dumps(status_resp, ensure_ascii=False).lower()
        return any(x in s for x in self.success_markers)
