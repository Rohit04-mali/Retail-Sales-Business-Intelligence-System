from datetime import date, timedelta
from decimal import Decimal
from app import db
from app.models import Category, Store, Customer, Employee, Product, Inventory, Order, OrderItem

def seed_demo_data():
    if Category.query.first():
        return

    categories = {}
    for name in ["Electronics", "Furniture", "Clothing", "Grocery"]:
        obj = Category(name=name)
        db.session.add(obj)
        categories[name] = obj
    db.session.flush()

    store = Store(name="Central Store", city="Pune", region="West")
    db.session.add(store)
    db.session.flush()

    employee = Employee(name="Demo Employee", store_id=store.id)
    customers = [
        Customer(name="Aarav Sharma", email="aarav@example.test", city="Pune", segment="Regular"),
        Customer(name="Meera Patil", email="meera@example.test", city="Mumbai", segment="Premium"),
        Customer(name="Kabir Joshi", email="kabir@example.test", city="Nashik", segment="Regular"),
    ]
    db.session.add(employee)
    db.session.add_all(customers)
    db.session.flush()

    product_specs = [
        ("ELEC-001", "Wireless Mouse", "Electronics", Decimal("799"), Decimal("420"), 8, 30),
        ("FURN-001", "Office Chair", "Furniture", Decimal("5499"), Decimal("3600"), 5, 12),
        ("CLTH-001", "Cotton Shirt", "Clothing", Decimal("999"), Decimal("520"), 10, 4),
        ("GROC-001", "Coffee Pack", "Grocery", Decimal("350"), Decimal("210"), 12, 18),
    ]
    products = []
    for sku, name, cat, price, cost, reorder, stock in product_specs:
        p = Product(sku=sku, name=name, category=categories[cat],
                    unit_price=price, unit_cost=cost, reorder_level=reorder)
        db.session.add(p)
        products.append((p, stock))
    db.session.flush()

    for p, stock in products:
        db.session.add(Inventory(product_id=p.id, store_id=store.id, quantity=stock))

    today = date.today()
    for i in range(12):
        customer = customers[i % len(customers)]
        product, _ = products[i % len(products)]
        order = Order(
            order_number=f"DEMO-{i+1:04d}",
            order_date=today - timedelta(days=i * 9),
            customer_id=customer.id,
            store_id=store.id,
            employee_id=employee.id,
            status="Completed"
        )
        db.session.add(order)
        db.session.flush()
        qty = (i % 3) + 1
        db.session.add(OrderItem(
            order_id=order.id, product_id=product.id, quantity=qty,
            unit_price=product.unit_price, unit_cost=product.unit_cost,
            discount_percent=Decimal("5.00") if i % 4 == 0 else Decimal("0.00")
        ))
    db.session.commit()
