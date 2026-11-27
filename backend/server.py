import http.server
import socketserver
import json
import urllib.parse
import urllib.request
import os
import uuid
from pathlib import Path
from datetime import datetime

from backend.config import (
    PORT, HOST, STORE_NAME, STORE_PHONE, STORE_EMAIL,
    STORE_ADDRESS, STORE_OWNER_WHATSAPP, FREE_DELIVERY_THRESHOLD,
    DEFAULT_DELIVERY_FEE, BASE_DIR, ADMIN_EMAIL, ADMIN_PASSWORD,
    SUPABASE_URL, SUPABASE_ANON_KEY, SUPABASE_SERVICE_ROLE_KEY
)
from backend.database import init_db, query_all, query_one, execute, transaction
from backend.seed_data import seed_database
from backend.expand_catalog import expand_catalog
from backend.auth import (
    register_customer, login_user, get_session, destroy_session,
    ensure_admin_exists, hash_password, update_admin_credentials,
    reset_admin_password_public
)
from backend.whatsapp import send_whatsapp_order_notification, send_test_whatsapp

def sync_order_to_supabase(order_data, item_details):
    """Persist order to Supabase cloud PostgreSQL so orders survive Render server restarts."""
    if not SUPABASE_URL:
        return
    key = SUPABASE_SERVICE_ROLE_KEY or SUPABASE_ANON_KEY
    if not key:
        return
    try:
        order_payload = {
            "id": order_data["id"],
            "order_number": order_data["order_number"],
            "customer_name": order_data["customer_name"],
            "customer_mobile": order_data["customer_mobile"],
            "customer_email": order_data.get("customer_email") or "",
            "delivery_address": order_data["delivery_address"],
            "pin_code": str(order_data["pin_code"]),
            "delivery_instructions": order_data.get("delivery_instructions") or "",
            "status": order_data.get("status", "New"),
            "subtotal": float(order_data["subtotal"]),
            "discount": float(order_data.get("discount", 0)),
            "coupon_code": order_data.get("coupon_code") or "",
            "delivery_charge": float(order_data.get("delivery_charge", 0)),
            "grand_total": float(order_data["grand_total"]),
            "payment_method": order_data.get("payment_method", "COD"),
            "payment_status": order_data.get("payment_status", "Pending"),
            "upi_ref": order_data.get("upi_ref") or ""
        }
        if order_data.get("user_id"):
            order_payload["user_id"] = order_data["user_id"]

        url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/orders"
        req = urllib.request.Request(
            url,
            data=json.dumps(order_payload).encode('utf-8'),
            headers={
                "apikey": key,
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "Prefer": "resolution=merge-duplicates"
            },
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=8):
            pass

        items_payload = []
        for it in item_details:
            items_payload.append({
                "order_id": order_data["id"],
                "product_name": it["product_name"],
                "variant_name": it["variant_name"],
                "price": float(it["price"]),
                "quantity": int(it["quantity"]),
                "total": float(it["total"])
            })
        if items_payload:
            items_url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/order_items"
            req_items = urllib.request.Request(
                items_url,
                data=json.dumps(items_payload).encode('utf-8'),
                headers={
                    "apikey": key,
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json",
                    "Prefer": "return=minimal"
                },
                method="POST"
            )
            with urllib.request.urlopen(req_items, timeout=8):
                pass
        print(f"⚡ [Supabase Cloud] Order {order_data['order_number']} synced to PostgreSQL successfully!")
    except Exception as e:
        print(f"⚠️ [Supabase Sync Notice] {e}")

def restore_orders_from_supabase():
    """Fetch cloud orders into local cache if container restarted on Render."""
    if not SUPABASE_URL:
        return
    key = SUPABASE_SERVICE_ROLE_KEY or SUPABASE_ANON_KEY
    if not key:
        return
    try:
        url = f"{SUPABASE_URL.rstrip('/')}/rest/v1/orders?select=*,order_items(*)&order=created_at.desc"
        req = urllib.request.Request(
            url,
            headers={
                "apikey": key,
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json"
            },
            method="GET"
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            if data and isinstance(data, list):
                for o in data:
                    existing = query_one("SELECT id FROM orders WHERE id = ? OR order_number = ?", (o.get('id'), o.get('order_number')))
                    if not existing:
                        execute(
                            """INSERT OR IGNORE INTO orders (id, order_number, user_id, customer_name, customer_mobile, customer_email,
                                                             delivery_address, pin_code, delivery_instructions, status, subtotal,
                                                             discount, coupon_code, delivery_charge, grand_total, payment_method,
                                                             payment_status, upi_ref, created_at)
                               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                            (o.get('id'), o.get('order_number'), o.get('user_id'), o.get('customer_name'), o.get('customer_mobile'),
                             o.get('customer_email', ''), o.get('delivery_address', ''), str(o.get('pin_code', '')),
                             o.get('delivery_instructions', ''), o.get('status', 'New'), float(o.get('subtotal', 0)),
                             float(o.get('discount', 0)), o.get('coupon_code', ''), float(o.get('delivery_charge', 0)),
                             float(o.get('grand_total', 0)), o.get('payment_method', 'COD'), o.get('payment_status', 'Pending'),
                             o.get('upi_ref', ''), o.get('created_at', datetime.now().isoformat()))
                        )
                        for it in o.get('order_items', []):
                            execute(
                                """INSERT OR IGNORE INTO order_items (id, order_id, product_name, variant_name, price, quantity, total)
                                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                                (it.get('id', str(uuid.uuid4())), o.get('id'), it.get('product_name', ''), it.get('variant_name', ''),
                                 float(it.get('price', 0)), int(it.get('quantity', 1)), float(it.get('total', 0)))
                            )
                print(f"⚡ [Supabase Cloud] Restored {len(data)} orders from cloud database.")
    except Exception as e:
        print(f"⚠️ [Supabase Restore Notice] {e}")

FRONTEND_DIR = BASE_DIR / 'frontend'

class LakshmiStoreHandler(http.server.SimpleHTTPRequestHandler):
    """Full-stack REST API and static asset handler for LAKSHMI STORE."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def _send_json(self, data, status=200):
        """Send JSON response with appropriate headers."""
        body = json.dumps(data, default=str).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()
        self.wfile.write(body)

    def _send_error(self, message, status=400):
        """Send error JSON."""
        self._send_json({"error": message, "status": status}, status=status)

    def _read_json(self):
        """Read and parse JSON from request body."""
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            return {}
        raw = self.rfile.read(content_length).decode('utf-8')
        return json.loads(raw) if raw else {}

    def _get_auth_user(self):
        """Extract and validate Bearer token from headers."""
        auth_header = self.headers.get('Authorization', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return None
        token = auth_header.split('Bearer ', 1)[1].strip()
        return get_session(token)

    def _require_auth(self, role=None):
        """Ensure request is authenticated with optional role check."""
        user = self._get_auth_user()
        if not user:
            self._send_error("Authentication required. Please log in.", 401)
            return None
        if role and user['role'] != role:
            self._send_error(f"Unauthorized. Requires '{role}' permissions.", 403)
            return None
        return user

    def do_OPTIONS(self):
        """Handle CORS preflight requests."""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        # Admin route alias
        if path in ['/admin', '/admin/', '/admin/login']:
            self.path = '/admin.html'
            return super().do_GET()

        # REST API endpoints
        if path.startswith('/api/'):
            return self.handle_api_get(path, query)

        # Serve static files from FRONTEND_DIR
        file_path = FRONTEND_DIR / path.lstrip('/')
        if not file_path.exists() and not path.startswith('/assets/'):
            # SPA fallback: route to index.html
            self.path = '/index.html'
            return super().do_GET()

        return super().do_GET()

    def handle_api_get(self, path: str, query: dict):
        """Handle all GET API routes."""
        try:
            # 1. Store Info & Configuration
            if path == '/api/config':
                return self._send_json({
                    "supabase_url": os.environ.get('SUPABASE_URL', ''),
                    "supabase_anon_key": os.environ.get('SUPABASE_ANON_KEY', '')
                })

            if path == '/api/store/info':
                settings = query_all("SELECT setting_key, setting_value FROM store_settings")
                settings_dict = {s['setting_key']: s['setting_value'] for s in settings}
                return self._send_json({
                    "store_name": settings_dict.get('store_name', STORE_NAME),
                    "tagline": settings_dict.get('tagline', "Everything Your Home Needs"),
                    "phone": settings_dict.get('phone', STORE_PHONE),
                    "email": settings_dict.get('email', STORE_EMAIL),
                    "address": settings_dict.get('address', STORE_ADDRESS),
                    "whatsapp_number": settings_dict.get('whatsapp_number', STORE_OWNER_WHATSAPP),
                    "free_delivery_threshold": float(settings_dict.get('free_delivery_threshold', FREE_DELIVERY_THRESHOLD)),
                    "delivery_fee": float(settings_dict.get('delivery_fee', DEFAULT_DELIVERY_FEE)),
                    "serviceable_pincodes": settings_dict.get('serviceable_pincodes', '').split(','),
                    "supabase_url": os.environ.get('SUPABASE_URL', ''),
                    "supabase_anon_key": os.environ.get('SUPABASE_ANON_KEY', '')
                })

            # 2. Categories
            if path == '/api/categories':
                categories = query_all(
                    """SELECT c.*, COUNT(p.id) as product_count 
                       FROM categories c
                       LEFT JOIN products p ON c.id = p.category_id AND p.is_active = 1
                       WHERE c.is_active = 1
                       GROUP BY c.id
                       ORDER BY c.display_order ASC"""
                )
                return self._send_json(categories)

            if path.startswith('/api/categories/'):
                slug = path.replace('/api/categories/', '')
                cat = query_one("SELECT * FROM categories WHERE slug = ? OR id = ?", (slug, slug))
                if not cat:
                    return self._send_error("Category not found", 404)
                
                products = query_all(
                    """SELECT p.*, 
                              (SELECT image_url FROM product_images WHERE product_id = p.id ORDER BY is_primary DESC, display_order ASC LIMIT 1) as primary_image,
                              (SELECT MIN(selling_price) FROM product_variants WHERE product_id = p.id AND is_active = 1) as min_price,
                              (SELECT original_price FROM product_variants WHERE product_id = p.id AND is_active = 1 ORDER BY selling_price ASC LIMIT 1) as original_price,
                              (SELECT discount_percent FROM product_variants WHERE product_id = p.id AND is_active = 1 ORDER BY selling_price ASC LIMIT 1) as discount_percent,
                              (SELECT weight_or_size FROM product_variants WHERE product_id = p.id AND is_active = 1 ORDER BY is_default DESC LIMIT 1) as default_variant
                       FROM products p
                       WHERE p.category_id = ? AND p.is_active = 1
                       ORDER BY p.is_featured DESC, p.rating DESC""",
                    (cat['id'],)
                )
                cat['products'] = products
                return self._send_json(cat)

            # 3. Products list with filters & live search
            if path == '/api/products':
                cat_slug = query.get('category', [None])[0]
                featured = query.get('featured', [None])[0]
                daily = query.get('daily_essential', [None])[0]
                bestseller = query.get('bestseller', [None])[0]
                new_arrival = query.get('new_arrival', [None])[0]
                search = query.get('q', [None])[0]
                limit = int(query.get('limit', [50])[0])

                sql = """SELECT p.*, c.name as category_name, c.slug as category_slug,
                                (SELECT image_url FROM product_images WHERE product_id = p.id ORDER BY is_primary DESC, display_order ASC LIMIT 1) as primary_image,
                                (SELECT MIN(selling_price) FROM product_variants WHERE product_id = p.id AND is_active = 1) as min_price,
                                (SELECT original_price FROM product_variants WHERE product_id = p.id AND is_active = 1 ORDER BY selling_price ASC LIMIT 1) as original_price,
                                (SELECT discount_percent FROM product_variants WHERE product_id = p.id AND is_active = 1 ORDER BY selling_price ASC LIMIT 1) as discount_percent,
                                (SELECT weight_or_size FROM product_variants WHERE product_id = p.id AND is_active = 1 ORDER BY is_default DESC LIMIT 1) as default_variant,
                                (SELECT SUM(stock_quantity) FROM inventory WHERE product_id = p.id) as total_stock
                         FROM products p
                         JOIN categories c ON p.category_id = c.id
                         WHERE p.is_active = 1"""
                params = []

                if cat_slug:
                    sql += " AND (c.slug = ? OR c.id = ?)"
                    params.extend([cat_slug, cat_slug])
                if featured == '1':
                    sql += " AND p.is_featured = 1"
                if daily == '1':
                    sql += " AND p.is_daily_essential = 1"
                if bestseller == '1':
                    sql += " AND p.is_bestseller = 1"
                if new_arrival == '1':
                    sql += " AND p.is_new_arrival = 1"
                if search:
                    s_term = f"%{search.strip()}%"
                    sql += " AND (p.name LIKE ? OR p.tamil_name LIKE ? OR p.brand LIKE ? OR p.description LIKE ?)"
                    params.extend([s_term, s_term, s_term, s_term])

                sql += " ORDER BY p.is_featured DESC, p.rating DESC LIMIT ?"
                params.append(limit)

                products = query_all(sql, params)
                return self._send_json(products)

            # 4. Single Product Detail
            if path.startswith('/api/products/'):
                prod_id = path.replace('/api/products/', '')
                product = query_one(
                    """SELECT p.*, c.name as category_name, c.slug as category_slug, c.theme_color, c.accent_color
                       FROM products p
                       JOIN categories c ON p.category_id = c.id
                       WHERE p.id = ? AND p.is_active = 1""",
                    (prod_id,)
                )
                if not product:
                    return self._send_error("Product not found", 404)

                # Images
                images = query_all(
                    "SELECT * FROM product_images WHERE product_id = ? ORDER BY is_primary DESC, display_order ASC",
                    (prod_id,)
                )
                product['images'] = images

                # Variants with stock
                variants = query_all(
                    """SELECT v.*, COALESCE(i.stock_quantity, 0) as stock_quantity,
                              COALESCE(i.low_stock_threshold, 10) as low_stock_threshold
                       FROM product_variants v
                       LEFT JOIN inventory i ON v.id = i.variant_id
                       WHERE v.product_id = ? AND v.is_active = 1
                       ORDER BY v.selling_price ASC""",
                    (prod_id,)
                )
                product['variants'] = variants

                # Approved Reviews
                reviews = query_all(
                    "SELECT * FROM reviews WHERE product_id = ? AND status = 'approved' ORDER BY created_at DESC",
                    (prod_id,)
                )
                product['reviews'] = reviews

                # Related products from same category
                related = query_all(
                    """SELECT p.*,
                              (SELECT image_url FROM product_images WHERE product_id = p.id ORDER BY is_primary DESC, display_order ASC LIMIT 1) as primary_image,
                              (SELECT MIN(selling_price) FROM product_variants WHERE product_id = p.id AND is_active = 1) as min_price,
                              (SELECT weight_or_size FROM product_variants WHERE product_id = p.id AND is_active = 1 ORDER BY is_default DESC LIMIT 1) as default_variant
                       FROM products p
                       WHERE p.category_id = ? AND p.id != ? AND p.is_active = 1
                       LIMIT 4""",
                    (product['category_id'], prod_id)
                )
                product['related_products'] = related

                return self._send_json(product)

            # 5. Live Search suggestions
            if path == '/api/search':
                q = query.get('q', [''])[0].strip()
                if not q:
                    return self._send_json([])
                q_param = f"%{q}%"
                results = query_all(
                    """SELECT p.id, p.name, p.tamil_name, p.brand,
                              (SELECT image_url FROM product_images WHERE product_id = p.id ORDER BY is_primary DESC LIMIT 1) as image_url,
                              (SELECT MIN(selling_price) FROM product_variants WHERE product_id = p.id AND is_active = 1) as min_price,
                              (SELECT weight_or_size FROM product_variants WHERE product_id = p.id AND is_active = 1 ORDER BY is_default DESC LIMIT 1) as default_variant,
                              c.name as category_name
                       FROM products p
                       JOIN categories c ON p.category_id = c.id
                       WHERE p.is_active = 1 AND (p.name LIKE ? OR p.tamil_name LIKE ? OR p.brand LIKE ?)
                       LIMIT 8""",
                    (q_param, q_param, q_param)
                )
                return self._send_json(results)

            # 6. Festivals
            if path == '/api/festivals':
                festivals = query_all("SELECT * FROM festivals WHERE is_active = 1 ORDER BY display_order ASC")
                for fest in festivals:
                    # Attach featured products for this festival
                    prods = query_all(
                        """SELECT p.*, fp.custom_tag,
                                  (SELECT image_url FROM product_images WHERE product_id = p.id ORDER BY is_primary DESC LIMIT 1) as primary_image,
                                  (SELECT MIN(selling_price) FROM product_variants WHERE product_id = p.id AND is_active = 1) as min_price
                           FROM festival_products fp
                           JOIN products p ON fp.product_id = p.id
                           WHERE fp.festival_id = ? AND p.is_active = 1
                           ORDER BY fp.display_order ASC""",
                        (fest['id'],)
                    )
                    fest['products'] = prods
                return self._send_json(festivals)

            # 7. Customer Profile & Addresses
            if path == '/api/auth/me':
                user = self._require_auth()
                if not user:
                    return
                # Get addresses
                addresses = query_all(
                    "SELECT * FROM addresses WHERE user_id = ? ORDER BY is_default DESC, created_at DESC",
                    (user['user_id'],)
                )
                # Recent orders
                orders = query_all(
                    "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC LIMIT 5",
                    (user['user_id'],)
                )
                return self._send_json({
                    "user": {
                        "id": user['user_id'],
                        "full_name": user['full_name'],
                        "email": user['email'],
                        "mobile_number": user['mobile_number'],
                        "role": user['role']
                    },
                    "addresses": addresses,
                    "recent_orders": orders
                })

            if path == '/api/customer/addresses':
                user = self._require_auth()
                if not user:
                    return
                addresses = query_all(
                    "SELECT * FROM addresses WHERE user_id = ? ORDER BY is_default DESC, created_at DESC",
                    (user['user_id'],)
                )
                return self._send_json(addresses)

            if path == '/api/customer/orders':
                user = self._require_auth()
                if not user:
                    return
                orders = query_all(
                    "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC",
                    (user['user_id'],)
                )
                for o in orders:
                    items = query_all("SELECT * FROM order_items WHERE order_id = ?", (o['id'],))
                    o['items'] = items
                return self._send_json(orders)

            if path.startswith('/api/customer/orders/'):
                order_num = path.replace('/api/customer/orders/', '')
                order = query_one(
                    "SELECT * FROM orders WHERE order_number = ? OR id = ?",
                    (order_num, order_num)
                )
                if not order:
                    return self._send_error("Order not found", 404)
                
                # Check user ownership if authenticated
                user = self._get_auth_user()
                if user and user['role'] != 'admin' and order['user_id'] and order['user_id'] != user['user_id']:
                    return self._send_error("Unauthorized to view this order", 403)
                
                items = query_all("SELECT * FROM order_items WHERE order_id = ?", (order['id'],))
                order['items'] = items
                return self._send_json(order)

            # --- ADMIN ENDPOINTS (Protected with role == 'admin') ---
            if path == '/api/admin/overview':
                if not self._require_auth('admin'):
                    return
                
                total_sales = query_one("SELECT COALESCE(SUM(grand_total), 0) as total FROM orders WHERE status != 'Cancelled'")['total']
                total_orders = query_one("SELECT COUNT(*) as cnt FROM orders")['cnt']
                new_orders = query_one("SELECT COUNT(*) as cnt FROM orders WHERE status = 'New'")['cnt']
                pending_orders = query_one("SELECT COUNT(*) as cnt FROM orders WHERE status IN ('New', 'Accepted', 'Packed', 'Out for Delivery')")['cnt']
                delivered_orders = query_one("SELECT COUNT(*) as cnt FROM orders WHERE status = 'Delivered'")['cnt']
                cancelled_orders = query_one("SELECT COUNT(*) as cnt FROM orders WHERE status = 'Cancelled'")['cnt']
                low_stock_count = query_one("SELECT COUNT(*) as cnt FROM inventory WHERE stock_quantity <= low_stock_threshold")['cnt']
                total_customers = query_one("SELECT COUNT(*) as cnt FROM profiles p JOIN user_roles r ON p.id = r.user_id WHERE r.role = 'customer'")['cnt']

                recent_orders = query_all(
                    """SELECT o.*, (SELECT COUNT(*) FROM order_items WHERE order_id = o.id) as item_count 
                       FROM orders o 
                       ORDER BY o.created_at DESC LIMIT 6"""
                )

                return self._send_json({
                    "total_sales": total_sales,
                    "total_orders": total_orders,
                    "new_orders": new_orders,
                    "pending_orders": pending_orders,
                    "delivered_orders": delivered_orders,
                    "cancelled_orders": cancelled_orders,
                    "low_stock_count": low_stock_count,
                    "total_customers": total_customers,
                    "recent_orders": recent_orders
                })

            if path == '/api/admin/orders':
                if not self._require_auth('admin'):
                    return
                status_filter = query.get('status', [None])[0]
                sql = "SELECT * FROM orders"
                params = []
                if status_filter:
                    sql += " WHERE status = ?"
                    params.append(status_filter)
                sql += " ORDER BY created_at DESC"
                orders = query_all(sql, params)
                if not orders and not status_filter:
                    restore_orders_from_supabase()
                    orders = query_all(sql, params)
                for o in orders:
                    o['items'] = query_all("SELECT * FROM order_items WHERE order_id = ?", (o['id'],))
                return self._send_json(orders)

            if path.startswith('/api/admin/orders/'):
                if not self._require_auth('admin'):
                    return
                o_id = path.replace('/api/admin/orders/', '')
                order = query_one("SELECT * FROM orders WHERE id = ? OR order_number = ?", (o_id, o_id))
                if not order:
                    return self._send_error("Order not found", 404)
                order['items'] = query_all("SELECT * FROM order_items WHERE order_id = ?", (order['id'],))
                return self._send_json(order)

            if path == '/api/admin/inventory':
                if not self._require_auth('admin'):
                    return
                inv = query_all(
                    """SELECT i.*, p.name as product_name, p.brand, v.variant_name, v.weight_or_size, v.selling_price
                       FROM inventory i
                       JOIN products p ON i.product_id = p.id
                       JOIN product_variants v ON i.variant_id = v.id
                       ORDER BY (i.stock_quantity <= i.low_stock_threshold) DESC, i.stock_quantity ASC"""
                )
                return self._send_json(inv)

            if path == '/api/admin/notifications':
                if not self._require_auth('admin'):
                    return
                notifs = query_all("SELECT * FROM notifications ORDER BY created_at DESC LIMIT 50")
                return self._send_json(notifs)

            if path == '/api/admin/coupons':
                if not self._require_auth('admin'):
                    return
                coupons = query_all("SELECT * FROM coupons ORDER BY valid_from DESC")
                return self._send_json(coupons)

            if path == '/api/admin/festivals':
                if not self._require_auth('admin'):
                    return
                festivals = query_all("SELECT * FROM festivals ORDER BY display_order ASC")
                return self._send_json(festivals)

            if path == '/api/admin/settings':
                if not self._require_auth('admin'):
                    return
                settings = query_all("SELECT * FROM store_settings")
                return self._send_json(settings)

            # If unhandled API route
            return self._send_error(f"API endpoint not found: {path}", 404)

        except Exception as e:
            import traceback
            traceback.print_exc()
            return self._send_error(f"Internal server error: {str(e)}", 500)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        body = self._read_json()

        try:
            # 1. Customer Registration
            if path == '/api/auth/register':
                name = body.get('full_name', '').strip()
                email = body.get('email', '').strip()
                password = body.get('password', '')
                mobile = body.get('mobile_number', '').strip()

                if not name or not email or not password or not mobile:
                    return self._send_error("Full name, email, mobile number, and password are required.")
                
                result = register_customer(name, email, password, mobile)
                return self._send_json(result, 201)

            # 2. Customer / Admin Login
            if path == '/api/auth/login':
                email = body.get('email', '').strip()
                password = body.get('password', '')
                role = body.get('role', None)

                if not email or not password:
                    return self._send_error("Email and password are required.")
                
                result = login_user(email, password, required_role=role)
                return self._send_json(result)

            # Admin Login route
            if path == '/api/admin/login':
                email = body.get('email', '').strip()
                password = body.get('password', '')
                if not email or not password:
                    return self._send_error("Email and password are required.")
                result = login_user(email, password, required_role='admin')
                return self._send_json(result)

            # Logout
            if path == '/api/auth/logout':
                auth_header = self.headers.get('Authorization', '')
                if auth_header.startswith('Bearer '):
                    token = auth_header.split('Bearer ', 1)[1].strip()
                    destroy_session(token)
                return self._send_json({"message": "Logged out successfully."})

            # Check serviceable Pincode
            if path == '/api/check-pincode':
                pin = str(body.get('pin_code', '')).strip()
                settings = query_one("SELECT setting_value FROM store_settings WHERE setting_key = 'serviceable_pincodes'")
                allowed_pins = [p.strip() for p in settings['setting_value'].split(',')] if settings else []
                # Allow if matches list or standard Tamil Nadu 600xxx-643xxx
                is_valid_tn = pin.startswith(('60', '61', '62', '63', '64')) and len(pin) == 6
                is_serviceable = (pin in allowed_pins) or is_valid_tn
                return self._send_json({
                    "pin_code": pin,
                    "is_serviceable": is_serviceable,
                    "message": "Express delivery available in your area!" if is_serviceable else "Sorry, we currently do not deliver to this PIN code in Tamil Nadu."
                })

            # Validate Coupon
            if path == '/api/coupons/apply':
                code = body.get('code', '').strip().upper()
                subtotal = float(body.get('subtotal', 0.0))
                coupon = query_one("SELECT * FROM coupons WHERE code = ? AND is_active = 1", (code,))
                if not coupon:
                    return self._send_error("Invalid or expired coupon code.")
                if subtotal < coupon['min_order_amount']:
                    return self._send_error(f"Minimum order amount of ₹{coupon['min_order_amount']} required for this coupon.")
                
                discount = 0.0
                if coupon['discount_type'] == 'percentage':
                    discount = (subtotal * coupon['discount_value']) / 100.0
                    if coupon['max_discount_amount'] and discount > coupon['max_discount_amount']:
                        discount = coupon['max_discount_amount']
                else:
                    discount = coupon['discount_value']
                
                return self._send_json({
                    "code": coupon['code'],
                    "discount": round(discount, 2),
                    "description": coupon['description']
                })

            # Add Saved Address
            if path == '/api/customer/addresses':
                user = self._require_auth()
                if not user:
                    return
                addr_id = str(uuid.uuid4())
                is_def = 1 if body.get('is_default') else 0
                if is_def:
                    execute("UPDATE addresses SET is_default = 0 WHERE user_id = ?", (user['user_id'],))

                execute(
                    """INSERT INTO addresses (id, user_id, full_name, mobile_number, house_no, street, area, landmark, city, district, state, pin_code, delivery_instructions, is_default)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (addr_id, user['user_id'], body.get('full_name'), body.get('mobile_number'),
                     body.get('house_no'), body.get('street'), body.get('area'), body.get('landmark', ''),
                     body.get('city'), body.get('district'), body.get('state', 'Tamil Nadu'),
                     body.get('pin_code'), body.get('delivery_instructions', ''), is_def)
                )
                return self._send_json({"id": addr_id, "message": "Address saved successfully."}, 201)

            # Product Review submission
            if path.startswith('/api/products/') and path.endswith('/reviews'):
                prod_id = path.replace('/api/products/', '').replace('/reviews', '')
                user = self._get_auth_user()
                u_name = user['full_name'] if user else body.get('user_name', 'Verified Shopper')
                u_id = user['user_id'] if user else None
                rating = int(body.get('rating', 5))
                comment = body.get('comment', '').strip()

                if not comment:
                    return self._send_error("Review comment cannot be empty.")

                rev_id = str(uuid.uuid4())
                execute(
                    """INSERT INTO reviews (id, product_id, user_id, user_name, rating, comment, is_verified_purchase, status)
                       VALUES (?, ?, ?, ?, ?, ?, 1, 'approved')""",
                    (rev_id, prod_id, u_id, u_name, rating, comment)
                )
                # Recalculate product rating
                stats = query_one("SELECT AVG(rating) as avg_r, COUNT(*) as cnt FROM reviews WHERE product_id = ? AND status = 'approved'", (prod_id,))
                execute(
                    "UPDATE products SET rating = ?, review_count = ? WHERE id = ?",
                    (round(stats['avg_r'], 1), stats['cnt'], prod_id)
                )
                return self._send_json({"id": rev_id, "message": "Thank you! Your review has been published."}, 201)

            # PLACE ORDER (Complete, atomic, with stock deduction & WhatsApp notification)
            if path == '/api/orders':
                items = body.get('items', [])
                if not items:
                    return self._send_error("Your shopping cart is empty.")

                cust_name = body.get('customer_name', '').strip()
                cust_mobile = body.get('customer_mobile', '').strip()
                cust_email = body.get('customer_email', '').strip()
                delivery_address = body.get('delivery_address', '').strip()
                pin_code = str(body.get('pin_code', '')).strip()
                payment_method = body.get('payment_method', 'COD')
                delivery_instructions = body.get('delivery_instructions', '')
                coupon_code = body.get('coupon_code', '')

                if not cust_name or not cust_mobile or not delivery_address or not pin_code:
                    return self._send_error("Customer name, mobile number, delivery address, and PIN code are required.")

                # Validate stock for all items first
                item_details = []
                subtotal = 0.0

                for item in items:
                    v_id = item.get('variant_id')
                    req_qty = int(item.get('quantity', 1))
                    if req_qty <= 0:
                        continue

                    variant = query_one(
                        """SELECT v.*, p.name as product_name, i.stock_quantity 
                           FROM product_variants v
                           JOIN products p ON v.product_id = p.id
                           LEFT JOIN inventory i ON v.id = i.variant_id
                           WHERE v.id = ? AND v.is_active = 1""",
                        (v_id,)
                    )
                    if not variant:
                        return self._send_error(f"One of the selected items is no longer available.")
                    
                    if variant['stock_quantity'] < req_qty:
                        return self._send_error(
                            f"Insufficient stock for '{variant['product_name']} ({variant['variant_name']})'. Available: {variant['stock_quantity']}."
                        )

                    line_total = variant['selling_price'] * req_qty
                    subtotal += line_total
                    item_details.append({
                        "product_id": variant['product_id'],
                        "variant_id": variant['id'],
                        "product_name": variant['product_name'],
                        "variant_name": variant['variant_name'],
                        "price": variant['selling_price'],
                        "quantity": req_qty,
                        "total": line_total
                    })

                # Calculate discount
                discount = 0.0
                if coupon_code:
                    coupon = query_one("SELECT * FROM coupons WHERE code = ? AND is_active = 1", (coupon_code.upper(),))
                    if coupon and subtotal >= coupon['min_order_amount']:
                        if coupon['discount_type'] == 'percentage':
                            discount = (subtotal * coupon['discount_value']) / 100.0
                            if coupon['max_discount_amount'] and discount > coupon['max_discount_amount']:
                                discount = coupon['max_discount_amount']
                        else:
                            discount = coupon['discount_value']

                # Delivery fee rule
                del_thresh_setting = query_one("SELECT setting_value FROM store_settings WHERE setting_key = 'free_delivery_threshold'")
                thresh = float(del_thresh_setting['setting_value']) if del_thresh_setting else FREE_DELIVERY_THRESHOLD
                del_fee_setting = query_one("SELECT setting_value FROM store_settings WHERE setting_key = 'delivery_fee'")
                fee = float(del_fee_setting['setting_value']) if del_fee_setting else DEFAULT_DELIVERY_FEE

                delivery_charge = 0.0 if (subtotal - discount) >= thresh else fee
                grand_total = round(subtotal - discount + delivery_charge, 2)

                # Generate unique order number (e.g. LS1025)
                order_seq = query_one("SELECT COUNT(*) as cnt FROM orders")['cnt'] + 1001
                order_number = f"LS{order_seq}"
                order_id = str(uuid.uuid4())

                user = self._get_auth_user()
                user_id = user['user_id'] if user else None

                # Atomic order transaction: insert order, insert order items, decrement inventory
                operations = [
                    ("""INSERT INTO orders (id, order_number, user_id, customer_name, customer_mobile, customer_email,
                                            delivery_address, pin_code, delivery_instructions, status, subtotal,
                                            discount, coupon_code, delivery_charge, grand_total, payment_method,
                                            payment_status, upi_ref)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'New', ?, ?, ?, ?, ?, ?, ?, ?)""",
                     (order_id, order_number, user_id, cust_name, cust_mobile, cust_email,
                      delivery_address, pin_code, delivery_instructions, subtotal, discount,
                      coupon_code, delivery_charge, grand_total, payment_method,
                      'Pending' if payment_method == 'COD' else 'Paid', body.get('upi_ref', '')))
                ]

                for it in item_details:
                    item_id = str(uuid.uuid4())
                    operations.append(
                        ("""INSERT INTO order_items (id, order_id, product_id, variant_id, product_name, variant_name, price, quantity, total)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                         (item_id, order_id, it['product_id'], it['variant_id'], it['product_name'], it['variant_name'], it['price'], it['quantity'], it['total']))
                    )
                    # Decrement inventory
                    operations.append(
                        ("UPDATE inventory SET stock_quantity = stock_quantity - ? WHERE variant_id = ?",
                         (it['quantity'], it['variant_id']))
                    )

                # Commit transaction
                transaction(operations)

                # Retrieve saved order
                saved_order = query_one("SELECT * FROM orders WHERE id = ?", (order_id,))

                # Sync order to Supabase cloud PostgreSQL so orders persist across Render container restarts
                sync_order_to_supabase(saved_order, item_details)

                # Trigger WhatsApp Business Cloud API notification to store owner
                whatsapp_res = send_whatsapp_order_notification(saved_order, item_details)

                return self._send_json({
                    "success": True,
                    "order_id": order_id,
                    "order_number": order_number,
                    "grand_total": grand_total,
                    "status": "New",
                    "whatsapp_notification": whatsapp_res,
                    "message": f"Order {order_number} placed successfully! You will receive updates via WhatsApp."
                }, 201)

            # --- ADMIN POST ENDPOINTS ---
            # Update order status
            if path.startswith('/api/admin/orders/') and path.endswith('/status'):
                if not self._require_auth('admin'):
                    return
                o_id = path.replace('/api/admin/orders/', '').replace('/status', '')
                new_status = body.get('status')
                allowed_statuses = ['New', 'Accepted', 'Packed', 'Out for Delivery', 'Delivered', 'Cancelled']
                if new_status not in allowed_statuses:
                    return self._send_error(f"Invalid status. Must be one of: {', '.join(allowed_statuses)}")

                execute(
                    "UPDATE orders SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? OR order_number = ?",
                    (new_status, o_id, o_id)
                )
                return self._send_json({"message": f"Order status updated to '{new_status}'."})

            # Update inventory stock
            if path == '/api/admin/inventory/update':
                if not self._require_auth('admin'):
                    return
                var_id = body.get('variant_id')
                new_stock = int(body.get('stock_quantity', 0))
                execute("UPDATE inventory SET stock_quantity = ?, updated_at = CURRENT_TIMESTAMP WHERE variant_id = ?", (new_stock, var_id))
                return self._send_json({"message": "Inventory updated successfully."})

            # Create / Update Product
            if path == '/api/admin/products':
                if not self._require_auth('admin'):
                    return
                p_id = body.get('id') or f"prod-{uuid.uuid4().hex[:8]}"
                cat_id = body.get('category_id')
                name = body.get('name', '').strip()
                tamil_name = body.get('tamil_name', '').strip()
                brand = body.get('brand', '').strip()
                desc = body.get('description', '').strip()
                specs = body.get('specifications', '')
                ingredients = body.get('ingredients', '')
                mfg = body.get('manufacturing_info', '')
                expiry = body.get('expiry_info', '')
                is_featured = 1 if body.get('is_featured') else 0
                is_daily = 1 if body.get('is_daily_essential') else 0
                is_best = 1 if body.get('is_bestseller') else 0

                existing = query_one("SELECT id FROM products WHERE id = ?", (p_id,))
                if existing:
                    execute(
                        """UPDATE products SET category_id = ?, name = ?, tamil_name = ?, brand = ?,
                                               description = ?, specifications = ?, ingredients = ?,
                                               manufacturing_info = ?, expiry_info = ?, is_featured = ?,
                                               is_daily_essential = ?, is_bestseller = ?, updated_at = CURRENT_TIMESTAMP
                           WHERE id = ?""",
                        (cat_id, name, tamil_name, brand, desc, specs, ingredients, mfg, expiry,
                         is_featured, is_daily, is_best, p_id)
                    )
                else:
                    execute(
                        """INSERT INTO products (id, category_id, name, tamil_name, brand, description,
                                                 specifications, ingredients, manufacturing_info, expiry_info,
                                                 is_featured, is_daily_essential, is_bestseller)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (p_id, cat_id, name, tamil_name, brand, desc, specs, ingredients, mfg, expiry,
                         is_featured, is_daily, is_best)
                    )

                # Handle images
                img_url = body.get('image_url')
                if img_url:
                    existing_img = query_one("SELECT id FROM product_images WHERE product_id = ?", (p_id,))
                    if existing_img:
                        execute("UPDATE product_images SET image_url = ? WHERE id = ?", (img_url, existing_img['id']))
                    else:
                        execute(
                            "INSERT INTO product_images (id, product_id, image_url, is_primary) VALUES (?, ?, ?, 1)",
                            (str(uuid.uuid4()), p_id, img_url)
                        )

                # Handle variant
                var_name = body.get('variant_name', 'Standard')
                weight = body.get('weight_or_size', '1 Unit')
                selling = float(body.get('selling_price', 100))
                original = float(body.get('original_price', selling))
                stock = int(body.get('stock_quantity', 50))

                existing_var = query_one("SELECT id FROM product_variants WHERE product_id = ?", (p_id,))
                if existing_var:
                    execute(
                        """UPDATE product_variants SET variant_name = ?, weight_or_size = ?,
                                                       original_price = ?, selling_price = ?
                           WHERE id = ?""",
                        (var_name, weight, original, selling, existing_var['id'])
                    )
                    execute("UPDATE inventory SET stock_quantity = ? WHERE variant_id = ?", (stock, existing_var['id']))
                else:
                    new_vid = str(uuid.uuid4())
                    execute(
                        """INSERT INTO product_variants (id, product_id, variant_name, weight_or_size, original_price, selling_price, is_default)
                           VALUES (?, ?, ?, ?, ?, ?, 1)""",
                        (new_vid, p_id, var_name, weight, original, selling)
                    )
                    execute(
                        "INSERT INTO inventory (id, product_id, variant_id, stock_quantity) VALUES (?, ?, ?, ?)",
                        (str(uuid.uuid4()), p_id, new_vid, stock)
                    )

                return self._send_json({"id": p_id, "message": "Product saved successfully."}, 201)

            # Update Store Settings
            if path == '/api/admin/settings':
                if not self._require_auth('admin'):
                    return
                for k, v in body.items():
                    execute("UPDATE store_settings SET setting_value = ? WHERE setting_key = ?", (str(v), k))
                return self._send_json({"message": "Settings updated successfully."})

            # Create Coupon
            if path == '/api/admin/coupons':
                if not self._require_auth('admin'):
                    return
                cid = str(uuid.uuid4())
                code = body.get('code', '').strip().upper()
                desc = body.get('description', '')
                dtype = body.get('discount_type', 'percentage')
                dval = float(body.get('discount_value', 10))
                min_o = float(body.get('min_order_amount', 0))
                max_d = float(body.get('max_discount_amount', 0)) if body.get('max_discount_amount') else None
                execute(
                    """INSERT INTO coupons (id, code, description, discount_type, discount_value, min_order_amount, max_discount_amount)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (cid, code, desc, dtype, dval, min_o, max_d)
                )
                return self._send_json({"id": cid, "message": "Coupon created successfully."}, 201)

            # Toggle Festival
            if path.startswith('/api/admin/festivals/') and path.endswith('/toggle'):
                if not self._require_auth('admin'):
                    return
                fid = path.replace('/api/admin/festivals/', '').replace('/toggle', '')
                fest = query_one("SELECT is_active FROM festivals WHERE id = ?", (fid,))
                if not fest:
                    return self._send_error("Festival not found", 404)
                new_state = 0 if fest['is_active'] == 1 else 1
                execute("UPDATE festivals SET is_active = ? WHERE id = ?", (new_state, fid))
                return self._send_json({"is_active": new_state, "message": f"Festival status updated to {'Active' if new_state else 'Inactive'}."})

            # Upload Product Image (Real file / base64 image upload)
            if path == '/api/admin/upload-image':
                if not self._require_auth('admin'):
                    return
                image_data = body.get('image_data', '')
                filename = body.get('filename', 'product.jpg')
                if not image_data:
                    return self._send_error("No image data provided.")
                
                import base64
                if ',' in image_data:
                    _, base64_str = image_data.split(',', 1)
                else:
                    base64_str = image_data

                ext = 'jpg'
                if '.' in filename:
                    ext = filename.rsplit('.', 1)[1].lower()
                if ext not in ['jpg', 'jpeg', 'png', 'webp', 'gif']:
                    ext = 'jpg'
                
                safe_name = f"prod_{uuid.uuid4().hex[:12]}.{ext}"
                upload_dir = FRONTEND_DIR / 'assets' / 'uploads'
                upload_dir.mkdir(parents=True, exist_ok=True)
                dest_file = upload_dir / safe_name
                
                try:
                    img_bytes = base64.b64decode(base64_str)
                    with open(dest_file, 'wb') as f:
                        f.write(img_bytes)
                except Exception as ex:
                    return self._send_error(f"Image decode failed: {str(ex)}")

                rel_url = f"/assets/uploads/{safe_name}"
                return self._send_json({
                    "image_url": rel_url,
                    "filename": safe_name,
                    "message": "Image uploaded successfully!"
                }, 201)

            # Change Admin Credentials (ID / Email / Password)
            if path == '/api/admin/change-credentials':
                admin_user = self._require_auth('admin')
                if not admin_user:
                    return
                current_pw = body.get('current_password', '')
                new_email = body.get('new_email', '').strip()
                new_password = body.get('new_password', '')
                new_name = body.get('new_name', '').strip()

                if not current_pw:
                    return self._send_error("Current password is required to verify your identity.")
                
                try:
                    res = update_admin_credentials(
                        admin_user_id=admin_user['user_id'],
                        current_password=current_pw,
                        new_email=new_email if new_email else None,
                        new_password=new_password if new_password else None,
                        new_name=new_name if new_name else None
                    )
                    return self._send_json(res)
                except ValueError as ve:
                    return self._send_error(str(ve))

            # Send Test WhatsApp Notification
            if path == '/api/admin/whatsapp/test':
                if not self._require_auth('admin'):
                    return
                recipient = body.get('recipient')
                res = send_test_whatsapp(recipient)
                return self._send_json(res)

            # Public Admin Password Reset from Login Screen
            if path == '/api/admin/reset-password':
                admin_email = body.get('email', '')
                current_pw = body.get('current_password', '')
                new_pw = body.get('new_password', '')
                if not current_pw or not new_pw:
                    return self._send_error("Current password and new password are required.")
                try:
                    res = reset_admin_password_public(admin_email, current_pw, new_pw)
                    return self._send_json(res)
                except ValueError as ve:
                    return self._send_error(str(ve))

            return self._send_error(f"POST API endpoint not found: {path}", 404)

        except Exception as e:
            import traceback
            traceback.print_exc()
            return self._send_error(f"Internal error: {str(e)}", 500)

class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    """Multi-threaded HTTP server capable of serving multiple concurrent requests."""
    daemon_threads = True
    allow_reuse_address = True

def run_server(port=PORT, host=HOST):
    """Initialize database, seed default data, and start multi-threaded HTTP server."""
    print("=" * 60)
    print("🌾 LAKSHMI STORE - TAMIL NADU DEPARTMENTAL STORE PLATFORM")
    print("=" * 60)
    init_db()
    seed_database()
    expand_catalog()
    restore_orders_from_supabase()
    
    server_address = (host, port)
    httpd = ThreadedHTTPServer(server_address, LakshmiStoreHandler)
    print(f"\n🚀 Server running at: http://{host}:{port}/")
    print(f"🛒 Customer Storefront : http://{host}:{port}/")
    print(f"👑 Admin Dashboard    : http://{host}:{port}/admin")
    print(f"🔐 Default Admin Email : {ADMIN_EMAIL}")
    print(f"🔑 Default Admin Pass  : {ADMIN_PASSWORD}")
    print("\nPress Ctrl+C to stop the server.\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server gracefully...")
        httpd.shutdown()

if __name__ == '__main__':
    from backend.config import ADMIN_EMAIL, ADMIN_PASSWORD
    run_server()
