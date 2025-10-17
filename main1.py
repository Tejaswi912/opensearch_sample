import psycopg2
from opensearchpy import OpenSearch, RequestsHttpConnection
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# OpenSearch client
client = OpenSearch(
    hosts=[{"host": "localhost", "port": 9200}],
    http_auth=("admin", "admin"),
    use_ssl=True,
    verify_certs=False,
    connection_class=RequestsHttpConnection
)

INDEX_NAME = "abpd_products_db"

# Create index if needed
if not client.indices.exists(INDEX_NAME):
    client.indices.create(INDEX_NAME)
    print(f"✅ Created index: {INDEX_NAME}")
else:
    print(f"ℹ️ Index already exists: {INDEX_NAME}")

# PostgreSQL connection
conn = psycopg2.connect(
    host="localhost",
    database="products",
    user="postgres",
    password="admin",
    port=5432
)
cur = conn.cursor()

# Fetch only required columns
cur.execute("""
    SELECT abpd_id, abpd_name, abpd_descri, abpd_qty, abpd_price 
    FROM abpd_products
""")
rows = cur.fetchall()

# Index into OpenSearch
for row in rows:
    product = {
        "abpd_id": row[0],
        "abpd_name": row[1],
        "abpd_descri": row[2],
        "abpd_qty": row[3],
        "abpd_price": row[4]
    }

    client.index(index=INDEX_NAME, id=product["abpd_id"], body=product)

print(f"✅ Indexed {len(rows)} products successfully.")

# Close connection
cur.close()
conn.close()
