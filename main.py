import json
import hashlib
from opensearchpy import OpenSearch, RequestsHttpConnection
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

client = OpenSearch(
    hosts=[{"host": "localhost", "port": 9200}],
    http_auth=("admin", "admin"),
    use_ssl=True,
    verify_certs=False,
    connection_class=RequestsHttpConnection
)

INDEX_NAME = "abpd_products"

# Create index if needed
if not client.indices.exists(INDEX_NAME):
    client.indices.create(INDEX_NAME)
    print(f"✅ Created index: {INDEX_NAME}")
else:
    print(f"ℹ️ Index already exists: {INDEX_NAME}")

# Load JSON data
with open("ab_product.json", encoding="utf-8") as f:
    products = json.load(f)

# Index safely
for product in products:
    # Fix invalid dates
    if product.get("abpd_approved_date") == "0000-00-00":
        product["abpd_approved_date"] = None  # or remove the key

    client.index(index=INDEX_NAME, id=product["abpd_id"], body=product)
print(f"✅ Indexed {len(products)} products successfully.")

