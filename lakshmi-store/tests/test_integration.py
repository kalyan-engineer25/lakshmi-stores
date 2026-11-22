import sys
import threading
import time
import urllib.request
import json
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from backend.server import ThreadedHTTPServer, LakshmiStoreHandler
from backend.database import init_db
from backend.seed_data import seed_database

def run_integration_tests():
    init_db()
    seed_database()

    PORT = 8099
    server = ThreadedHTTPServer(('127.0.0.1', PORT), LakshmiStoreHandler)
    t = threading.Thread(target=server.serve_forever)
    t.daemon = True
    t.start()
    time.sleep(1)

    def get(path, headers=None):
        req = urllib.request.Request(f'http://127.0.0.1:{PORT}{path}', headers=headers or {})
        with urllib.request.urlopen(req) as resp:
            return resp.status, resp.read().decode('utf-8')

    def post(path, data, token=None):
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['Authorization'] = f'Bearer {token}'
        req = urllib.request.Request(
            f'http://127.0.0.1:{PORT}{path}',
            data=json.dumps(data).encode('utf-8'),
            headers=headers,
            method='POST'
        )
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode('utf-8'))

    print("[TEST 1] Testing Customer Storefront HTML...")
    st, html = get('/')
    assert st == 200 and 'LAKSHMI STORE' in html
    print("✓ Storefront HTML served successfully (200 OK)")

    print("[TEST 2] Testing Admin Portal HTML...")
    st, html = get('/admin')
    assert st == 200 and 'Admin Control Portal' in html
    print("✓ Admin Portal HTML served successfully (200 OK)")

    print("[TEST 3] Testing Categories API...")
    st, raw = get('/api/categories')
    cats = json.loads(raw)
    assert len(cats) == 26
    print(f"✓ Categories API returned {len(cats)} categories (200 OK)")

    print("[TEST 4] Testing Live Search API...")
    st, raw = get('/api/search?q=toor')
    results = json.loads(raw)
    assert len(results) > 0
    print(f"✓ Live Search returned {len(results)} items for query 'toor'")

    print("[TEST 5] Testing Admin Login & Overview...")
    st, login_res = post('/api/admin/login', {'email': 'admin@lakshmistore.in', 'password': 'LakshmiAdmin@2026'})
    admin_token = login_res['session']['token']
    st, raw_overview = get('/api/admin/overview', headers={'Authorization': f'Bearer {admin_token}'})
    overview_data = json.loads(raw_overview)
    assert 'total_sales' in overview_data
    print(f"✓ Admin authenticated! Total orders in DB: {overview_data['total_orders']}")

    print("[TEST 6] Testing Customer Order Placement & Automatic WhatsApp Notification...")
    order_payload = {
        'customer_name': 'Karthik Raja',
        'customer_mobile': '+91 98401 99887',
        'customer_email': 'karthik@example.com',
        'delivery_address': 'Plot 45, Gandhi Nagar, Adyar, Chennai',
        'pin_code': '600020',
        'delivery_instructions': 'Leave with security',
        'payment_method': 'COD',
        'items': [{'variant_id': 'prod-udhayam-toor-var-2', 'quantity': 1}]
    }
    st, order_res = post('/api/orders', order_payload)
    assert order_res['success'] is True
    print(f"✓ Order placed successfully! Order ID: {order_res['order_number']}, WhatsApp: {order_res['whatsapp_notification']['mode']}")

    server.shutdown()
    print("\n🎉 ALL 6 END-TO-END INTEGRATION TESTS PASSED PERFECTLY!")

if __name__ == '__main__':
    run_integration_tests()
