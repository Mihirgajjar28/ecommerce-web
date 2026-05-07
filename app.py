from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "ecommerce_secret"

# DATABASE CONNECTION

def get_db():
    conn = sqlite3.connect("products.db")
    conn.row_factory = sqlite3.Row
    return conn

# CREATE DATABASE

def init_db():
    conn = get_db()

    conn.execute('''
        CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price INTEGER,
            image TEXT,
            description TEXT
        )
    ''')

    count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]

    if count == 0:
        sample_products = [
            (
                "Laptop",
                55000,
                "https://images.unsplash.com/photo-1496181133206-80ce9b88a853",
                "High performance laptop"
            ),
            (
                "Smartphone",
                25000,
                "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9",
                "Latest smartphone"
            ),
            (
                "Headphones",
                3000,
                "https://images.unsplash.com/photo-1505740420928-5e560c06d30e",
                "Wireless headphones"
            )
        ]

        conn.executemany(
            "INSERT INTO products(name,price,image,description) VALUES(?,?,?,?)",
            sample_products
        )

    conn.commit()
    conn.close()

@app.route("/addproduct", methods=["GET","POST"])
def admin():

    if request.method == "POST":

        name = request.form["name"]
        price = request.form["price"]
        image = request.form["image"]
        description = request.form["description"]

        conn = get_db()

        conn.execute(
            """
            INSERT INTO products(name,price,image,description)
            VALUES(?,?,?,?)
            """,
            (name, price, image, description)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("add.html")

# HOME PAGE
@app.route("/")
def home():
    conn = get_db()
    products = conn.execute("SELECT * FROM products").fetchall()
    conn.close()

    return render_template("index.html", products=products)
# PRODUCT PAGE
@app.route("/product/<int:id>")
def product(id):
    conn = get_db()
    product = conn.execute(
        "SELECT * FROM products WHERE id=?",
        (id,)
    ).fetchone()

    conn.close()

    return render_template("product.html", product=product)
# ADD TO CART
@app.route("/add_to_cart/<int:id>")
def add_to_cart(id):

    if "cart" not in session:
        session["cart"] = {}

    cart = session["cart"]

    product_id = str(id)

    if product_id in cart:
        cart[product_id] += 1
    else:
        cart[product_id] = 1

    session["cart"] = cart

    return redirect("/cart")
# CART PAGE
@app.route("/cart")
def cart():

    cart_items = []
    total = 0

    if "cart" in session:

        conn = get_db()

        for product_id, quantity in session["cart"].items():
            product = conn.execute(
                "SELECT * FROM products WHERE id=?",
                (product_id,)
            ).fetchone()

            subtotal = product["price"] * quantity
            total += subtotal
            cart_items.append({
                "product": product,
                "quantity": quantity,
                "subtotal": subtotal
            })

        conn.close()

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )
# REMOVE ITEM

@app.route("/remove/<int:id>")
def remove(id):

    if "cart" in session:
        cart = session["cart"]

        product_id = str(id)

        if product_id in cart:
            del cart[product_id]

        session["cart"] = cart

    return redirect("/cart")
# CHECKOUT

@app.route("/checkout")
def checkout():
    session.pop("cart", None)
    return render_template("checkout.html")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)