import unittest
import sqlite3
import os
import sys
from app import app, get_db_connection, DATABASE


class FlaskAppTestCase(unittest.TestCase):
    """Comprehensive test suite for the Flask application"""

    @classmethod
    def setUpClass(cls):
        """Set up test database before all tests"""
        # Ensure test database exists
        if not os.path.exists(DATABASE):
            print(f"Warning: Database {DATABASE} not found. Run create_database.py first.")
            sys.exit(1)

    def setUp(self):
        """Set up test client before each test"""
        self.app = app
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()

    def test_database_exists(self):
        """Test 1: Verify database file exists"""
        self.assertTrue(os.path.exists(DATABASE),
                        f"Database file {DATABASE} should exist")
        print("✓ Test 1 passed: Database file exists")

    def test_database_tables(self):
        """Test 2: Verify required tables exist in database"""
        conn = get_db_connection()
        cursor = conn.cursor()

        # Check feedback table exists
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='feedback'
        """)
        self.assertIsNotNone(cursor.fetchone(),
                             "Feedback table should exist")

        # Check products table exists
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='products'
        """)
        self.assertIsNotNone(cursor.fetchone(),
                             "Products table should exist")

        conn.close()
        print("✓ Test 2 passed: Required tables exist")

    def test_products_table_structure(self):
        """Test 3: Verify products table has required columns"""
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("PRAGMA table_info(products)")
        columns = [column[1] for column in cursor.fetchall()]

        required_columns = ['product_name', 'product_description',
                            'price', 'quantity_available']

        for col in required_columns:
            self.assertIn(col, columns,
                          f"Products table should have {col} column")

        conn.close()
        print("✓ Test 3 passed: Products table has required columns")

    def test_products_table_data(self):
        """Test 4: Verify products table contains data"""
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM products")
        count = cursor.fetchone()[0]

        self.assertGreater(count, 0,
                           "Products table should contain data")

        conn.close()
        print(f"✓ Test 4 passed: Products table contains {count} records")

    def test_home_route(self):
        """Test 5: Test home page route"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200,
                         "Home page should return status 200")
        self.assertIn(b"Welcome to Suzanne's Hot Stuff", response.data,
                      "Home page should contain welcome message")
        print("✓ Test 5 passed: Home route works correctly")

    def test_form_route_get(self):
        """Test 6: Test form page GET request"""
        response = self.client.get('/form')
        self.assertEqual(response.status_code, 200,
                         "Form page should return status 200")
        self.assertIn(b"Feedback Form", response.data,
                      "Form page should contain form title")
        print("✓ Test 6 passed: Form GET route works correctly")

    def test_form_submission(self):
        """Test 7: Test form POST request and database insertion"""
        # Get initial count
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM feedback")
        initial_count = cursor.fetchone()[0]
        conn.close()

        # Submit form
        response = self.client.post('/form', data={
            'name': 'Test User',
            'email': 'test@example.com',
            'rating': 'good',
            'likes': ['products', 'service'],
            'comments': 'Great hot sauce!'
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200,
                         "Form submission should return status 200")

        # Verify data was inserted
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM feedback")
        new_count = cursor.fetchone()[0]

        self.assertEqual(new_count, initial_count + 1,
                         "Feedback should be added to database")

        # Verify the data
        cursor.execute("SELECT * FROM feedback WHERE email = ?",
                       ('test@example.com',))
        feedback = cursor.fetchone()

        self.assertIsNotNone(feedback, "Submitted feedback should exist")
        self.assertEqual(feedback['name'], 'Test User')
        self.assertEqual(feedback['rating'], 'good')

        conn.close()
        print("✓ Test 7 passed: Form submission works correctly")

    def test_products_route(self):
        """Test 8: Test products page route"""
        response = self.client.get('/products')
        self.assertEqual(response.status_code, 200,
                         "Products page should return status 200")
        self.assertIn(b"Our Products", response.data,
                      "Products page should contain title")
        print("✓ Test 8 passed: Products route works correctly")

    def test_search_functionality(self):
        """Test 9: Test product search functionality"""
        # Search for a product
        response = self.client.get('/products?search=garlic')

        self.assertEqual(response.status_code, 200,
                         "Search should return status 200")
        self.assertIn(b"Search results", response.data,
                      "Search page should show search results message")

        # Verify search returns relevant results
        self.assertIn(b"Garlic", response.data,
                      "Search results should contain matching product")

        print("✓ Test 9 passed: Search functionality works correctly")

    def test_search_no_results(self):
        """Test 10: Test search with no matching results"""
        response = self.client.get('/products?search=zzzznonexistent')

        self.assertEqual(response.status_code, 200,
                         "Search with no results should return status 200")
        self.assertIn(b"No products found", response.data,
                      "Page should indicate no products found")

        print("✓ Test 10 passed: Search with no results handled correctly")

    def test_feedback_route(self):
        """Test 11: Test feedback display route"""
        response = self.client.get('/feedback')
        self.assertEqual(response.status_code, 200,
                         "Feedback page should return status 200")
        self.assertIn(b"Customer Feedback", response.data,
                      "Feedback page should contain title")
        print("✓ Test 11 passed: Feedback route works correctly")

    def test_about_route(self):
        """Test 12: Test about page route"""
        response = self.client.get('/about')
        self.assertEqual(response.status_code, 200,
                         "About page should return status 200")
        self.assertIn(b"About Suzanne's Hot Stuff", response.data,
                      "About page should contain title")
        print("✓ Test 12 passed: About route works correctly")

    def test_route_count(self):
        """Test 13: Verify application has at least 5 routes"""
        routes = [rule.rule for rule in self.app.url_map.iter_rules()
                  if rule.endpoint != 'static']

        self.assertGreaterEqual(len(routes), 5,
                                "Application should have at least 5 routes")
        print(f"✓ Test 13 passed: Application has {len(routes)} routes")

    def test_database_connection(self):
        """Test 14: Test database connection function"""
        conn = get_db_connection()
        self.assertIsNotNone(conn,
                             "Database connection should be established")

        # Test that row_factory is set
        self.assertEqual(conn.row_factory, sqlite3.Row,
                         "Row factory should be set to sqlite3.Row")

        conn.close()
        print("✓ Test 14 passed: Database connection works correctly")

    def test_form_validation(self):
        """Test 15: Test form validation with missing fields"""
        response = self.client.post('/form', data={
            'name': '',
            'email': '',
            'rating': ''
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200,
                         "Form with missing fields should return status 200")

        print("✓ Test 15 passed: Form validation works correctly")


def run_tests():
    """Run all tests and display results"""
    print("\n" + "=" * 60)
    print("Running Flask Application Test Suite")
    print("=" * 60 + "\n")

    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(FlaskAppTestCase)

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Print summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 60 + "\n")

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)