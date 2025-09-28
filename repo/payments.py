
import os
from .filesio import write_json
BASE = "data/payments"
def save(ref, obj): write_json(os.path.join(BASE, f"{ref}.json"), obj)
