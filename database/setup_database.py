import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).parent / "sales_agent.db"


def create_database() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.executescript(
        """
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            segment TEXT NOT NULL,
            country TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            unit_price REAL NOT NULL
        );

        CREATE TABLE salespeople (
            salesperson_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            region TEXT NOT NULL
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            salesperson_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
            FOREIGN KEY (salesperson_id) REFERENCES salespeople(salesperson_id)
        );

        CREATE TABLE order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        );
        """
    )

    customers = [
        (1, "Nordic Retail ApS", "Business", "Denmark", "2023-01-10"),
        (2, "Green Office A/S", "Business", "Denmark", "2023-03-22"),
        (3, "StudentTech", "Education", "Denmark", "2023-05-18"),
        (4, "Home Buyer One", "Consumer", "Sweden", "2023-08-02"),
        (5, "Copenhagen Labs", "Business", "Denmark", "2024-01-15"),
        (6, "Aarhus Design", "Consumer", "Denmark", "2024-02-20"),
        (7, "Oslo Startup", "Business", "Norway", "2024-04-09"),
        (8, "Tiny Desk Co", "Business", "Denmark", "2024-06-01"),
    ]

    products = [
        (1, "Laptop Pro 14", "Laptop", 1200.00),
        (2, "Laptop Air 13", "Laptop", 850.00),
        (3, "Office Monitor 27", "Monitor", 300.00),
        (4, "Mechanical Keyboard", "Accessory", 120.00),
        (5, "Wireless Mouse", "Accessory", 60.00),
        (6, "USB-C Dock", "Accessory", 180.00),
        (7, "Noise Cancelling Headset", "Accessory", 220.00),
        (8, "Mini Projector", "Presentation", 500.00),
    ]

    salespeople = [
        (1, "Anna Jensen", "Denmark"),
        (2, "Lars Nielsen", "Denmark"),
        (3, "Sofia Berg", "Nordics"),
    ]

    orders = [
        (1, 1, 1, "2024-01-12", "completed"),
        (2, 2, 1, "2024-02-03", "completed"),
        (3, 3, 2, "2024-02-20", "completed"),
        (4, 4, 3, "2024-03-15", "cancelled"),
        (5, 5, 2, "2024-04-08", "completed"),
        (6, 6, 1, "2024-05-21", "completed"),
        (7, 7, 3, "2024-06-12", "completed"),
        (8, 8, 2, "2024-07-01", "completed"),
        (9, 1, 1, "2024-08-19", "completed"),
        (10, 2, 3, "2024-09-10", "cancelled"),
        (11, 5, 2, "2024-10-05", "completed"),
        (12, 6, 1, "2024-11-17", "completed"),
        (13, 7, 3, "2024-12-02", "completed"),
        (14, 3, 2, "2025-01-11", "completed"),
        (15, 8, 1, "2025-02-14", "completed"),
    ]

    order_items = [
        (1, 1, 1, 2, 1200.00),
        (2, 1, 6, 2, 180.00),
        (3, 2, 3, 5, 300.00),
        (4, 2, 4, 5, 120.00),
        (5, 3, 2, 3, 850.00),
        (6, 3, 5, 3, 60.00),
        (7, 4, 8, 1, 500.00),
        (8, 5, 1, 4, 1200.00),
        (9, 5, 7, 4, 220.00),
        (10, 6, 4, 2, 120.00),
        (11, 6, 5, 2, 60.00),
        (12, 7, 2, 5, 850.00),
        (13, 7, 6, 5, 180.00),
        (14, 8, 3, 2, 300.00),
        (15, 8, 7, 2, 220.00),
        (16, 9, 1, 1, 1200.00),
        (17, 9, 3, 2, 300.00),
        (18, 10, 2, 2, 850.00),
        (19, 11, 8, 3, 500.00),
        (20, 11, 6, 3, 180.00),
        (21, 12, 2, 1, 850.00),
        (22, 12, 5, 4, 60.00),
        (23, 13, 1, 3, 1200.00),
        (24, 13, 7, 3, 220.00),
        (25, 14, 3, 4, 300.00),
        (26, 14, 4, 4, 120.00),
        (27, 15, 6, 2, 180.00),
        (28, 15, 5, 2, 60.00),
    ]

    cursor.executemany(
        "INSERT INTO customers VALUES (?, ?, ?, ?, ?);",
        customers,
    )

    cursor.executemany(
        "INSERT INTO products VALUES (?, ?, ?, ?);",
        products,
    )

    cursor.executemany(
        "INSERT INTO salespeople VALUES (?, ?, ?);",
        salespeople,
    )

    cursor.executemany(
        "INSERT INTO orders VALUES (?, ?, ?, ?, ?);",
        orders,
    )

    cursor.executemany(
        "INSERT INTO order_items VALUES (?, ?, ?, ?, ?);",
        order_items,
    )

    connection.commit()
    connection.close()

    print(f"Database created at: {DB_PATH}")


if __name__ == "__main__":
    create_database()