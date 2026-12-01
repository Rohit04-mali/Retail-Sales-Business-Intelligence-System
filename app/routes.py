import os
from datetime import datetime, date
from decimal import Decimal, InvalidOperation
import pandas as pd
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from sqlalchemy.exc import IntegrityError
from app import db
from app.models import Category, Store, Customer, Employee, Product, Inventory, Order, OrderItem, ImportBatch
from app.services import dashboard_metrics, category_sales, region_sales, low_stock_items, line_revenue

main = Blueprint("main", __name__)

@main.route("/")
def home():
    return redirect(url_for("main.dashboard"))

@main.route("/dashboard")
def dashboard():
    metrics = dashboard_metrics()
    return render_template("dashboard.html", metrics=metrics,
                           category_data=category_sales(),
                           region_data=region_sales(),
                           low_stock=low_stock_items()[:6])

@main.route("/sales", methods=["GET", "POST"])
def sales():
    if request.method == "POST":
        try:
            order_number = request.form["order_number"].strip()
            order_date = datetime.strptime(request.form["order_date"], "%Y-%m-%d").date()
            customer_name = request.form["customer_name"].strip()
            customer_email = request.form.get("customer_email", "").strip() or None
            product_id = int(request.form["product_id"])
            quantity = int(request.form["quantity"])
            discount = Decimal(request.form.get("discount_percent", "0"))
            store = Store.query.first()
            product = Product.query.get_or_404(product_id)
            if quantity <= 0 or discount < 0 or discount > 100:
                raise ValueError("Quantity must be positive and discount must be between 0 and 100.")
            customer = Customer.query.filter_by(email=customer_email).first() if customer_email else None
            if not customer:
                customer = Customer(name=customer_name, email=customer_email)
                db.session.add(customer)
                db.session.flush()
            order = Order(order_number=order_number, order_date=order_date,
                          customer_id=customer.id, store_id=store.id,
                          status="Completed")
            db.session.add(order)
            db.session.flush()
            db.session.add(OrderItem(order_id=order.id, product_id=product.id,
                                     quantity=quantity, unit_price=product.unit_price,
                                     unit_cost=product.unit_cost, discount_percent=discount))
            inv = Inventory.query.filter_by(product_id=product.id, store_id=store.id).first()
            if inv:
                inv.quantity -= quantity
            db.session.commit()
            flash("Sale recorded successfully.", "success")
        except (ValueError, InvalidOperation, KeyError) as exc:
            db.session.rollback()
            flash(f"Could not save sale: {exc}", "danger")
        except IntegrityError:
            db.session.rollback()
            flash("Order number already exists or data violates a database constraint.", "danger")
        return redirect(url_for("main.sales"))

    orders = Order.query.order_by(Order.order_date.desc()).limit(200).all()
    products = Product.query.filter_by(active=True).order_by(Product.name).all()
    customers = Customer.query.order_by(Customer.name).all()
    return render_template("sales.html", orders=orders, products=products, customers=customers)

@main.route("/products", methods=["GET", "POST"])
def products():
    if request.method == "POST":
        try:
            category_name = request.form["category"].strip()
            category = Category.query.filter_by(name=category_name).first()
            if not category:
                category = Category(name=category_name)
                db.session.add(category)
                db.session.flush()
            product = Product(
                sku=request.form["sku"].strip(),
                name=request.form["name"].strip(),
                category_id=category.id,
                unit_price=Decimal(request.form["unit_price"]),
                unit_cost=Decimal(request.form["unit_cost"]),
                reorder_level=int(request.form.get("reorder_level", 5))
            )
            db.session.add(product)
            db.session.flush()
            store = Store.query.first()
            db.session.add(Inventory(product_id=product.id, store_id=store.id,
                                     quantity=int(request.form.get("stock", 0))))
            db.session.commit()
            flash("Product added successfully.", "success")
        except (ValueError, InvalidOperation, KeyError) as exc:
            db.session.rollback()
            flash(f"Could not add product: {exc}", "danger")
        except IntegrityError:
            db.session.rollback()
            flash("SKU already exists or product data is invalid.", "danger")
        return redirect(url_for("main.products"))

    product_rows = Product.query.order_by(Product.name).all()
    inventory_rows = Inventory.query.all()
    return render_template("products.html", products=product_rows, inventory=inventory_rows)

@main.route("/inventory/adjust", methods=["POST"])
def adjust_inventory():
    try:
        inventory = Inventory.query.get_or_404(int(request.form["inventory_id"]))
        adjustment = int(request.form["adjustment"])
        if inventory.quantity + adjustment < 0:
            raise ValueError("Stock cannot become negative.")
        inventory.quantity += adjustment
        db.session.commit()
        flash("Inventory updated.", "success")
    except (ValueError, KeyError) as exc:
        db.session.rollback()
        flash(f"Inventory not updated: {exc}", "danger")
    return redirect(url_for("main.products"))

@main.route("/analytics")
def analytics():
    return render_template("analytics.html", category_data=category_sales(),
                           region_data=region_sales(), metrics=dashboard_metrics())

@main.route("/import", methods=["POST"])
def import_csv():
    uploaded = request.files.get("file")
    if not uploaded or not uploaded.filename.lower().endswith(".csv"):
        flash("Choose a CSV file.", "danger")
        return redirect(url_for("main.sales"))
    path = os.path.join(current_app.config["UPLOAD_FOLDER"], uploaded.filename)
    uploaded.save(path)
    required = {"order_date", "order_number", "customer_name", "product_sku",
                "quantity", "unit_price", "discount_percent", "store_name"}
    accepted = rejected = 0
    errors = []
    try:
        df = pd.read_csv(path)
        df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
        missing = required - set(df.columns)
        if missing:
            raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
        for idx, row in df.iterrows():
            try:
                order_date = pd.to_datetime(row["order_date"], errors="raise").date()
                qty = int(row["quantity"])
                price = Decimal(str(row["unit_price"]))
                discount = Decimal(str(row["discount_percent"]))
                if qty <= 0 or price < 0 or discount < 0 or discount > 100:
                    raise ValueError("Invalid quantity, price, or discount")
                store_name = str(row["store_name"]).strip()
                store = Store.query.filter_by(name=store_name).first()
                if not store:
                    store = Store(name=store_name,
                                  city=str(row.get("city", "Not specified")),
                                  region=str(row.get("region", "Not specified")))
                    db.session.add(store)
                    db.session.flush()
                email = str(row.get("customer_email", "")).strip()
                if email.lower() in ("", "nan", "none"):
                    email = None
                customer = Customer.query.filter_by(email=email).first() if email else None
                if not customer:
                    customer = Customer(name=str(row["customer_name"]),
                                        email=email,
                                        city=str(row.get("city", "")) or None,
                                        segment=str(row.get("customer_segment", "Regular")))
                    db.session.add(customer)
                    db.session.flush()
                sku = str(row["product_sku"]).strip()
                product = Product.query.filter_by(sku=sku).first()
                if not product:
                    cat_name = str(row.get("category", "Imported"))
                    category = Category.query.filter_by(name=cat_name).first()
                    if not category:
                        category = Category(name=cat_name)
                        db.session.add(category)
                        db.session.flush()
                    product = Product(sku=sku, name=str(row.get("product_name", sku)),
                                      category_id=category.id, unit_price=price,
                                      unit_cost=Decimal("0"),
                                      reorder_level=5)
                    db.session.add(product)
                    db.session.flush()
                order_no = str(row["order_number"]).strip()
                order = Order.query.filter_by(order_number=order_no).first()
                if not order:
                    order = Order(order_number=order_no, order_date=order_date,
                                  customer_id=customer.id, store_id=store.id,
                                  status=str(row.get("status", "Completed")))
                    db.session.add(order)
                    db.session.flush()
                db.session.add(OrderItem(order_id=order.id, product_id=product.id,
                                         quantity=qty, unit_price=price,
                                         unit_cost=product.unit_cost,
                                         discount_percent=discount))
                inv = Inventory.query.filter_by(product_id=product.id, store_id=store.id).first()
                if not inv:
                    inv = Inventory(product_id=product.id, store_id=store.id, quantity=0)
                    db.session.add(inv)
                inv.quantity -= qty
                accepted += 1
            except Exception as exc:
                db.session.rollback()
                rejected += 1
                errors.append(f"Row {idx + 2}: {exc}")
        batch = ImportBatch(filename=uploaded.filename, status="Completed" if rejected == 0 else "Completed with errors",
                            total_rows=len(df), accepted_rows=accepted, rejected_rows=rejected,
                            message="\n".join(errors[:30]))
        db.session.add(batch)
        db.session.commit()
        flash(f"Import finished: {accepted} accepted, {rejected} rejected.", "success")
    except Exception as exc:
        db.session.rollback()
        flash(f"Import failed: {exc}", "danger")
    finally:
        try:
            os.remove(path)
        except OSError:
            pass
    return redirect(url_for("main.sales"))

@main.route("/api/dashboard")
def api_dashboard():
    m = dashboard_metrics()
    return jsonify({
        "revenue": float(m["revenue"]), "profit": float(m["profit"]),
        "profit_margin": float(m["margin"]), "orders": m["orders"],
        "average_order_value": float(m["aov"]),
        "repeat_customer_rate": float(m["repeat_rate"])
    })
