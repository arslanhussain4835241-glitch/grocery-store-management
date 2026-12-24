# Grocery Store Management System

A beginner-friendly command-line Grocery Store Management System built with Python and **SQLite** (`sqlite3`) so inventory changes persist across runs.

## Features

- Display all products in a formatted table
- Add new products with price, unit, and quantity validation
- Remove products with confirmation
- Search products by name
- Update product prices
- Receive new stock
- Purchase multiple items with live stock updates and a formatted bill
- Persistent storage in a local `store.db` SQLite database (auto-created and seeded on first run)

## How to Run

No external packages required — uses only Python's standard library.

```bash
python grocery_store.py
```

On the first run, `store.db` is created in the same folder with 20 starter grocery items. Every price update, stock change, addition, removal, and purchase is saved automatically.

## Database Schema

Table: `products`

| Column | Type | Notes |
| --- | --- | --- |
| `name` | `TEXT PRIMARY KEY` | Product name (lowercase) |
| `price` | `INTEGER NOT NULL` | Price in Rs. |
| `quantity` | `REAL NOT NULL` | Available stock (whole units enforced for `dozen`, `packet`, `piece`, `bottle`) |
| `unit` | `TEXT NOT NULL` | Measurement unit (`kg`, `litre`, `packet`, `dozen`, `piece`, `bottle`) |
