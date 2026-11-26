import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / '.env'

def load_env():
    """Load key-value pairs from .env if present without external dependencies."""
    if ENV_FILE.exists():
        with open(ENV_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                k, v = line.split('=', 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k not in os.environ:
                    os.environ[k] = v

load_env()

PORT = int(os.environ.get('PORT', 8000))
HOST = os.environ.get('HOST', '0.0.0.0')
SECRET_KEY = os.environ.get('SECRET_KEY', 'lakshmi_store_super_secret_tamizhnadu_2026_key')

ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@lakshmistore.in')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'LakshmiAdmin@2026')
ADMIN_NAME = os.environ.get('ADMIN_NAME', 'Store Administrator')
ADMIN_MOBILE = os.environ.get('ADMIN_MOBILE', '+91 98401 55667')

STORE_NAME = os.environ.get('STORE_NAME', 'LAKSHMI STORE')
STORE_TAGLINE = os.environ.get('STORE_TAGLINE', 'Everything Your Home Needs')
STORE_PHONE = os.environ.get('STORE_PHONE', '+91 44 2814 1008')
STORE_EMAIL = os.environ.get('STORE_EMAIL', 'support@lakshmistore.in')
STORE_ADDRESS = os.environ.get('STORE_ADDRESS', 'No. 42, South Mada Street, Mylapore, Chennai, Tamil Nadu - 600004')
STORE_OWNER_WHATSAPP = os.environ.get('STORE_OWNER_WHATSAPP', '+919840155667')

# WhatsApp Business Cloud API settings
WHATSAPP_API_URL = os.environ.get('WHATSAPP_API_URL', 'https://graph.facebook.com/v19.0')
WHATSAPP_PHONE_NUMBER_ID = os.environ.get('PHONE_NUMBER_ID') or os.environ.get('WHATSAPP_PHONE_NUMBER_ID', '')
WHATSAPP_ACCESS_TOKEN = os.environ.get('WHATSAPP_TOKEN') or os.environ.get('WHATSAPP_ACCESS_TOKEN', '')
WHATSAPP_TEMPLATE_NAME = os.environ.get('WHATSAPP_TEMPLATE_NAME', 'lakshmi_order_receipt')
STORE_OWNER_WHATSAPP = os.environ.get('ADMIN_WHATSAPP_NUMBER') or os.environ.get('STORE_OWNER_WHATSAPP', '919840155667')

# Supabase PostgreSQL Configuration
SUPABASE_URL = os.environ.get('SUPABASE_URL', '')
SUPABASE_ANON_KEY = os.environ.get('SUPABASE_ANON_KEY', '')
SUPABASE_SERVICE_ROLE_KEY = os.environ.get('SUPABASE_SERVICE_ROLE_KEY', '')

# Delivery & Tax defaults
FREE_DELIVERY_THRESHOLD = float(os.environ.get('FREE_DELIVERY_THRESHOLD', 499.0))
DEFAULT_DELIVERY_FEE = float(os.environ.get('DEFAULT_DELIVERY_FEE', 40.0))

DB_PATH = BASE_DIR / 'backend' / 'lakshmi_store.db'
