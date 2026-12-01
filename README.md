<div align="center">

# 📊 Retail Sales & Business Intelligence System

**A local, end-to-end BI platform for retail: import sales data, track inventory, and turn raw numbers into actionable insight.**

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-000000?logo=flask&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.x-4479A1?logo=mysql&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Processing-150458?logo=pandas&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-Visualizations-FF6384?logo=chartdotjs&logoColor=white)
![Status](https://img.shields.io/badge/Status-Learning%20MVP-orange)

[Features](#-features) · [Quick Start](#-quick-start) · [CSV Import](#-csv-import-format) · [Metrics](#-business-metric-definitions) · [Troubleshooting](#-troubleshooting) · [Roadmap](#-roadmap)

</div>

---

## 📖 Overview

This project helps a retail business answer the questions that matter: *What is selling? What is profitable? What is about to run out? Who keeps coming back?*

It combines a **Flask** backend, a **MySQL** database, **Pandas** for data cleaning and analytics, and **Chart.js** for interactive charts, all running locally with no cloud services required.

> **Note:** This is a standalone project. It does **not** read, overwrite, or modify your older `Retail_Sales_Analytics` project, so you can keep that one unchanged.

## ✨ Features

The application is organized into four main pages:

| Page | What it does |
|---|---|
| 🏠 **Dashboard** | High-level KPIs and trend charts at a glance |
| 🧾 **Sales & Customers** | Record and browse sales, manage customers, and import sales from CSV |
| 📦 **Products & Inventory** | Manage products, adjust stock, and monitor low-stock items |
| 📈 **Analytics & Reports** | Deeper analysis of sales performance and business metrics |

**Highlights**

- 📥 **CSV import** with row-level validation and a rejected-rows report
- 🧹 **Automatic creation** of missing customers, products, and stores during import
- 📉 **Inventory tracking** that decreases stock as imported sales are recorded
- 🚨 **Low-stock detection** based on each product's reorder level
- 🧮 **Core KPIs**: revenue, profit, margin, average order value, repeat-customer rate, and monthly growth
- 🌱 **Demo data** is loaded automatically on first launch so you can explore immediately

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Flask (Python) |
| Database | MySQL |
| Data processing | Pandas |
| Frontend charts | Chart.js |
| Tooling | VS Code, MySQL Workbench |

## ✅ Requirements

- **Python 3.12 or 3.13** recommended (other versions may work if all packages install)
- **MySQL Server** and **MySQL Workbench**
- **VS Code** (or any editor you prefer)

## 🚀 Quick Start

### 1. Create the MySQL database

Open MySQL Workbench and run:

```sql
CREATE DATABASE retail_bi
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

### 2. Open the project folder

Open the extracted `Retail_BI_New_Project` folder in VS Code.

### 3. Create and activate a virtual environment

**Windows (PowerShell)**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

<details>
<summary>PowerShell blocks activation?</summary>

Either allow scripts for your user account:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Or skip activation entirely and call the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

</details>

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 5. Configure database access

Copy the example environment file:

**Windows (PowerShell)**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux**

```bash
cp .env.example .env
```

Open `.env` and replace `YOUR_MYSQL_PASSWORD` with your MySQL root password.

> ⚠️ **Never share `.env` or commit it to GitHub.** It contains your database credentials.

### 6. Start the application

```bash
python run.py
```

On first launch, the app **creates the tables** and **inserts a small demo dataset** if the database is empty.

Then open 👉 **http://127.0.0.1:5000**

> 🔓 No login is required in this starter version. Authentication and role-based permissions are planned for a later phase.

## 📥 CSV Import Format

The **Sales & Customers** page accepts a CSV file. Each row represents **one product line** in an order, and rows that share an `order_number` belong to the same order.

**Required columns**

| Column | Description |
|---|---|
| `order_date` | Date of the order |
| `order_number` | Order identifier (groups lines into one order) |
| `customer_name` | Customer's full name |
| `customer_email` | Customer's email address |
| `product_sku` | Product SKU |
| `quantity` | Units sold |
| `unit_price` | Price per unit |
| `discount_percent` | Discount applied to the line (percentage) |
| `store_name` | Store where the sale occurred |

**Optional columns:** `region`, `employee_name`, `status`

**Example**

```csv
order_date,order_number,customer_name,customer_email,product_sku,quantity,unit_price,discount_percent,store_name
2025-03-14,ORD-1001,Asha Patil,asha@example.com,SKU-1001,2,499.00,10,Pune Central
2025-03-14,ORD-1001,Asha Patil,asha@example.com,SKU-1020,1,150.00,0,Pune Central
```

**What the importer does**

1. ✔️ Validates every row and reports **rejected rows** with reasons
2. ➕ Creates missing customers, products, and stores where reasonable
3. 📉 Reduces inventory by the imported quantities

## 🧮 Business Metric Definitions

| Metric | Definition |
|---|---|
| **Revenue** | Sum of line totals after discounts, excluding cancelled orders |
| **Profit** | Revenue minus product cost for the quantities sold |
| **Profit margin** | `profit ÷ revenue × 100` |
| **Average order value (AOV)** | `revenue ÷ distinct completed orders` |
| **Repeat-customer rate** | Customers with ≥ 2 completed orders ÷ customers with ≥ 1 completed order × 100 |
| **Monthly growth** | Percentage change in revenue versus the previous month |
| **Low stock** | Inventory quantity ≤ the product's reorder level |

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| `Access denied for user 'root'` | Check the password in `.env` and make sure there are no extra spaces or quotes |
| `Unknown database 'retail_bi'` | Run the `CREATE DATABASE` statement from step 1 in MySQL Workbench |
| `Can't connect to MySQL server` | Confirm the MySQL service is running and the host/port in `.env` are correct |
| `ModuleNotFoundError` | Activate the virtual environment, then rerun `python -m pip install -r requirements.txt` |
| Port 5000 already in use | Stop the other process using it, or change the port in `run.py` |
| Package install fails | Try Python 3.12 or 3.13, and upgrade pip first |

## ⚠️ Current Scope & Limitations

This is a **functional learning MVP**, not a production ERP. It includes basic CRUD for products, customers, and sales, inventory adjustments, CSV import, and analytics.

Before any production deployment, add:

- Authentication and role-based access control
- Audit logs
- Database migrations
- A full returns workflow
- Stronger validation and automated tests

## 🗺️ Roadmap

- [ ] Authentication and role-based permissions
- [ ] Database migrations (Alembic or Flask-Migrate)
- [ ] Advanced returns workflow
- [ ] Audit logging
- [ ] Automated test suite
- [ ] Exportable reports (CSV / Excel / PDF)
- [ ] Customer segmentation and forecasting

## 📸 Screenshots

### Dashboard
![Dashboard](docs/dashboard.png)

### Sales & Customers
![Sales & Customers](docs/sales-customers.png)

### Products & Inventory
![Products & Inventory](docs/products-inventory.png)

### Analytics & Reports
![Analytics & Reports](docs/analytics-reports.png)

---

<div align="center">

Built as a hands-on project for learning data engineering and business intelligence.

</div>
