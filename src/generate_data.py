import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

def generate_customers(conn, num_customers=10000):
    cursor = conn.cursor()
    
    segments = ['Enterprise', 'SMB', 'Individual']
    statuses = ['Active', 'Churned']
    countries = ['United States', 'United Kingdom', 'Canada', 'Germany', 'France', 
                 'Australia', 'Japan', 'India', 'Brazil', 'Mexico']
    cities = {
        'United States': ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix'],
        'United Kingdom': ['London', 'Manchester', 'Birmingham', 'Leeds', 'Glasgow'],
        'Canada': ['Toronto', 'Vancouver', 'Montreal', 'Calgary', 'Ottawa'],
        'Germany': ['Berlin', 'Munich', 'Hamburg', 'Frankfurt', 'Cologne'],
        'France': ['Paris', 'Lyon', 'Marseille', 'Toulouse', 'Nice'],
        'Australia': ['Sydney', 'Melbourne', 'Brisbane', 'Perth', 'Adelaide'],
        'Japan': ['Tokyo', 'Osaka', 'Nagoya', 'Sapporo', 'Fukuoka'],
        'India': ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai'],
        'Brazil': ['Sao Paulo', 'Rio de Janeiro', 'Brasilia', 'Salvador', 'Fortaleza'],
        'Mexico': ['Mexico City', 'Guadalajara', 'Monterrey', 'Puebla', 'Tijuana']
    }
    
    first_names = ['James', 'Mary', 'John', 'Patricia', 'Robert', 'Jennifer', 'Michael', 
                   'Linda', 'William', 'Elizabeth', 'David', 'Barbara', 'Richard', 'Susan',
                   'Joseph', 'Jessica', 'Thomas', 'Sarah', 'Charles', 'Karen']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller',
                  'Davis', 'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Gonzalez',
                  'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin']
    
    customers = []
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2024, 12, 31)
    
    for i in range(1, num_customers + 1):
        first = random.choice(first_names)
        last = random.choice(last_names)
        name = f"{first} {last}"
        email = f"{first.lower()}.{last.lower()}{i}@email.com"
        segment = random.choices(segments, weights=[0.1, 0.3, 0.6])[0]
        signup_date = start_date + timedelta(days=random.randint(0, (end_date - start_date).days))
        country = random.choice(countries)
        city = random.choice(cities[country])
        status = random.choices(statuses, weights=[0.85, 0.15])[0]
        
        if segment == 'Enterprise':
            ltv = random.uniform(50000, 500000)
        elif segment == 'SMB':
            ltv = random.uniform(5000, 50000)
        else:
            ltv = random.uniform(100, 5000)
        
        customers.append((i, name, email, segment, signup_date.strftime('%Y-%m-%d'), 
                         country, city, status, round(ltv, 2)))
    
    cursor.executemany('''
        INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', customers)
    
    conn.commit()
    print(f"generated {num_customers} customers")

def generate_products(conn, num_products=500):
    cursor = conn.cursor()
    
    categories = {
        'Electronics': ['Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Smartwatch', 'Camera'],
        'Clothing': ['T-Shirt', 'Jeans', 'Dress', 'Jacket', 'Shoes', 'Hat'],
        'Home': ['Chair', 'Desk', 'Lamp', 'Rug', 'Bookshelf', 'Mirror'],
        'Sports': ['Yoga Mat', 'Dumbbell Set', 'Running Shoes', 'Bicycle', 'Tennis Racket'],
        'Books': ['Fiction Novel', 'Cookbook', 'Biography', 'Self-Help Book', 'Textbook']
    }
    
    suppliers = ['GlobalTech Inc', 'Fashion Wholesale', 'HomeGoods Supply', 
                 'Sports Equipment Co', 'Book Distributors Ltd', 'TechVendor Corp']
    
    products = []
    product_id = 1
    
    for category, product_types in categories.items():
        for _ in range(num_products // 5):
            product_type = random.choice(product_types)
            brand = random.choice(['Premium', 'Standard', 'Budget', 'Luxury', 'Pro'])
            name = f"{brand} {product_type}"
            
            if category == 'Electronics':
                price = random.uniform(50, 2000)
                cost = price * random.uniform(0.4, 0.7)
            elif category == 'Clothing':
                price = random.uniform(20, 200)
                cost = price * random.uniform(0.3, 0.6)
            elif category == 'Home':
                price = random.uniform(30, 500)
                cost = price * random.uniform(0.4, 0.65)
            elif category == 'Sports':
                price = random.uniform(15, 800)
                cost = price * random.uniform(0.35, 0.65)
            else:
                price = random.uniform(10, 60)
                cost = price * random.uniform(0.5, 0.75)
            
            stock = random.randint(0, 1000)
            supplier = random.choice(suppliers)
            
            products.append((product_id, name, category, round(price, 2), 
                           round(cost, 2), stock, supplier))
            product_id += 1
    
    cursor.executemany('''
        INSERT INTO products VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', products)
    
    conn.commit()
    print(f"generated {len(products)} products")

def generate_orders(conn, num_orders=50000):
    cursor = conn.cursor()
    
    cursor.execute('SELECT customer_id, status, signup_date FROM customers')
    customers = cursor.fetchall()
    
    cursor.execute('SELECT product_id, price FROM products')
    products = cursor.fetchall()
    
    statuses = ['Completed', 'Pending', 'Cancelled', 'Refunded']
    payment_methods = ['Credit Card', 'PayPal', 'Bank Transfer', 'Crypto']
    countries = ['United States', 'United Kingdom', 'Canada', 'Germany', 'France', 
                 'Australia', 'Japan', 'India', 'Brazil', 'Mexico']
    
    orders = []
    order_items = []
    item_id = 1
    
    start_date = datetime(2022, 1, 1)
    end_date = datetime(2025, 3, 31)
    
    for order_id in range(1, num_orders + 1):
        customer_id, customer_status, signup_date_str = random.choice(customers)
        signup_date = datetime.strptime(signup_date_str, '%Y-%m-%d')
        
        order_date = signup_date + timedelta(days=random.randint(1, 
                                            min(365, (end_date - signup_date).days)))
        
        if customer_status == 'Churned':
            status = random.choices(statuses, weights=[0.5, 0.1, 0.3, 0.1])[0]
        else:
            status = random.choices(statuses, weights=[0.8, 0.1, 0.05, 0.05])[0]
        
        payment_method = random.choices(payment_methods, weights=[0.6, 0.25, 0.1, 0.05])[0]
        shipping_country = random.choice(countries)
        
        num_items = random.choices([1, 2, 3, 4, 5], weights=[0.4, 0.3, 0.2, 0.07, 0.03])[0]
        total_amount = 0
        
        for _ in range(num_items):
            product_id, price = random.choice(products)
            quantity = random.choices([1, 2, 3], weights=[0.7, 0.2, 0.1])[0]
            discount = random.choices([0, 0.1, 0.15, 0.2], weights=[0.7, 0.15, 0.1, 0.05])[0]
            
            item_total = price * quantity * (1 - discount)
            total_amount += item_total
            
            order_items.append((item_id, order_id, product_id, quantity, 
                              round(price, 2), discount))
            item_id += 1
        
        orders.append((order_id, customer_id, order_date.strftime('%Y-%m-%d'),
                      round(total_amount, 2), status, payment_method, shipping_country))
    
    cursor.executemany('''
        INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', orders)
    
    cursor.executemany('''
        INSERT INTO order_items VALUES (?, ?, ?, ?, ?, ?)
    ''', order_items)
    
    conn.commit()
    print(f"generated {num_orders} orders with {len(order_items)} order items")

def generate_all_data():
    db_path = Path(__file__).parent.parent / 'data' / 'cloudcart.db'
    
    if not db_path.exists():
        print("database not found, run create_database.py first")
        return
    
    conn = sqlite3.connect(db_path)
    
    print("generating sample data...")
    generate_customers(conn, 10000)
    generate_products(conn, 500)
    generate_orders(conn, 50000)
    
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM customers')
    print(f"total customers: {cursor.fetchone()[0]}")
    cursor.execute('SELECT COUNT(*) FROM products')
    print(f"total products: {cursor.fetchone()[0]}")
    cursor.execute('SELECT COUNT(*) FROM orders')
    print(f"total orders: {cursor.fetchone()[0]}")
    cursor.execute('SELECT COUNT(*) FROM order_items')
    print(f"total order items: {cursor.fetchone()[0]}")
    
    conn.close()
    print(f"data generation complete")

if __name__ == '__main__':
    generate_all_data()
