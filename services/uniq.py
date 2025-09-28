
import os, json
SEQ_PATH = "data/seq.json"
def _ensure_dir(p): os.makedirs(p, exist_ok=True)
def next_code() -> int:
    _ensure_dir(os.path.dirname(SEQ_PATH))
    try:
        data = json.load(open(SEQ_PATH, "r", encoding="utf-8"))
        last = int(data.get("last", 0))
    except FileNotFoundError:
        last = 0
    code = (last % 99) + 1
    json.dump({"last": code}, open(SEQ_PATH, "w", encoding="utf-8"))
    return code
