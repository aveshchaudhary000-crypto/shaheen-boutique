from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "shaheen-boutique-secret"


PRODUCTS = [
    {
        "id": 1,
        "name": "Royal Anarkali Set",
        "category": "Women",
        "price": 3499,
        "old_price": 4299,
        "image": "anarkali.jpg",
        "badge": "Best Seller",
        "rating": 4.8,
        "description": "Elegant embroidered anarkali set perfect for festive events and weddings."
    },
    {
        "id": 2,
        "name": "Classic Printed Kurti",
        "category": "Women",
        "price": 1499,
        "old_price": 1899,
        "image": "banner3.jpg",
        "badge": "New",
        "rating": 4.5,
        "description": "Comfortable daily wear kurti with modern print and graceful fit."
    },
    {
        "id": 3,
        "name": "Luxury Sharara",
        "category": "Sharara",
        "price": 2899,
        "old_price": 3599,
        "image": "sharara.jpg",
        "badge": "Trending",
        "rating": 4.7,
        "description": "Premium sharara with timeless styling and rich festive appeal."
    },
    {
        "id": 4,
        "name": "Designer Lehenga",
        "category": "Bridal",
        "price": 7999,
        "old_price": 9999,
        "image": "lehenga.jpg",
        "badge": "Premium",
        "rating": 4.9,
        "description": "Beautiful bridal lehenga with rich work and statement presence."
    },
    {
        "id": 5,
        "name": "Festive Anarkali Gown",
        "category": "Women",
        "price": 4599,
        "old_price": 5399,
        "image": "anarkali.jpg",
        "badge": "Hot",
        "rating": 4.6,
        "description": "A stylish festive gown for parties, celebrations, and special occasions."
    },
    {
        "id": 6,
        "name": "Wedding Silk Saree",
        "category": "Sarees",
        "price": 5299,
        "old_price": 6199,
        "image": "saree.jpg",
        "badge": "Popular",
        "rating": 4.8,
        "description": "Rich silk saree with elegant finish for wedding and festive styling."
    }
]

CATEGORIES = ["Women", "Sarees", "Bridal"]


def get_product(product_id):
    for product in PRODUCTS:
        if product["id"] == product_id:
            return product
    return None


def get_cart_items():
    cart = session.get("cart", {})
    items = []
    total = 0

    for product_id, qty in cart.items():
        product = get_product(int(product_id))
        if product:
            item_total = product["price"] * qty
            total += item_total
            items.append({
                "product": product,
                "qty": qty,
                "item_total": item_total
            })

    return items, total


@app.context_processor
def inject_cart_count():
    cart = session.get("cart", {})
    return {"cart_count": sum(cart.values())}


@app.route("/")
def index():
    featured = PRODUCTS[:4]
    best_sellers = PRODUCTS[2:6]
    return render_template(
        "index.html",
        featured=featured,
        best_sellers=best_sellers,
        categories=CATEGORIES
    )


@app.route("/category/<name>")
def category(name):
    filtered_products = [p for p in PRODUCTS if p["category"].lower() == name.lower()]
    return render_template("category.html", category_name=name, products=filtered_products)


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = get_product(product_id)
    if not product:
        return redirect(url_for("index"))

    related = [
        p for p in PRODUCTS
        if p["category"] == product["category"] and p["id"] != product_id
    ][:4]

    return render_template("product_detail.html", product=product, related=related)


@app.route("/add-to-cart/<int:product_id>")
def add_to_cart(product_id):
    cart = session.get("cart", {})
    key = str(product_id)
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart
    return redirect(request.referrer or url_for("cart"))


@app.route("/cart")
def cart():
    cart_items, total = get_cart_items()
    return render_template("cart.html", cart_items=cart_items, total=total)


@app.route("/update-cart/<int:product_id>", methods=["POST"])
def update_cart(product_id):
    cart = session.get("cart", {})
    qty = int(request.form.get("qty", 1))

    if qty <= 0:
        cart.pop(str(product_id), None)
    else:
        cart[str(product_id)] = qty

    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/remove-from-cart/<int:product_id>")
def remove_from_cart(product_id):
    cart = session.get("cart", {})
    cart.pop(str(product_id), None)
    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart_items, total = get_cart_items()

    if request.method == "POST":
        session.pop("cart", None)
        return redirect(url_for("order_success"))

    return render_template("checkout.html", cart_items=cart_items, total=total)


@app.route("/order-success")
def order_success():
    return render_template("order_success.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    message_sent = False
    if request.method == "POST":
        message_sent = True
    return render_template("contact.html", message_sent=message_sent)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        return redirect(url_for("index"))
    return render_template("login.html")


@app.route("/orders")
def orders():
    orders_data = [
        {"id": "BTQ1001", "date": "2026-04-10", "status": "Delivered", "amount": 3499},
        {"id": "BTQ1002", "date": "2026-04-11", "status": "Shipped", "amount": 5299}
    ]
    return render_template("orders.html", orders=orders_data)


@app.route("/search")
def search():
    query = request.args.get("q", "").strip()
    results = []

    if query:
        results = [
            p for p in PRODUCTS
            if query.lower() in p["name"].lower() or query.lower() in p["category"].lower()
        ]

    return render_template("search.html", products=results, query=query)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)