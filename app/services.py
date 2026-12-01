from decimal import Decimal
from sqlalchemy import func
from app import db
from app.models import Order, OrderItem, Product, Inventory, Store, Category

def line_revenue(item):
    gross = Decimal(item.quantity) * Decimal(item.unit_price)
    discount = gross * (Decimal(item.discount_percent) / Decimal("100"))
    return gross - discount

def dashboard_metrics():
    orders = Order.query.filter(Order.status == "Completed").all()
    revenue = Decimal("0")
    profit = Decimal("0")
    order_ids = set()
    customer_orders = {}
    for order in orders:
        order_ids.add(order.id)
        customer_orders[order.customer_id] = customer_orders.get(order.customer_id, 0) + 1
        for item in order.items:
            net = line_revenue(item)
            revenue += net
            profit += net - (Decimal(item.quantity) * Decimal(item.unit_cost))
    repeat = sum(1 for count in customer_orders.values() if count >= 2)
    repeat_rate = (repeat / len(customer_orders) * 100) if customer_orders else 0
    margin = (profit / revenue * 100) if revenue else 0
    aov = revenue / len(order_ids) if order_ids else Decimal("0")
    return {
        "revenue": revenue, "profit": profit, "margin": margin,
        "orders": len(order_ids), "aov": aov,
        "repeat_rate": repeat_rate
    }

def category_sales():
    rows = db.session.query(Category.name, func.sum(
        OrderItem.quantity * OrderItem.unit_price *
        (1 - OrderItem.discount_percent / 100)
    )).join(Product, Product.category_id == Category.id)\
     .join(OrderItem, OrderItem.product_id == Product.id)\
     .join(Order, Order.id == OrderItem.order_id)\
     .filter(Order.status == "Completed").group_by(Category.name).all()
    return [{"label": r[0], "value": float(r[1] or 0)} for r in rows]

def region_sales():
    rows = db.session.query(Store.region, func.sum(
        OrderItem.quantity * OrderItem.unit_price *
        (1 - OrderItem.discount_percent / 100)
    )).join(Order, Order.store_id == Store.id)\
     .join(OrderItem, OrderItem.order_id == Order.id)\
     .filter(Order.status == "Completed").group_by(Store.region).all()
    return [{"label": r[0], "value": float(r[1] or 0)} for r in rows]

def low_stock_items():
    return Inventory.query.join(Product).filter(
        Inventory.quantity <= Product.reorder_level
    ).all()
