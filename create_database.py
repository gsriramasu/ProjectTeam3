import sqlite3
import os


def create_database():
    """Create the SQLite database and tables for the application"""

    # Remove existing database if it exists (for fresh start)
    if os.path.exists('hot_stuff.db'):
        os.remove('hot_stuff.db')

    # Connect to database (creates if doesn't exist)
    conn = sqlite3.connect('hot_stuff.db')
    cursor = conn.cursor()

    # Create feedback table to store user form submissions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            rating TEXT NOT NULL,
            likes TEXT,
            comments TEXT,
            submission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create products table with business product/service data
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            product_description TEXT NOT NULL,
            price REAL NOT NULL,
            quantity_available INTEGER NOT NULL
        )
    ''')

    # Insert sample product data
    sample_products = [
        ("Suzanne's Hot Stuff Garlic", "Fiery garlic-infused hot sauce with a kick", 8.99, 50),
        ("Tobasco Original", "Classic cayenne pepper hot sauce", 4.99, 100),
        ("Cholula Original", "Authentic Mexican hot sauce with piquin and arbol peppers", 5.49, 75),
        ("Habanero Inferno", "Extreme heat habanero pepper sauce", 9.99, 30),
        ("Jalapeño Verde", "Mild green jalapeño sauce perfect for tacos", 6.99, 60),
        ("Ghost Pepper Extreme", "One of the hottest sauces available", 12.99, 20),
        ("Chipotle Smoky", "Smoky chipotle peppers in adobo sauce", 7.49, 45),
        ("Sriracha Classic", "Sweet and spicy Thai-style sauce", 5.99, 80)
    ]

    cursor.executemany('''
        INSERT INTO products (product_name, product_description, price, quantity_available)
        VALUES (?, ?, ?, ?)
    ''', sample_products)

    # Commit changes and close connection
    conn.commit()
    conn.close()

    print("Database 'hot_stuff.db' created successfully!")
    print(f"Created tables: feedback, products")
    print(f"Inserted {len(sample_products)} sample products")


if __name__ == '__main__':
    create_database()