import json
from pathlib import Path

products = [
    {
        "sku": "VEL-AURORA-X",
        "name": "Aurora X Noise-Cancelling Headphones",
        "category": "Signature Audio",
        "price_inr": 28999,
        "inventory": 18,
    },
    {
        "sku": "VEL-NOVA-PRO",
        "name": "Nova Pro Smartwatch",
        "category": "Precision Wearables",
        "price_inr": 21999,
        "inventory": 25,
    },
    {
        "sku": "VEL-ATLAS-AIR-14",
        "name": "Atlas Air 14 Creator Laptop",
        "category": "Mobile Computing",
        "price_inr": 104999,
        "inventory": 12,
    },
]

output = Path(__file__).resolve().parents[1] / "backend-node" / "catalog.seed.json"
output.write_text(json.dumps(products, indent=2), encoding="utf-8")
print(f"Wrote {output}")
