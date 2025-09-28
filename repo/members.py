
import os
from .filesio import write_json, read_json
BASE = "data/members"
def save(user_id, obj): write_json(os.path.join(BASE, f"{user_id}.json"), obj)
def load(user_id): return read_json(os.path.join(BASE, f"{user_id}.json"))
