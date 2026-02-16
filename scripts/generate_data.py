import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

OUTPUT_DIR = Path(__file__).parent.parent / "data" / "source"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

COUNTRIES = ["TH", "MY", "SG", "ID", "PH", "VN", "MM", "KH", "LA", "BN"]
FIRST_NAMES = [
    "Somchai", "Nattaporn", "Anong", "Prawit", "Siriwan", "Tanakorn",
    "Nurul", "Aisyah", "Hafiz", "Farah",
    "Wei Lun", "Mei Ling", "Jun Hao", "Xiu Ying", "Li Wei",
    "Rizal", "Dewi", "Agus", "Siti", "Budi",
    "Maria", "Jose", "Carlo", "Ana", "Miguel",
    "Linh", "Minh", "Hoa", "Tuan", "Lan",
]
LAST_NAMES = [
    "Madeejareonporn", "Srisai", "Chaiyaphum", "Thongkham", "Jeerapirotkul",
    "Abdullah", "Ibrahim", "Hassan", "Rahman", "Ismail",
    "Tan", "Lim", "Wong", "Ng", "Ong",
    "Suryadi", "Wibowo", "Setiawan", "Kusuma", "Pratama",
    "Santos", "Cruz", "Reyes", "Garcia", "Ramos",
    "Nguyen", "Tran", "Pham", "Le", "Hoang",
]

customers: list[dict] = []
base_date = datetime(2025, 1, 1)

for i in range(1, 101):
    name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
    email = f"user{i}@example.com" if i % 20 != 0 else ""  # 5% null emails
    country = random.choice(COUNTRIES)
    created_at = (base_date + timedelta(days=random.randint(0, 300))).strftime("%Y-%m-%d")
    customers.append({
        "customer_id": i,
        "name": name,
        "email": email,
        "country": country,
        "created_at": created_at,
    })

with open(OUTPUT_DIR / "customers.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["customer_id", "name", "email", "country", "created_at"])
    writer.writeheader()
    writer.writerows(customers)

print(f"Generated {len(customers)} customers")

CATEGORIES = ["Electronics", "Apparel", "Grocery", "Sports", "Home"]
PRODUCT_NAMES = {
    "Electronics": ["Wireless Mouse", "Mechanical Keyboard", "USB-C Hub", "Monitor Stand", "Webcam", "Bluetooth Speaker"],
    "Apparel": ["Running Shoes", "Cotton T-Shirt", "Denim Jeans", "Winter Jacket", "Baseball Cap", "Wool Socks"],
    "Grocery": ["Coffee Beans 1kg", "Olive Oil 500ml", "Protein Bars 12pk", "Green Tea Box", "Dark Chocolate", "Almonds 500g"],
    "Sports": ["Yoga Mat", "Resistance Bands", "Water Bottle", "Jump Rope", "Foam Roller", "Gym Gloves"],
    "Home": ["Desk Lamp", "Plant Pot", "Throw Pillow", "Wall Clock", "Candle Set", "Bookend"],
}

products: list[dict] = []
product_id = 101

for category, names in PRODUCT_NAMES.items():
    for name in names:
        price = round(random.uniform(10.0, 150.0), 2)
        products.append({
            "product_id": product_id,
            "product_name": name,
            "category": category,
            "unit_price": price,
        })
        product_id += 1

with open(OUTPUT_DIR / "products.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["product_id", "product_name", "category", "unit_price"])
    writer.writeheader()
    writer.writerows(products)

print(f"Generated {len(products)} products")

product_ids = [p["product_id"] for p in products]
product_prices = {p["product_id"]: p["unit_price"] for p in products}
order_start = datetime(2025, 6, 1)

orders: list[dict] = []

for i in range(1, 1486):  # 1485 unique orders
    cust_id = random.randint(1, 100)
    prod_id = random.choice(product_ids)
    qty = random.randint(1, 5)
    price = round(product_prices[prod_id] * qty, 2)
    order_date = (order_start + timedelta(days=random.randint(0, 180))).strftime("%Y-%m-%d")
    orders.append({
        "order_id": 1000 + i,
        "customer_id": cust_id,
        "product_id": prod_id,
        "quantity": qty,
        "price": price,
        "order_date": order_date,
    })

# Add 15 duplicate rows (same order_id) to test deduplication in Silver
for dup in random.sample(orders, 15):
    orders.append(dup.copy())

random.shuffle(orders)

with open(OUTPUT_DIR / "orders.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["order_id", "customer_id", "product_id", "quantity", "price", "order_date"])
    writer.writeheader()
    writer.writerows(orders)

print(f"Generated {len(orders)} order rows (including 15 duplicates)")
