from flask import Blueprint, request, redirect, url_for, render_template
from .extensions import db
from .models import User, Item, Sale, Expense
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user

main = Blueprint("main", __name__)

@main.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("main.admin" if current_user.role == "admin" else "main.staff"))
    return redirect(url_for("main.login"))

# LOGIN
@main.route("/login", methods=["GET", "POST"])
def login():
    message = ""
    if request.method == "POST":
        user = User.query.filter_by(username=request.form["username"]).first()
        if user and check_password_hash(user.password, request.form["password"]):
            login_user(user)
            return redirect(url_for("main.home"))
        message = "Invalid credentials ❌"
    return render_template("login.html", message=message)

# DASHBOARDS
@main.route("/admin")
@login_required
def admin():
    if current_user.role != "admin":
        return "Access denied ❌"
    return render_template("admin.html")

@main.route("/staff")
@login_required
def staff():
    if current_user.role != "staff":
        return "Access denied ❌"
    return render_template("staff.html")

# CREATE USER
@main.route("/create-user", methods=["GET", "POST"])
@login_required
def create_user():
    if current_user.role != "admin":
        return "Access denied ❌"

    message = ""
    if request.method == "POST":
        if User.query.filter_by(username=request.form["username"]).first():
            message = "Username exists ❌"
        else:
            user = User(
                username=request.form["username"],
                password=generate_password_hash(request.form["password"]),
                role=request.form["role"]
            )
            db.session.add(user)
            db.session.commit()
            message = "User created ✅"
    return render_template("create_user.html", message=message)

# ---------------- ITEMS ---------------- #

@main.route("/items")
@login_required
def items():
    return render_template("items.html", items=Item.query.all())

@main.route("/add-item", methods=["GET", "POST"])
@login_required
def add_item():
    if current_user.role != "admin":
        return "Access denied ❌"

    message = ""
    if request.method == "POST":
        item = Item(
            name=request.form["name"],
            price=float(request.form["price"]),
            quantity=int(request.form["quantity"])
        )
        db.session.add(item)
        db.session.commit()
        message = "Item added ✅"

    return render_template("add_item.html", message=message)

# ---------------- SALES ---------------- #

@main.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    message = ""
    items = Item.query.all()

    if request.method == "POST":
        item = Item.query.get(int(request.form["item_id"]))
        qty = int(request.form["quantity"])

        if qty > item.quantity:
            message = "Not enough stock ❌"
        else:
            total = item.price * qty
            item.quantity -= qty

            db.session.add(Sale(item_id=item.id, quantity=qty, total_price=total))
            db.session.commit()

            message = f"Sale successful ✅ Total: {total}"

    return render_template("sell.html", items=items, message=message)

@main.route("/sales")
@login_required
def sales():
    if current_user.role != "admin":
        return "Access denied ❌"
    return render_template("sales.html", sales=Sale.query.all())

# ---------------- EXPENSES ---------------- #

@main.route("/add-expense", methods=["GET", "POST"])
@login_required
def add_expense():
    if current_user.role != "admin":
        return "Access denied ❌"

    message = ""
    if request.method == "POST":
        expense = Expense(
            description=request.form["description"],
            amount=float(request.form["amount"])
        )
        db.session.add(expense)
        db.session.commit()
        message = "Expense added ✅"

    return render_template("add_expense.html", message=message)

# ---------------- FINANCIAL SUMMARY ---------------- #

@main.route("/finance")
@login_required
def finance():
    if current_user.role != "admin":
        return "Access denied ❌"

    total_sales = sum(s.total_price for s in Sale.query.all())
    total_expenses = sum(e.amount for e in Expense.query.all())
    profit = total_sales - total_expenses

    return render_template("finance.html",
                           sales=total_sales,
                           expenses=total_expenses,
                           profit=profit)

# LOGOUT
@main.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.login"))