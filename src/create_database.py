import sqlite3
from pathlib import Path

def create_database():
    db_path = Path(__file__).parent.parent / 'data' / 'cloudcart.db'
    db_path.parent.mkdir(exist_ok=True)
    
    if db_path.exists():
        db_path.unlink()
        print(f"removed existing database at {db_path}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            customer_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            segment TEXT CHECK(segment IN ('Enterprise', 'SMB', 'Individual')),
            signup_date DATE NOT NULL,
            country TEXT NOT NULL,
            city TEXT NOT NULL,
            status TEXT CHECK(status IN ('Active', 'Churned')),
            lifetime_value REAL DEFAULT 0
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL CHECK(price >= 0),
            cost REAL NOT NULL CHECK(cost >= 0),
            stock_quantity INTEGER DEFAULT 0,
            supplier TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date DATE NOT NULL,
            total_amount REAL NOT NULL CHECK(total_amount >= 0),
            status TEXT CHECK(status IN ('Completed', 'Pending', 'Cancelled', 'Refunded')),
            payment_method TEXT CHECK(payment_method IN ('Credit Card', 'PayPal', 'Bank Transfer', 'Crypto')),
            shipping_country TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE order_items (
            item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            unit_price REAL NOT NULL CHECK(unit_price >= 0),
            discount REAL DEFAULT 0 CHECK(discount >= 0 AND discount <= 1),
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    ''')
    
    cursor.execute('CREATE INDEX idx_orders_date ON orders(order_date)')
    cursor.execute('CREATE INDEX idx_orders_customer ON orders(customer_id)')
    cursor.execute('CREATE INDEX idx_order_items_order ON order_items(order_id)')
    cursor.execute('CREATE INDEX idx_order_items_product ON order_items(product_id)')
    
    conn.commit()
    conn.close()
    
    print(f"database created successfully at {db_path}")
    print(f"tables created: customers, products, orders, order_items")
    return db_path

if __name__ == '__main__':
    create_database()
