"""Keep the supplied share card bound to its saved projection without platform fonts."""
from pathlib import Path
import hashlib
import json

site = Path(__file__).resolve().parent.parent
expected_card = '943b827fad9ff132d7320c6edb8c8cfeb9f65ab00e0f11f5e537c68200d5a1bc'
expected_data = 'e5b06eb7c0b31f6a1557be1812b1ea8d001070f145e4a354d626012bba638576'
assert hashlib.sha256((site / "public/share.png").read_bytes()).hexdigest() == expected_card, "share card bytes changed"
assert json.loads((site / "public/data.json").read_text())["data_sha256"] == expected_data, "share card belongs to different study data"
print("saved share card and projection match")
