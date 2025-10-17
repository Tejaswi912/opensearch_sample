# demo.py
from opensearchpy import OpenSearch, RequestsHttpConnection
import json

client = OpenSearch(
    hosts=[{"host": "localhost", "port": 9200}],
    http_auth=("admin", "admin"),
    use_ssl=True,
    verify_certs=False,
    connection_class=RequestsHttpConnection
)

# INDEX_NAME = "abpd_products"
INDEX_NAME = "abpd_products_db"

def search_products(keyword):
    query = {
        "query": {
            "multi_match": {
                "query": keyword,
                "fields": ["abpd_name^3", "abpd_name_variation", "abpd_descri", "abpd_product_tags"],
                # "fields": ["abpd_name^3"],
                "fuzziness": "AUTO",
                "prefix_length": 1
            }
        }
    }

    response = client.search(index=INDEX_NAME, body=query)
    hits = response["hits"]["hits"]
    print(hits)
    results = [hit["_source"] for hit in hits]
    return results

def suggest_product_names(prefix, size=8):
    if not prefix:
        return []

    # Use top hits to avoid dependency on a keyword subfield
    query = {
        "size": max(size, 8),
        "_source": ["abpd_name"],
        "query": {
            "bool": {
                "should": [
                    {"match_phrase_prefix": {"abpd_name": {"query": prefix}}}
                    # {"match_phrase_prefix": {"abpd_name_variation": {"query": prefix}}},
                    # {"wildcard": {"abpd_name": {"value": f"{prefix.lower()}*"}}}
                ],
                "minimum_should_match": 1
            }
        }
    }

    try:
        response = client.search(index=INDEX_NAME, body=query)
        hits = response.get("hits", {}).get("hits", [])
        seen = set()
        suggestions = []
        for h in hits:
            name = (h.get("_source", {}) or {}).get("abpd_name")
            if not name:
                continue
            key = name.strip().lower()
            if key in seen:
                continue
            seen.add(key)
            suggestions.append(name)
            if len(suggestions) >= size:
                break
        return suggestions
    except Exception:
        return []

if __name__ == "__main__":
    keyword = input("Enter keyword to search : ")
    results = search_products(keyword)
    print(f"\n🔍 Search results for '{keyword}':")
    if results:
        for product in results:
            print(json.dumps(product, indent=2))
    else:
        print("No results found.")
