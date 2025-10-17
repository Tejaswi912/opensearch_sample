from opensearchpy import OpenSearch, RequestsHttpConnection
import json

client = OpenSearch(
    hosts=[{"host": "localhost", "port": 9200}],
    http_auth=("admin", "admin"),  # your credentials
    use_ssl=True,                  # HTTPS enabled
    verify_certs=False,            # ignore self-signed certs
    connection_class=RequestsHttpConnection
)

INDEX_NAME = "agribegri-products"

def search_products(keyword):
    query = {
        "query": {
            "multi_match": {
                "query": keyword,
                "fields": ["name", "category", "brand"]
            }
        }
    }

    response = client.search(index=INDEX_NAME, body=query)
    print(response)
    hits = response["hits"]["hits"]

    print(f"\n🔍 Search results for '{keyword}':")
    for hit in hits:
        print(json.dumps(hit["_source"], indent=2))

if __name__ == "__main__":
    keyword = input("Enter keyword to search (e.g., fertilizer, seeds, MRF): ")
    search_products(keyword)


