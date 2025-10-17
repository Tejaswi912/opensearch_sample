from flask import Flask, render_template, request, jsonify
from demo import search_products, suggest_product_names  # your demo.py search function

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search')
def search():
    keyword = request.args.get('q', '')
    results = search_products(keyword)  # return list of dicts
    return jsonify(results)

@app.route('/suggest')
def suggest():
    q = request.args.get('q', '')
    size = request.args.get('size', type=int) or 8
    suggestions = suggest_product_names(q, size=size)
    return jsonify(suggestions)

if __name__ == "__main__":
    app.run(debug=True)
