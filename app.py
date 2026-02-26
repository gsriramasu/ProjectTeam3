from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')

# Database configuration
DATABASE = 'hot_stuff.db'


def get_db_connection():
    """Create and return a database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/form', methods=['GET', 'POST'])
def form():
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name')
        email = request.form.get('email')
        rating = request.form.get('rating')
        likes = request.form.getlist('likes')
        comments = request.form.get('comments')

        # Validate required fields
        if not name or not email or not rating:
            flash('Please fill in all required fields!', 'error')
            return redirect(url_for('form'))

        # Join likes list into a comma-separated string
        likes_str = ', '.join(likes) if likes else 'None'

        # Insert into database
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO feedback (name, email, rating, likes, comments)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, email, rating, likes_str, comments))
        conn.commit()
        conn.close()

        flash('Thank you for your feedback!', 'success')
        return redirect(url_for('form'))

    return render_template('form.html')


@app.route('/products', methods=['GET', 'POST'])
def products():
    conn = get_db_connection()

    # Handle search
    search_query = request.args.get('search', '')

    if search_query:
        # Search in product name and description
        products_list = conn.execute('''
            SELECT * FROM products 
            WHERE product_name LIKE ? OR product_description LIKE ?
            ORDER BY product_name
        ''', (f'%{search_query}%', f'%{search_query}%')).fetchall()
    else:
        # Show all products if no search query
        products_list = conn.execute('SELECT * FROM products ORDER BY product_name').fetchall()

    conn.close()

    return render_template('products.html', products=products_list, search_query=search_query)


@app.route('/feedback')
def feedback():
    """Display all submitted feedback"""
    conn = get_db_connection()
    feedback_list = conn.execute('SELECT * FROM feedback ORDER BY submission_date DESC').fetchall()
    conn.close()

    return render_template('feedback.html', feedback_list=feedback_list)


@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')


if __name__ == '__main__':
    app.run(debug=True)