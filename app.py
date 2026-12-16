
from flask import (
    Flask, render_template, render_template_string,
    request, redirect, url_for, session
)

from werkzeug.security import (
    check_password_hash,
    generate_password_hash
)

from functools import wraps
import os

from db import get_db_connection
from mysql.connector import Error


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")


# --------------------------------------------------
# LOGIN PROTECTION
# --------------------------------------------------

def admin_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "admin_id" not in session:
            return redirect(url_for("admin_login"))
        return function(*args, **kwargs)
    return wrapper


def customer_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "customer_id" not in session:
            return redirect(url_for("customer_login"))
        return function(*args, **kwargs)
    return wrapper


# --------------------------------------------------
# ADMIN LOGIN
# --------------------------------------------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                "SELECT * FROM admins WHERE username = %s",
                (username,)
            )

            admin = cursor.fetchone()

            if admin and check_password_hash(
                admin["password_hash"], password
            ):
                session.pop("admin_id", None)
                session.pop("admin_username", None)

                session["admin_id"] = admin["admin_id"]
                session["admin_username"] = admin["username"]

                return redirect(url_for("admin_products"))

            return render_template(
                "admin_login.html",
                error="Invalid username or password."
            )

        except Error as e:
            print("Admin login error:", e)

            return render_template(
                "admin_login.html",
                error="Database error. Please try again."
            )

        finally:
            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():

    session.pop("admin_id", None)
    session.pop("admin_username", None)

    return redirect(url_for("admin_login"))


# --------------------------------------------------
# CUSTOMER REGISTRATION
# --------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not full_name or not email or not password:
            return render_template(
                "register.html",
                error="Please fill in all required fields."
            )

        if password != confirm_password:
            return render_template(
                "register.html",
                error="Passwords do not match."
            )

        if len(password) < 8:
            return render_template(
                "register.html",
                error="Password must contain at least 8 characters."
            )

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            password_hash = generate_password_hash(password)

            cursor.execute("""
                INSERT INTO customers
                (full_name, email, phone, password_hash)
                VALUES (%s, %s, %s, %s)
            """, (
                full_name,
                email,
                phone or None,
                password_hash
            ))

            new_customer_id = cursor.lastrowid

            # Create a separate cart for the new customer
            cursor.execute("""
                INSERT INTO carts (customer_id)
                VALUES (%s)
            """, (new_customer_id,))

            connection.commit()

            return """
                <h2>Registration Successful!</h2>
                <p>Your customer account has been created.</p>
                <a href="/customer-login">Login to your account</a>
            """

        except Error as e:

            if connection:
                connection.rollback()

            print("Registration error:", e)

            if getattr(e, "errno", None) == 1062:
                error_message = "This email address is already registered."
            else:
                error_message = "Registration failed. Please try again."

            return render_template(
                "register.html",
                error=error_message
            )

        finally:
            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

    return render_template("register.html")


# --------------------------------------------------
# CUSTOMER LOGIN
# --------------------------------------------------

@app.route("/customer-login", methods=["GET", "POST"])
def customer_login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT customer_id, full_name, email, password_hash
                FROM customers
                WHERE email = %s
            """, (email,))

            customer = cursor.fetchone()

            if (
                customer
                and customer["password_hash"]
                and check_password_hash(
                    customer["password_hash"],
                    password
                )
            ):

                # Save customer details in the session
                session.pop("customer_id", None)
                session.pop("customer_name", None)

                session["customer_id"] = customer["customer_id"]
                session["customer_name"] = customer["full_name"]

                # Check whether this customer already has a cart
                cursor.execute("""
                    SELECT cart_id
                    FROM carts
                    WHERE customer_id = %s
                """, (customer["customer_id"],))

                cart = cursor.fetchone()

                # Create a cart only if one does not exist
                if not cart:
                    cursor.execute("""
                        INSERT INTO carts (customer_id)
                        VALUES (%s)
                    """, (customer["customer_id"],))

                    connection.commit()

                return redirect(url_for("products"))

            return render_template(
                "customer_login.html",
                error="Invalid email or password."
            )

        except Error as e:

            if connection:
                connection.rollback()

            print("Customer login error:", e)

            return render_template(
                "customer_login.html",
                error="Database error. Please try again."
            )

        finally:
            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

    return render_template("customer_login.html")


# --------------------------------------------------
# CUSTOMER LOGOUT
# --------------------------------------------------

@app.route("/customer-logout")
def customer_logout():

    session.pop("customer_id", None)
    session.pop("customer_name", None)

    return redirect(url_for("customer_login"))


# --------------------------------------------------
# 1. HOME PAGE
# --------------------------------------------------


# --------------------------------------------------
# 1. HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                product_id,
                product_name,
                price,
                image_url,
                stock_quantity
            FROM products
            ORDER BY product_id
            LIMIT 4
        """)

        featured_products = cursor.fetchall()

        return render_template(
            "home.html",
            featured_products=featured_products
        )

    except Error as e:
        print("Home Page Error:", e)

        return render_template(
            "home.html",
            featured_products=[]
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()



# --------------------------------------------------
# 2. PRODUCTS PAGE
# --------------------------------------------------

@app.route("/products")
def products():

    connection = None
    cursor = None

    search = request.args.get("search", "").strip()

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        if search:
            cursor.execute("""
                SELECT p.*, c.category_name
                FROM products p
                LEFT JOIN categories c
                ON p.category_id = c.category_id
                WHERE p.product_name LIKE %s
                   OR c.category_name LIKE %s
            """, (f"%{search}%", f"%{search}%"))

        else:
            cursor.execute("""
                SELECT p.*, c.category_name
                FROM products p
                LEFT JOIN categories c
                ON p.category_id = c.category_id
                ORDER BY p.product_id
            """)

        products = cursor.fetchall()

        return render_template(
            "products.html",
            products=products,
            search=search
        )

    except Error as e:
        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 3. VIEW CART
# --------------------------------------------------

@app.route("/cart")
@customer_required
def view_cart():

    customer_id = session["customer_id"]

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT cart_id
            FROM carts
            WHERE customer_id = %s
        """, (customer_id,))

        cart = cursor.fetchone()

        if not cart:
            return "Cart not found."

        cursor.execute("""
            SELECT
                ci.cart_item_id,
                ci.quantity,
                p.product_id,
                p.product_name,
                p.price,
                p.image_url,
                p.stock_quantity,
                (ci.quantity * p.price) AS subtotal
            FROM cart_items ci
            JOIN products p
            ON ci.product_id = p.product_id
            WHERE ci.cart_id = %s
        """, (cart["cart_id"],))

        cart_items = cursor.fetchall()
        total = sum(item["subtotal"] for item in cart_items)

        return render_template(
            "cart.html",
            cart_items=cart_items,
            total=total
        )

    except Error as e:
        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 4. ADD TO CART
# --------------------------------------------------

@app.route("/add-to-cart/<int:product_id>", methods=["POST"])
@customer_required
def add_to_cart(product_id):

    customer_id = session["customer_id"]

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT stock_quantity
            FROM products
            WHERE product_id = %s
        """, (product_id,))

        product = cursor.fetchone()

        if not product or product["stock_quantity"] < 1:
            return "Product is out of stock."

        cursor.execute("""
            SELECT cart_id
            FROM carts
            WHERE customer_id = %s
        """, (customer_id,))

        cart = cursor.fetchone()

        if not cart:
            return "Cart not found."

        cursor.execute("""
            SELECT cart_item_id, quantity
            FROM cart_items
            WHERE cart_id = %s AND product_id = %s
        """, (cart["cart_id"], product_id))

        item = cursor.fetchone()

        if item:

            if item["quantity"] >= product["stock_quantity"]:
                return "Maximum available stock already added."

            cursor.execute("""
                UPDATE cart_items
                SET quantity = quantity + 1
                WHERE cart_item_id = %s
            """, (item["cart_item_id"],))

        else:

            cursor.execute("""
                INSERT INTO cart_items
                (cart_id, product_id, quantity)
                VALUES (%s, %s, 1)
            """, (cart["cart_id"], product_id))

        connection.commit()

        return redirect(url_for("view_cart"))

    except Error as e:

        if connection:
            connection.rollback()

        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 5. INCREASE CART QUANTITY
# --------------------------------------------------

@app.route("/increase-cart/<int:cart_item_id>", methods=["POST"])
@customer_required
def increase_cart(cart_item_id):

    customer_id = session["customer_id"]

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT ci.quantity, p.stock_quantity
            FROM cart_items ci
            JOIN carts c ON ci.cart_id = c.cart_id
            JOIN products p ON ci.product_id = p.product_id
            WHERE ci.cart_item_id = %s
              AND c.customer_id = %s
        """, (cart_item_id, customer_id))

        item = cursor.fetchone()

        if item and item["quantity"] < item["stock_quantity"]:

            cursor.execute("""
                UPDATE cart_items
                SET quantity = quantity + 1
                WHERE cart_item_id = %s
            """, (cart_item_id,))

            connection.commit()

        return redirect(url_for("view_cart"))

    except Error as e:

        if connection:
            connection.rollback()

        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 6. DECREASE CART QUANTITY
# --------------------------------------------------

@app.route("/decrease-cart/<int:cart_item_id>", methods=["POST"])
@customer_required
def decrease_cart(cart_item_id):

    customer_id = session["customer_id"]

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT ci.quantity
            FROM cart_items ci
            JOIN carts c ON ci.cart_id = c.cart_id
            WHERE ci.cart_item_id = %s
              AND c.customer_id = %s
        """, (cart_item_id, customer_id))

        item = cursor.fetchone()

        if item:

            if item["quantity"] > 1:

                cursor.execute("""
                    UPDATE cart_items
                    SET quantity = quantity - 1
                    WHERE cart_item_id = %s
                """, (cart_item_id,))

            else:

                cursor.execute("""
                    DELETE FROM cart_items
                    WHERE cart_item_id = %s
                """, (cart_item_id,))

            connection.commit()

        return redirect(url_for("view_cart"))

    except Error as e:

        if connection:
            connection.rollback()

        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 7. REMOVE CART ITEM
# --------------------------------------------------

@app.route("/remove-cart/<int:cart_item_id>", methods=["POST"])
@customer_required
def remove_cart(cart_item_id):

    customer_id = session["customer_id"]

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            DELETE ci
            FROM cart_items ci
            JOIN carts c ON ci.cart_id = c.cart_id
            WHERE ci.cart_item_id = %s
              AND c.customer_id = %s
        """, (cart_item_id, customer_id))

        connection.commit()

        return redirect(url_for("view_cart"))

    except Error as e:

        if connection:
            connection.rollback()

        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 8. CHECKOUT
# --------------------------------------------------

@app.route("/checkout", methods=["GET", "POST"])
@customer_required
def checkout():

    customer_id = session["customer_id"]

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT cart_id
            FROM carts
            WHERE customer_id = %s
        """, (customer_id,))

        cart = cursor.fetchone()

        if not cart:
            return "Cart not found."

        cursor.execute("""
            SELECT
                ci.product_id,
                ci.quantity,
                p.product_name,
                p.price,
                p.stock_quantity,
                (ci.quantity * p.price) AS subtotal
            FROM cart_items ci
            JOIN products p ON ci.product_id = p.product_id
            WHERE ci.cart_id = %s
        """, (cart["cart_id"],))

        cart_items = cursor.fetchall()

        if not cart_items:
            return "Your cart is empty."

        total = sum(item["subtotal"] for item in cart_items)

        if request.method == "GET":
            return render_template(
                "checkout.html",
                cart_items=cart_items,
                total=total
            )

        delivery_address = request.form.get(
            "delivery_address", ""
        ).strip()

        payment_method = request.form.get("payment_method")

        allowed_methods = [
            "UPI",
            "Card",
            "Cash on Delivery"
        ]

        if not delivery_address:
            return "Please enter your delivery address."

        if payment_method not in allowed_methods:
            return "Invalid payment method."

        # Finish the initial read transaction
        connection.commit()
        connection.start_transaction()

        # Check stock again before placing the order
        for item in cart_items:

            cursor.execute("""
                SELECT stock_quantity
                FROM products
                WHERE product_id = %s
                FOR UPDATE
            """, (item["product_id"],))

            product = cursor.fetchone()

            if (
                not product
                or product["stock_quantity"] < item["quantity"]
            ):
                raise Exception(
                    f"Insufficient stock for {item['product_name']}"
                )

        cursor.execute("""
            INSERT INTO orders
            (customer_id, total_amount, delivery_address, order_status)
            VALUES (%s, %s, %s, 'Pending')
        """, (customer_id, total, delivery_address))

        order_id = cursor.lastrowid

        for item in cart_items:

            cursor.execute("""
                INSERT INTO order_items
                (order_id, product_id, quantity, unit_price)
                VALUES (%s, %s, %s, %s)
            """, (
                order_id,
                item["product_id"],
                item["quantity"],
                item["price"]
            ))

            cursor.execute("""
                UPDATE products
                SET stock_quantity = stock_quantity - %s
                WHERE product_id = %s
            """, (item["quantity"], item["product_id"]))

        cursor.execute("""
            INSERT INTO payments
            (order_id, payment_method, payment_status)
            VALUES (%s, %s, 'Pending')
        """, (order_id, payment_method))

        cursor.execute("""
            DELETE FROM cart_items
            WHERE cart_id = %s
        """, (cart["cart_id"],))

        connection.commit()

        return redirect(
            url_for("order_confirmation", order_id=order_id)
        )

    except Exception as e:

        if connection:
            connection.rollback()

        return f"Checkout Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 9. ORDER CONFIRMATION
# --------------------------------------------------

@app.route("/order-confirmation/<int:order_id>")
@customer_required
def order_confirmation(order_id):

    customer_id = session["customer_id"]

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM orders
            WHERE order_id = %s
              AND customer_id = %s
        """, (order_id, customer_id))

        order = cursor.fetchone()

        if not order:
            return "Order not found."

        cursor.execute("""
            SELECT payment_method, payment_status
            FROM payments
            WHERE order_id = %s
        """, (order_id,))

        payment = cursor.fetchone()

        return render_template(
            "order_confirmation.html",
            order=order,
            payment=payment
        )

    except Error as e:
        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 10. MY ORDERS
# --------------------------------------------------

@app.route("/my-orders")
@customer_required
def my_orders():

    customer_id = session["customer_id"]

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                order_id,
                order_date,
                total_amount,
                order_status
            FROM orders
            WHERE customer_id = %s
            ORDER BY order_date DESC
        """, (customer_id,))

        orders = cursor.fetchall()

        return render_template(
            "my_orders.html",
            orders=orders
        )

    except Error as e:
        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 11. ORDER DETAILS
# --------------------------------------------------

@app.route("/order-details/<int:order_id>")
@customer_required
def order_details(order_id):

    customer_id = session["customer_id"]

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM orders
            WHERE order_id = %s
              AND customer_id = %s
        """, (order_id, customer_id))

        order = cursor.fetchone()

        if not order:
            return "Order not found."

        cursor.execute("""
            SELECT
                oi.quantity,
                oi.unit_price,
                p.product_name,
                (oi.quantity * oi.unit_price) AS subtotal
            FROM order_items oi
            JOIN products p
            ON oi.product_id = p.product_id
            WHERE oi.order_id = %s
        """, (order_id,))

        items = cursor.fetchall()

        cursor.execute("""
            SELECT
                payment_method,
                payment_status,
                payment_date
            FROM payments
            WHERE order_id = %s
        """, (order_id,))

        payment = cursor.fetchone()

        return render_template(
            "order_details.html",
            order=order,
            items=items,
            payment=payment
        )

    except Error as e:
        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 12. ADMIN - VIEW ALL ORDERS
# --------------------------------------------------

@app.route("/admin/orders")
@admin_required
def admin_orders():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                order_id,
                customer_id,
                order_date,
                total_amount,
                order_status
            FROM orders
            ORDER BY order_date DESC
        """)

        orders = cursor.fetchall()

        return render_template(
            "admin_orders.html",
            orders=orders
        )

    except Error as e:
        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 13. ADMIN - UPDATE ORDER STATUS
# --------------------------------------------------

@app.route("/admin/update-order/<int:order_id>", methods=["POST"])
@admin_required
def update_order_status(order_id):

    connection = None
    cursor = None

    allowed_statuses = [
        "Pending",
        "Processing",
        "Shipped",
        "Delivered",
        "Cancelled"
    ]

    new_status = request.form.get("order_status")

    if new_status not in allowed_statuses:
        return "Invalid order status."

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE orders
            SET order_status = %s
            WHERE order_id = %s
        """, (new_status, order_id))

        if cursor.rowcount == 0:
            connection.rollback()
            return "Order not found."

        connection.commit()

        return redirect(url_for("admin_orders"))

    except Error as e:

        if connection:
            connection.rollback()

        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 14. ADMIN - VIEW ALL PRODUCTS
# --------------------------------------------------

@app.route("/admin/products")
@admin_required
def admin_products():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                p.product_id,
                p.product_name,
                p.price,
                p.stock_quantity,
                p.image_url,
                c.category_name
            FROM products p
            LEFT JOIN categories c
            ON p.category_id = c.category_id
            ORDER BY p.product_id
        """)

        products = cursor.fetchall()

        return render_template(
            "admin_products.html",
            products=products
        )

    except Error as e:
        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 15. ADMIN - ADD PRODUCT
# --------------------------------------------------

@app.route("/admin/add-product", methods=["GET", "POST"])
@admin_required
def add_product():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            product_name = request.form.get(
                "product_name", ""
            ).strip()

            description = request.form.get(
                "description", ""
            ).strip()

            price = request.form.get("price")
            category_id = request.form.get("category_id")
            stock_quantity = request.form.get("stock_quantity")
            image_url = request.form.get("image_url", "").strip()

            if (
                not product_name
                or not price
                or not category_id
                or not stock_quantity
            ):
                return "Please fill in all required fields."

            try:
                price = float(price)
                category_id = int(category_id)
                stock_quantity = int(stock_quantity)

                if price <= 0 or stock_quantity < 0:
                    return "Enter a positive price and non-negative stock."

            except ValueError:
                return "Invalid price, category or stock value."

            cursor.execute("""
                INSERT INTO products
                (product_name, description, price, category_id,
                 stock_quantity, image_url)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                product_name,
                description,
                price,
                category_id,
                stock_quantity,
                image_url or None
            ))

            connection.commit()

            return redirect(url_for("admin_products"))

        cursor.execute("""
            SELECT category_id, category_name
            FROM categories
            ORDER BY category_name
        """)

        categories = cursor.fetchall()

        return render_template_string("""
            <h1>Add New Product</h1>

            <form method="POST">

                <p>Product Name:
                <input type="text" name="product_name" required></p>

                <p>Description:
                <textarea name="description"></textarea></p>

                <p>Price:
                <input type="number" name="price"
                       step="0.01" min="0.01" required></p>

                <p>Category:
                <select name="category_id" required>
                    {% for category in categories %}
                    <option value="{{ category.category_id }}">
                        {{ category.category_name }}
                    </option>
                    {% endfor %}
                </select></p>

                <p>Stock:
                <input type="number" name="stock_quantity"
                       min="0" required></p>

                <p>Image URL:
                <input type="text" name="image_url"></p>

                <button type="submit">Add Product</button>

            </form>

            <p><a href="{{ url_for('admin_products') }}">
                Back to Products
            </a></p>
        """, categories=categories)

    except (Error, ValueError) as e:

        if connection:
            connection.rollback()

        return f"Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 16. ADMIN - EDIT PRODUCT
# --------------------------------------------------

@app.route("/admin/edit-product/<int:product_id>",
           methods=["GET", "POST"])
@admin_required
def edit_product(product_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            product_name = request.form.get(
                "product_name", ""
            ).strip()

            description = request.form.get(
                "description", ""
            ).strip()

            image_url = request.form.get("image_url", "").strip()

            try:
                price = float(request.form.get("price"))
                category_id = int(request.form.get("category_id"))
                stock_quantity = int(request.form.get("stock_quantity"))

                if (
                    not product_name
                    or price <= 0
                    or stock_quantity < 0
                ):
                    return "Enter valid product details."

            except (ValueError, TypeError):
                return "Invalid product details."

            cursor.execute("""
                UPDATE products
                SET product_name = %s,
                    description = %s,
                    price = %s,
                    category_id = %s,
                    stock_quantity = %s,
                    image_url = %s
                WHERE product_id = %s
            """, (
                product_name,
                description,
                price,
                category_id,
                stock_quantity,
                image_url or None,
                product_id
            ))

            connection.commit()

            return redirect(url_for("admin_products"))

        cursor.execute("""
            SELECT *
            FROM products
            WHERE product_id = %s
        """, (product_id,))

        product = cursor.fetchone()

        if not product:
            return "Product not found."

        cursor.execute("""
            SELECT category_id, category_name
            FROM categories
            ORDER BY category_name
        """)

        categories = cursor.fetchall()

        return render_template_string("""
            <h1>Edit Product</h1>

            <form method="POST">

                <p>Product Name:
                <input type="text" name="product_name"
                       value="{{ product.product_name }}" required></p>

                <p>Description:
                <textarea name="description">{{ product.description or '' }}</textarea></p>

                <p>Price:
                <input type="number" name="price"
                       step="0.01" min="0.01"
                       value="{{ product.price }}" required></p>

                <p>Category:
                <select name="category_id" required>
                    {% for category in categories %}
                    <option value="{{ category.category_id }}"
                        {% if category.category_id == product.category_id %}
                        selected
                        {% endif %}>
                        {{ category.category_name }}
                    </option>
                    {% endfor %}
                </select></p>

                <p>Stock:
                <input type="number" name="stock_quantity"
                       min="0" value="{{ product.stock_quantity }}"
                       required></p>

                <p>Image URL:
                <input type="text" name="image_url"
                       value="{{ product.image_url or '' }}"></p>

                <button type="submit">Save Changes</button>

            </form>

            <p><a href="{{ url_for('admin_products') }}">
                Back to Products
            </a></p>
        """, product=product, categories=categories)

    except Error as e:

        if connection:
            connection.rollback()

        return f"Database Error: {e}"

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 17. ADMIN - DELETE PRODUCT
# --------------------------------------------------

@app.route("/admin/delete-product/<int:product_id>",
           methods=["POST"])
@admin_required
def delete_product(product_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM products
            WHERE product_id = %s
        """, (product_id,))

        if cursor.rowcount == 0:
            connection.rollback()
            return "Product not found."

        connection.commit()

        return redirect(url_for("admin_products"))

    except Error as e:

        if connection:
            connection.rollback()

        return (
            "This product could not be deleted. "
            "It may already be included in an order. "
            f"Database message: {e}"
        )

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 18. CUSTOMER - MY ACCOUNT
# --------------------------------------------------

@app.route("/my-account")
@customer_required
def my_account():

    connection = None
    cursor = None

    try:
        customer_id = session["customer_id"]

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                customer_id,
                full_name,
                email,
                phone,
                created_at
            FROM customers
            WHERE customer_id = %s
        """, (customer_id,))

        customer = cursor.fetchone()

        if not customer:
            return "Customer not found", 404

        return render_template(
            "my_account.html",
            customer=customer
        )

    except Error as e:
        print("Account Error:", e)
        return "Unable to load account details."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 19. CUSTOMER - EDIT PROFILE
# --------------------------------------------------

@app.route("/edit-profile", methods=["GET", "POST"])
@customer_required
def edit_profile():

    connection = None
    cursor = None

    try:
        customer_id = session["customer_id"]

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # UPDATE PROFILE
        if request.method == "POST":

            full_name = request.form.get(
                "full_name", ""
            ).strip()

            email = request.form.get(
                "email", ""
            ).strip().lower()

            phone = request.form.get(
                "phone", ""
            ).strip()

            if not full_name or not email:
                cursor.execute("""
                    SELECT customer_id, full_name, email, phone
                    FROM customers
                    WHERE customer_id = %s
                """, (customer_id,))

                customer = cursor.fetchone()

                return render_template(
                    "edit_profile.html",
                    customer=customer,
                    error="Name and email are required."
                )

            cursor.execute("""
                UPDATE customers
                SET full_name = %s,
                    email = %s,
                    phone = %s
                WHERE customer_id = %s
            """, (
                full_name,
                email,
                phone or None,
                customer_id
            ))

            connection.commit()

            # Update customer name in session
            session["customer_name"] = full_name

            return redirect(url_for("my_account"))

        # DISPLAY EXISTING DETAILS
        cursor.execute("""
            SELECT
                customer_id,
                full_name,
                email,
                phone
            FROM customers
            WHERE customer_id = %s
        """, (customer_id,))

        customer = cursor.fetchone()

        if not customer:
            return "Customer not found.", 404

        return render_template(
            "edit_profile.html",
            customer=customer
        )

    except Error as e:

        if connection:
            connection.rollback()

        print("Edit Profile Error:", e)

        if getattr(e, "errno", None) == 1062:
            return "This email address is already registered."

        return "Unable to update profile. Please try again."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# --------------------------------------------------
# 20. CUSTOMER - CHANGE PASSWORD
# --------------------------------------------------

@app.route("/change-password", methods=["GET", "POST"])
@customer_required
def change_password():

    connection = None
    cursor = None

    try:
        customer_id = session["customer_id"]

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            current_password = request.form.get(
                "current_password", ""
            )

            new_password = request.form.get(
                "new_password", ""
            )

            confirm_password = request.form.get(
                "confirm_password", ""
            )

            cursor.execute("""
                SELECT password_hash
                FROM customers
                WHERE customer_id = %s
            """, (customer_id,))

            customer = cursor.fetchone()

            if not customer or not customer["password_hash"]:
                return render_template(
                    "change_password.html",
                    error="Account password could not be verified."
                )

            if not check_password_hash(
                customer["password_hash"],
                current_password
            ):
                return render_template(
                    "change_password.html",
                    error="Current password is incorrect."
                )

            if len(new_password) < 8:
                return render_template(
                    "change_password.html",
                    error="New password must contain at least 8 characters."
                )

            if new_password != confirm_password:
                return render_template(
                    "change_password.html",
                    error="New passwords do not match."
                )

            if current_password == new_password:
                return render_template(
                    "change_password.html",
                    error="Choose a different new password."
                )

            new_password_hash = generate_password_hash(
                new_password
            )

            cursor.execute("""
                UPDATE customers
                SET password_hash = %s
                WHERE customer_id = %s
            """, (new_password_hash, customer_id))

            connection.commit()

            return render_template(
                "change_password.html",
                success="Password changed successfully!"
            )

        return render_template("change_password.html")

    except Error as e:

        if connection:
            connection.rollback()

        print("Change Password Error:", e)

        return "Unable to change password. Please try again."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# --------------------------------------------------
# 21. CUSTOMER - DELETE ACCOUNT
# --------------------------------------------------

@app.route("/delete-account", methods=["GET", "POST"])
@customer_required
def delete_account():

    connection = None
    cursor = None

    try:
        customer_id = session["customer_id"]

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            current_password = request.form.get(
                "current_password", ""
            )

            # Verify current password
            cursor.execute("""
                SELECT password_hash
                FROM customers
                WHERE customer_id = %s
            """, (customer_id,))

            customer = cursor.fetchone()

            if not customer or not customer["password_hash"]:
                return render_template(
                    "delete_account.html",
                    error="Unable to verify your account."
                )

            if not check_password_hash(
                customer["password_hash"],
                current_password
            ):
                return render_template(
                    "delete_account.html",
                    error="Incorrect password."
                )

            # Preserve existing order history
            cursor.execute("""
                SELECT COUNT(*) AS order_count
                FROM orders
                WHERE customer_id = %s
            """, (customer_id,))

            result = cursor.fetchone()

            if result["order_count"] > 0:
                return render_template(
                    "delete_account.html",
                    error="Account deletion is unavailable because this account has order history."
                )

            # Delete cart items and cart
            cursor.execute("""
                SELECT cart_id
                FROM carts
                WHERE customer_id = %s
            """, (customer_id,))

            cart = cursor.fetchone()

            if cart:
                cursor.execute("""
                    DELETE FROM cart_items
                    WHERE cart_id = %s
                """, (cart["cart_id"],))

                cursor.execute("""
                    DELETE FROM carts
                    WHERE customer_id = %s
                """, (customer_id,))

            # Delete customer account
            cursor.execute("""
                DELETE FROM customers
                WHERE customer_id = %s
            """, (customer_id,))

            connection.commit()

            # Log customer out
            session.clear()

            return redirect(url_for("products"))

        return render_template("delete_account.html")

    except Error as e:

        if connection:
            connection.rollback()

        print("Delete Account Error:", e)

        return "Unable to delete account. Please try again."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------------------------
# 22. CUSTOMER - DASHBOARD
# --------------------------------------------------

@app.route("/customer-dashboard")
@customer_required
def customer_dashboard():

    connection = None
    cursor = None

    try:
        customer_id = session["customer_id"]

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Get customer name
        cursor.execute("""
            SELECT full_name
            FROM customers
            WHERE customer_id = %s
        """, (customer_id,))

        customer = cursor.fetchone()

        if not customer:
            session.clear()
            return redirect(url_for("customer_login"))

        # Get total orders
        cursor.execute("""
            SELECT COUNT(*) AS total_orders
            FROM orders
            WHERE customer_id = %s
        """, (customer_id,))

        total_orders = cursor.fetchone()["total_orders"]

        # Get pending orders
        cursor.execute("""
            SELECT COUNT(*) AS pending_orders
            FROM orders
            WHERE customer_id = %s
            AND order_status = 'Pending'
        """, (customer_id,))

        pending_orders = cursor.fetchone()["pending_orders"]

        # Get delivered orders
        cursor.execute("""
            SELECT COUNT(*) AS delivered_orders
            FROM orders
            WHERE customer_id = %s
            AND order_status = 'Delivered'
        """, (customer_id,))

        delivered_orders = cursor.fetchone()["delivered_orders"]

        # Get five most recent orders
        cursor.execute("""
            SELECT
                order_id,
                order_date,
                total_amount,
                order_status
            FROM orders
            WHERE customer_id = %s
            ORDER BY order_date DESC
            LIMIT 5
        """, (customer_id,))

        recent_orders = cursor.fetchall()

        # Display dashboard
        return render_template(
            "customer_dashboard.html",
            customer_name=customer["full_name"],
            total_orders=total_orders,
            pending_orders=pending_orders,
            delivered_orders=delivered_orders,
            recent_orders=recent_orders
        )

    except Error as e:
        print("Customer Dashboard Error:", e)
        return "Unable to load customer dashboard."

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
