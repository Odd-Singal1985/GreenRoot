import re
from datetime import datetime, timedelta
from functools import wraps
from pathlib import Path
from flask import (
    Flask,
    abort,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from database import DEFAULT_DB_PATH, get_connection, init_db

SECRET_KEY = "greenroot-pune-nursery-secret-key"


def format_inr(amount):
    """Format integer amount as Indian Rupees, e.g. Rs. 1,299."""
    num = int(amount)
    s = str(abs(num))
    if len(s) <= 3:
        formatted = s
    else:
        last3 = s[-3:]
        rest = s[:-3]
        groups = []
        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.append(rest)
        formatted = ",".join(reversed(groups)) + "," + last3
    prefix = "-Rs. " if num < 0 else "Rs. "
    return prefix + formatted


def create_app(db_path=None):
    app = Flask(__name__)
    app.secret_key = SECRET_KEY
    app.config["DB_PATH"] = Path(db_path) if db_path else DEFAULT_DB_PATH

    init_db(app.config["DB_PATH"])
    app.jinja_env.filters["inr"] = format_inr

    def db():
        return get_connection(app.config["DB_PATH"])

    def login_required(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))
            return view(*args, **kwargs)

        return wrapped

    @app.context_processor
    def inject_cart_count():
        count = 0
        if "user_id" in session:
            conn = db()
            row = conn.execute(
                "SELECT COALESCE(SUM(quantity), 0) AS total FROM cart_items WHERE user_id = ?",
                (session["user_id"],),
            ).fetchone()
            conn.close()
            count = row["total"] if row else 0
        return {"cart_count": count, "current_user_name": session.get("user_name", "")}

    @app.route("/register", methods=["GET", "POST"])
    def register():
        errors = {}
        form_data = {"name": "", "email": "", "mobile": ""}

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            mobile = request.form.get("mobile", "").strip()
            password = request.form.get("password", "")

            form_data = {"name": name, "email": email, "mobile": mobile}

            if not name:
                errors["name"] = "Please enter your full name."
            if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
                errors["email"] = "Please enter a valid email address."
            if not re.match(r"^\d{10}$", mobile):
                errors["mobile"] = "Mobile number must be exactly 10 digits."
            if len(password) < 6:
                errors["password"] = "Password must be at least 6 characters."

            if not errors:
                conn = db()
                existing = conn.execute(
                    "SELECT id FROM users WHERE email = ?", (email,)
                ).fetchone()
                if existing:
                    errors["email"] = "This email is already registered."
                    conn.close()
                else:
                    pw_hash = generate_password_hash(password)
                    cur = conn.execute(
                        "INSERT INTO users (name, email, mobile, password_hash) VALUES (?, ?, ?, ?)",
                        (name, email, mobile, pw_hash),
                    )
                    conn.commit()
                    session["user_id"] = cur.lastrowid
                    session["user_name"] = name
                    conn.close()
                    return redirect(url_for("products"))

        return render_template("register.html", errors=errors, form_data=form_data)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        error = ""
        email = ""
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if not email or not password:
                error = "Please enter both email and password."
            else:
                conn = db()
                user = conn.execute(
                    "SELECT * FROM users WHERE email = ?", (email,)
                ).fetchone()
                conn.close()
                if user and check_password_hash(user["password_hash"], password):
                    session["user_id"] = user["id"]
                    session["user_name"] = user["name"]
                    return redirect(url_for("products"))
                error = "Invalid email or password."

        return render_template("login.html", error=error, email=email)

    @app.route("/logout")
    @login_required
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/")
    @app.route("/products")
    @login_required
    def products():
        category = request.args.get("category", "All").strip()
        search = request.args.get("q", "").strip()

        query = "SELECT * FROM products WHERE 1=1"
        params = []

        if category and category != "All":
            query += " AND category = ?"
            params.append(category)

        if search:
            query += " AND (name LIKE ? OR botanical_name LIKE ? OR description LIKE ?)"
            like_val = f"%{search}%"
            params.extend([like_val, like_val, like_val])

        query += " ORDER BY id ASC"
        conn = db()
        items = conn.execute(query, params).fetchall()
        conn.close()

        return render_template(
            "products.html",
            products=items,
            selected_category=category,
            search_query=search,
        )

    @app.route("/product/<int:product_id>")
    @login_required
    def product_detail(product_id):
        conn = db()
        product = conn.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        conn.close()
        if not product:
            abort(404)
        return render_template("product_detail.html", product=product)

    def _cart_summary(conn, user_id):
        rows = conn.execute(
            """
            SELECT c.id AS cart_id, c.quantity, p.id AS product_id, p.name, p.pot_size,
                   p.price, p.stock, p.image
            FROM cart_items c
            JOIN products p ON c.product_id = p.id
            WHERE c.user_id = ?
            ORDER BY c.id ASC
            """,
            (user_id,),
        ).fetchall()
        subtotal = sum(r["price"] * r["quantity"] for r in rows)
        if subtotal == 0:
            delivery = 0
        elif subtotal > 999:
            delivery = 0
        else:
            delivery = 60
        total = subtotal + delivery
        return rows, subtotal, delivery, total

    @app.route("/cart")
    @login_required
    def cart():
        conn = db()
        items, subtotal, delivery, total = _cart_summary(conn, session["user_id"])
        conn.close()
        return render_template(
            "cart.html",
            items=items,
            subtotal=subtotal,
            delivery=delivery,
            total=total,
        )

    @app.route("/cart/add", methods=["POST"])
    @login_required
    def add_to_cart():
        product_id = request.form.get("product_id", type=int)
        if not product_id and request.is_json:
            product_id = request.get_json(silent=True, force=True).get("product_id")

        conn = db()
        product = conn.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()

        if not product or product["stock"] <= 0:
            conn.close()
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"ok": False, "message": "Out of stock"}), 400
            return redirect(url_for("products"))

        existing = conn.execute(
            "SELECT id, quantity FROM cart_items WHERE user_id = ? AND product_id = ?",
            (session["user_id"], product_id),
        ).fetchone()

        if existing:
            new_qty = min(existing["quantity"] + 1, product["stock"])
            conn.execute(
                "UPDATE cart_items SET quantity = ? WHERE id = ?",
                (new_qty, existing["id"]),
            )
        else:
            conn.execute(
                "INSERT INTO cart_items (user_id, product_id, quantity) VALUES (?, ?, 1)",
                (session["user_id"], product_id),
            )
        conn.commit()

        row = conn.execute(
            "SELECT COALESCE(SUM(quantity), 0) AS total FROM cart_items WHERE user_id = ?",
            (session["user_id"],),
        ).fetchone()
        conn.close()

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify(
                {
                    "ok": True,
                    "cart_count": row["total"],
                    "message": f"{product['name']} added to cart",
                }
            )
        return redirect(url_for("cart"))

    @app.route("/cart/update", methods=["POST"])
    @login_required
    def update_cart():
        product_id = request.form.get("product_id", type=int)
        action = request.form.get("action", "")

        conn = db()
        item = conn.execute(
            """
            SELECT c.id, c.quantity, p.stock
            FROM cart_items c
            JOIN products p ON c.product_id = p.id
            WHERE c.user_id = ? AND c.product_id = ?
            """,
            (session["user_id"], product_id),
        ).fetchone()

        if item:
            if action == "inc":
                new_qty = min(item["quantity"] + 1, item["stock"])
                conn.execute(
                    "UPDATE cart_items SET quantity = ? WHERE id = ?",
                    (new_qty, item["id"]),
                )
            elif action == "dec":
                if item["quantity"] <= 1:
                    conn.execute("DELETE FROM cart_items WHERE id = ?", (item["id"],))
                else:
                    conn.execute(
                        "UPDATE cart_items SET quantity = ? WHERE id = ?",
                        (item["quantity"] - 1, item["id"]),
                    )
            elif action == "remove":
                conn.execute("DELETE FROM cart_items WHERE id = ?", (item["id"],))
            conn.commit()

        conn.close()
        return redirect(url_for("cart"))

    @app.route("/checkout", methods=["GET", "POST"])
    @login_required
    def checkout():
        conn = db()
        items, subtotal, delivery, total = _cart_summary(conn, session["user_id"])
        if not items:
            conn.close()
            return redirect(url_for("cart"))

        errors = {}
        form_data = {
            "full_name": session.get("user_name", ""),
            "address": "",
            "pincode": "",
        }

        if request.method == "POST":
            full_name = request.form.get("full_name", "").strip()
            address = request.form.get("address", "").strip()
            pincode = request.form.get("pincode", "").strip()
            form_data = {
                "full_name": full_name,
                "address": address,
                "pincode": pincode,
            }

            if not full_name:
                errors["full_name"] = "Please enter recipient name."
            if len(address) < 5:
                errors["address"] = "Please enter a complete delivery address."
            if not re.match(r"^\d{6}$", pincode):
                errors["pincode"] = "Pincode must be 6 digits."

            if not errors:
                today_str = datetime.now().strftime("%Y%m%d")
                count_row = conn.execute(
                    "SELECT COUNT(*) AS cnt FROM orders"
                ).fetchone()
                running_no = (count_row["cnt"] if count_row else 0) + 1
                order_number = f"GR-{today_str}-{running_no:04d}"

                d_start = (datetime.now() + timedelta(days=3)).strftime("%d %b %Y")
                d_end = (datetime.now() + timedelta(days=5)).strftime("%d %b %Y")
                expected_delivery = f"{d_start} - {d_end}"

                cur = conn.execute(
                    """
                    INSERT INTO orders
                    (order_number, user_id, full_name, address, pincode, subtotal, delivery_charge, total, payment_method, expected_delivery)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Cash on Delivery', ?)
                    """,
                    (
                        order_number,
                        session["user_id"],
                        full_name,
                        address,
                        pincode,
                        subtotal,
                        delivery,
                        total,
                        expected_delivery,
                    ),
                )
                order_id = cur.lastrowid

                for item in items:
                    conn.execute(
                        """
                        INSERT INTO order_items (order_id, product_id, product_name, price, quantity)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            order_id,
                            item["product_id"],
                            item["name"],
                            item["price"],
                            item["quantity"],
                        ),
                    )

                conn.execute(
                    "DELETE FROM cart_items WHERE user_id = ?", (session["user_id"],)
                )
                conn.commit()
                conn.close()
                return redirect(url_for("order_confirmation", order_number=order_number))

        conn.close()
        return render_template(
            "checkout.html",
            items=items,
            subtotal=subtotal,
            delivery=delivery,
            total=total,
            errors=errors,
            form_data=form_data,
        )

    @app.route("/order/<order_number>")
    @login_required
    def order_confirmation(order_number):
        conn = db()
        order = conn.execute(
            "SELECT * FROM orders WHERE order_number = ? AND user_id = ?",
            (order_number, session["user_id"]),
        ).fetchone()
        if not order:
            conn.close()
            abort(404)
        items = conn.execute(
            "SELECT * FROM order_items WHERE order_id = ?", (order["id"],)
        ).fetchall()
        conn.close()
        return render_template("order_confirmation.html", order=order, items=items)

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("404.html"), 404

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
