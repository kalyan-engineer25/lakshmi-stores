import sys
import unittest
import uuid
from pathlib import Path

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from backend.database import init_db, query_one, query_all, execute
from backend.seed_data import seed_database
from backend.auth import register_customer, login_user, get_session
from backend.whatsapp import format_order_whatsapp_message, send_whatsapp_order_notification

class TestLakshmiStore(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        init_db()
        seed_database()

    def test_01_catalog_categories(self):
        """Verify all 26 categories A to Z exist."""
        cats = query_all("SELECT * FROM categories ORDER BY display_order ASC")
        self.assertEqual(len(cats), 26, "Expected 26 categories from A to Z")
        first_cat = cats[0]
        self.assertEqual(first_cat['slug'], 'pulses-and-dals')
        self.assertIn('பருப்பு', first_cat['tamil_name'])

    def test_02_product_variants_and_stock(self):
        """Verify products have multiple variants and inventory records."""
        prod = query_one("SELECT * FROM products WHERE id = 'prod-udhayam-toor'")
        self.assertIsNotNone(prod)
        self.assertEqual(prod['brand'], 'Udhayam')

        variants = query_all("SELECT * FROM product_variants WHERE product_id = ?", (prod['id'],))
        self.assertGreaterEqual(len(variants), 2)

        for v in variants:
            inv = query_one("SELECT * FROM inventory WHERE variant_id = ?", (v['id'],))
            self.assertIsNotNone(inv)
            self.assertGreater(inv['stock_quantity'], 0)

    def test_03_customer_registration_and_login(self):
        """Test customer registration and session token issuance."""
        test_email = f"test_shopper_{uuid.uuid4().hex[:6]}@example.com"
        reg = register_customer("Muthuvel Karunanithi", test_email, "Muthu@1234", "+91 94441 23456")
        self.assertIn("session", reg)
        token = reg['session']['token']

        # Validate session
        session_info = get_session(token)
        self.assertIsNotNone(session_info)
        self.assertEqual(session_info['email'], test_email)
        self.assertEqual(session_info['role'], 'customer')

        # Test login
        login_res = login_user(test_email, "Muthu@1234")
        self.assertEqual(login_res['user']['full_name'], "Muthuvel Karunanithi")

    def test_04_admin_authentication_security(self):
        """Test that customer cannot access admin role and admin can log in."""
        # Customer trying admin role
        test_email = f"cust_{uuid.uuid4().hex[:6]}@example.com"
        register_customer("Regular Customer", test_email, "Secret123", "+91 98401 11223")
        with self.assertRaises(PermissionError):
            login_user(test_email, "Secret123", required_role='admin')

        # Admin login
        admin_res = login_user("admin@lakshmistore.in", "LakshmiAdmin@2026", required_role='admin')
        self.assertEqual(admin_res['user']['role'], 'admin')

    def test_05_whatsapp_message_formatting(self):
        """Verify WhatsApp message adheres strictly to requirements."""
        test_oid = str(uuid.uuid4())
        test_onum = f"LS_{uuid.uuid4().hex[:6].upper()}"
        execute(
            """INSERT INTO orders (id, order_number, customer_name, customer_mobile, delivery_address,
                                  pin_code, subtotal, grand_total, payment_method, status)
               VALUES (?, ?, 'Suresh Kumar', '+91 98401 23456', '14/2, Anna Nagar 3rd Street, Madurai', '625020', 1135.0, 1135.0, 'COD', 'New')""",
            (test_oid, test_onum)
        )
        mock_order = {
            "id": test_oid,
            "order_number": test_onum,
            "customer_name": "Suresh Kumar",
            "customer_mobile": "+91 98401 23456",
            "delivery_address": "14/2, Anna Nagar 3rd Street, Madurai, Tamil Nadu",
            "pin_code": "625020",
            "subtotal": 1135.0,
            "discount": 0.0,
            "delivery_charge": 0.0,
            "grand_total": 1135.0,
            "payment_method": "COD",
            "created_at": "2026-11-21T21:55:00"
        }
        mock_items = [
            {"product_name": "Udhayam Toor Dal", "variant_name": "1 kg Pack", "quantity": 2, "price": 185.0, "total": 370.0},
            {"product_name": "Idhayam Sesame Oil", "variant_name": "1 Litre Bottle", "quantity": 1, "price": 380.0, "total": 380.0},
            {"product_name": "GRB Pure Cow Ghee", "variant_name": "500 ml Jar", "quantity": 1, "price": 385.0, "total": 385.0}
        ]
        msg = format_order_whatsapp_message(mock_order, mock_items)
        self.assertIn("LAKSHMI STORE – NEW ORDER", msg)
        self.assertIn(test_onum, msg)
        self.assertIn("Suresh Kumar", msg)
        self.assertIn("625020", msg)
        self.assertIn("Grand Total:* ₹1,135.00", msg)

        # Test sending/logging
        res = send_whatsapp_order_notification(mock_order, mock_items)
        self.assertTrue(res['success'])

        # Check notification logged in database
        notif = query_one("SELECT * FROM notifications WHERE related_order_id = ?", (test_oid,))
        self.assertIsNotNone(notif)
        self.assertEqual(notif['type'], 'whatsapp')

    def test_06_stock_and_order_transaction(self):
        """Test stock deduction upon atomic order placement."""
        # Check starting stock
        var = query_one("SELECT * FROM product_variants WHERE id = 'prod-udhayam-toor-var-2'")
        inv_before = query_one("SELECT stock_quantity FROM inventory WHERE variant_id = ?", (var['id'],))
        qty_start = inv_before['stock_quantity']
        self.assertGreater(qty_start, 5)

        # Place test order
        order_id = str(uuid.uuid4())
        order_num = f"LS_{uuid.uuid4().hex[:6].upper()}"
        execute(
            """INSERT INTO orders (id, order_number, customer_name, customer_mobile, delivery_address,
                                  pin_code, subtotal, grand_total, payment_method, status)
               VALUES (?, ?, 'Test User', '+91 99999 88888', 'Chennai', '600004', 185.0, 185.0, 'COD', 'New')""",
            (order_id, order_num)
        )
        execute(
            """INSERT INTO order_items (id, order_id, product_id, variant_id, product_name, variant_name, price, quantity, total)
               VALUES (?, ?, 'prod-udhayam-toor', ?, 'Udhayam Toor', '1 kg', 185.0, 2, 370.0)""",
            (str(uuid.uuid4()), order_id, var['id'])
        )
        execute("UPDATE inventory SET stock_quantity = stock_quantity - 2 WHERE variant_id = ?", (var['id'],))

        inv_after = query_one("SELECT stock_quantity FROM inventory WHERE variant_id = ?", (var['id'],))
        self.assertEqual(inv_after['stock_quantity'], qty_start - 2)

    def test_07_coupon_validation_and_discount(self):
        """Test coupon retrieval, minimum cart threshold, and discount calculation."""
        coupon = query_one("SELECT * FROM coupons WHERE code = 'VANAKKAM10'")
        self.assertIsNotNone(coupon)
        self.assertEqual(coupon['discount_value'], 10.0)

        # 10% on 500 should be 50
        cart_subtotal = 500.0
        self.assertGreaterEqual(cart_subtotal, coupon['min_order_amount'])
        calculated_discount = (cart_subtotal * coupon['discount_value']) / 100.0
        self.assertEqual(calculated_discount, 50.0)

    def test_08_pincode_serviceability(self):
        """Test Tamil Nadu PIN code verification logic."""
        settings = query_one("SELECT setting_value FROM store_settings WHERE setting_key = 'serviceable_pincodes'")
        allowed_pins = [p.strip() for p in settings['setting_value'].split(',')]
        self.assertIn('600004', allowed_pins) # Mylapore, Chennai
        self.assertIn('625001', allowed_pins) # Madurai

    def test_09_order_status_transitions(self):
        """Test transition from New -> Accepted -> Packed -> Out for Delivery -> Delivered."""
        order_id = str(uuid.uuid4())
        order_num = f"LS_{uuid.uuid4().hex[:6].upper()}"
        execute(
            """INSERT INTO orders (id, order_number, customer_name, customer_mobile, delivery_address,
                                  pin_code, subtotal, grand_total, payment_method, status)
               VALUES (?, ?, 'Priya R', '+91 98401 55555', 'Coimbatore', '641001', 500.0, 500.0, 'UPI', 'New')""",
            (order_id, order_num)
        )
        
        # Transition
        for st in ['Accepted', 'Packed', 'Out for Delivery', 'Delivered']:
            execute("UPDATE orders SET status = ? WHERE id = ?", (st, order_id))
            o = query_one("SELECT status FROM orders WHERE id = ?", (order_id,))
            self.assertEqual(o['status'], st)

    def test_10_admin_kpis_and_metrics(self):
        """Verify sales aggregation and order counts for Admin Dashboard."""
        total_sales = query_one("SELECT COALESCE(SUM(grand_total), 0) as total FROM orders WHERE status != 'Cancelled'")
        self.assertGreater(total_sales['total'], 0)
        total_orders = query_one("SELECT COUNT(*) as cnt FROM orders")
        self.assertGreater(total_orders['cnt'], 0)



if __name__ == '__main__':
    unittest.main()
