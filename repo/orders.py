
import os
from .filesio import write_json, read_json
BASE = "data/orders"
def save(ref, obj): write_json(os.path.join(BASE, f"{ref}.json"), obj)
def load(ref): return read_json(os.path.join(BASE, f"{ref}.json"))
