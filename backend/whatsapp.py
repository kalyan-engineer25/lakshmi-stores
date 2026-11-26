import json
import uuid
import urllib.request
import urllib.error
from datetime import datetime, timezone
from backend.config import (
    WHATSAPP_API_URL,
    WHATSAPP_PHONE_NUMBER_ID,
    WHATSAPP_ACCESS_TOKEN,
    STORE_OWNER_WHATSAPP,
    STORE_NAME
)
from backend.database import execute, query_one

def format_order_whatsapp_message(order: dict, items: list) -> str:
    """
    Format standard WhatsApp order notification message for the store owner.
    """
    order_num = order.get('order_number', 'LS1001')
    cust_name = order.get('customer_name', 'Valued Customer')
    cust_mobile = order.get('customer_mobile', 'N/A')
    delivery_addr = order.get('delivery_address', 'N/A')
    pin_code = order.get('pin_code', '')
    if pin_code and pin_code not in delivery_addr:
        delivery_addr += f" - {pin_code}"
    
    products_lines = []
    for it in items:
        p_name = it.get('product_name', 'Item')
        v_name = it.get('variant_name', '')
        qty = it.get('quantity', 1)
        price = it.get('price', 0)
        tot = it.get('total', price * qty)
        spec = f" ({v_name})" if v_name else ""
        products_lines.append(f"• {p_name}{spec} - Qty: {qty} - ₹{tot:,.2f}")
    
    products_text = "\n".join(products_lines)
    subtotal = float(order.get('subtotal', 0))
    discount = float(order.get('discount', 0))
    del_charge = float(order.get('delivery_charge', 0))
    grand_total = float(order.get('grand_total', 0))
    payment_method = order.get('payment_method', 'COD')
    
    created_raw = order.get('created_at', datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S'))
    try:
        dt = datetime.fromisoformat(created_raw.replace('Z', ''))
        order_date_str = dt.strftime('%d %b %Y, %I:%M %p')
    except Exception:
        order_date_str = str(created_raw)
    
    del_str = f"₹{del_charge:.2f}" if del_charge > 0 else "FREE Delivery"
    discount_str = f"\nDiscount: -₹{discount:.2f}" if discount > 0 else ""

    message = (
        f"🌾 *{STORE_NAME} – NEW ORDER*\n\n"
        f"📋 *Order ID:* {order_num}\n"
        f"👤 *Customer Name:* {cust_name}\n"
        f"📱 *Mobile:* {cust_mobile}\n"
        f"📍 *Delivery Address:* {delivery_addr}\n\n"
        f"🛒 *Products:*\n{products_text}\n\n"
        f"💵 *Subtotal:* ₹{subtotal:,.2f}{discount_str}\n"
        f"🚚 *Delivery Charges:* {del_str}\n"
        f"💳 *Grand Total:* ₹{grand_total:,.2f}\n"
        f"🏷️ *Payment Method:* {payment_method}\n"
        f"🕒 *Order Date:* {order_date_str}\n\n"
        f"✨ *Action:* Please log in to your LAKSHMI STORE Admin Dashboard to process this order."
    )
    return message

def send_whatsapp_order_notification(order: dict, items: list) -> dict:
    """
    Send official WhatsApp Business Cloud API notification to the store owner.
    Logs result to notifications table. Resilient: never crashes caller.
    """
    notif_id = str(uuid.uuid4())
    recipient = STORE_OWNER_WHATSAPP
    message_text = format_order_whatsapp_message(order, items)
    title = f"New Order {order.get('order_number')}"
    order_id = order.get('id')
    # Ensure foreign key validity if order exists in DB
    existing_order = query_one("SELECT id FROM orders WHERE id = ?", (order_id,)) if order_id else None
    valid_order_id = order_id if existing_order else None

    # Format recipient to strict Meta Cloud API requirement: 91XXXXXXXXXX (digits only)
    clean_recipient = "".join(filter(str.isdigit, recipient))
    if clean_recipient.startswith("0"):
        clean_recipient = "91" + clean_recipient[1:]
    elif len(clean_recipient) == 10:
        clean_recipient = "91" + clean_recipient

    # If WhatsApp credentials are not configured, log simulation/readiness
    if not WHATSAPP_ACCESS_TOKEN or not WHATSAPP_PHONE_NUMBER_ID:
        log_msg = (
            f"[WhatsApp Cloud API Ready] WHATSAPP_TOKEN or PHONE_NUMBER_ID not set in environment. "
            f"Notification formatted for recipient: {clean_recipient}"
        )
        execute(
            """INSERT INTO notifications (id, type, recipient, title, message, status, error_message, related_order_id)
               VALUES (?, 'whatsapp', ?, ?, ?, 'Sent', ?, ?)""",
            (notif_id, clean_recipient, title, message_text, "Logged in simulation/ready mode", valid_order_id)
        )
        return {
            "success": True,
            "mode": "simulation",
            "message": log_msg,
            "recipient": clean_recipient,
            "formatted_message": message_text
        }

    # Prepare official WhatsApp Business Cloud API payload
    endpoint = f"{WHATSAPP_API_URL}/{WHATSAPP_PHONE_NUMBER_ID}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": clean_recipient,
        "type": "text",
        "text": {
            "preview_url": False,
            "body": message_text
        }
    }

    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode('utf-8'),
        headers={
            "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            resp_body = resp.read().decode('utf-8')
            resp_json = json.loads(resp_body) if resp_body else {}
            execute(
                """INSERT INTO notifications (id, type, recipient, title, message, status, error_message, related_order_id)
                   VALUES (?, 'whatsapp', ?, ?, ?, 'Sent', NULL, ?)""",
                (notif_id, clean_recipient, title, message_text, valid_order_id)
            )
            # Update order record
            if valid_order_id:
                execute("UPDATE orders SET whatsapp_notified = 1 WHERE id = ?", (valid_order_id,))
            print(f"[WhatsApp Success]: Sent message to {clean_recipient}")
            return {"success": True, "mode": "live", "response": resp_json}
    except urllib.error.HTTPError as e:
        err_msg = e.read().decode('utf-8')
        print(f"[WhatsApp Error HTTP {e.code}]: {err_msg}")
        execute(
            """INSERT INTO notifications (id, type, recipient, title, message, status, error_message, related_order_id)
               VALUES (?, 'whatsapp', ?, ?, ?, 'Failed', ?, ?)""",
            (notif_id, clean_recipient, title, message_text, f"HTTP {e.code}: {err_msg}", valid_order_id)
        )
        return {"success": False, "error": f"HTTP {e.code}: {err_msg}"}
    except Exception as e:
        print(f"[WhatsApp Error]: {str(e)}")
        execute(
            """INSERT INTO notifications (id, type, recipient, title, message, status, error_message, related_order_id)
               VALUES (?, 'whatsapp', ?, ?, ?, 'Failed', ?, ?)""",
            (notif_id, clean_recipient, title, message_text, str(e), valid_order_id)
        )
        return {"success": False, "error": str(e)}

def send_test_whatsapp(custom_recipient: str = None) -> dict:
    """
    Dispatch a test WhatsApp notification to verify Meta Cloud API token & phone number ID.
    """
    recipient = custom_recipient or STORE_OWNER_WHATSAPP
    clean_recipient = "".join(filter(str.isdigit, recipient))
    if clean_recipient.startswith("0"):
        clean_recipient = "91" + clean_recipient[1:]
    elif len(clean_recipient) == 10:
        clean_recipient = "91" + clean_recipient

    notif_id = str(uuid.uuid4())
    title = "WhatsApp API Diagnostic Test"
    timestamp = datetime.now().strftime('%d %b %Y, %I:%M %p')
    test_msg = (
        f"🌾 *LAKSHMI STORE – WHATSAPP CLOUD API TEST*\n\n"
        f"✅ Connection verified successfully!\n"
        f"📱 *Phone Number ID:* {WHATSAPP_PHONE_NUMBER_ID or 'Not Set'}\n"
        f"🕒 *Tested At:* {timestamp}\n\n"
        f"Your store backend is configured to send real-time order alerts to this WhatsApp number: *{clean_recipient}*."
    )

    if not WHATSAPP_ACCESS_TOKEN or not WHATSAPP_PHONE_NUMBER_ID:
        execute(
            """INSERT INTO notifications (id, type, recipient, title, message, status, error_message)
               VALUES (?, 'whatsapp_test', ?, ?, ?, 'Simulation', 'Missing WHATSAPP_TOKEN or PHONE_NUMBER_ID')""",
            (notif_id, clean_recipient, title, test_msg)
        )
        return {
            "success": False,
            "mode": "simulation",
            "message": "WHATSAPP_TOKEN or PHONE_NUMBER_ID is missing in environment variables. Please add them in Render Dashboard.",
            "recipient": clean_recipient
        }

    endpoint = f"{WHATSAPP_API_URL}/{WHATSAPP_PHONE_NUMBER_ID}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": clean_recipient,
        "type": "text",
        "text": {
            "preview_url": False,
            "body": test_msg
        }
    }

    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode('utf-8'),
        headers={
            "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            resp_body = resp.read().decode('utf-8')
            resp_json = json.loads(resp_body) if resp_body else {}
            execute(
                """INSERT INTO notifications (id, type, recipient, title, message, status)
                   VALUES (?, 'whatsapp_test', ?, ?, ?, 'Sent')""",
                (notif_id, clean_recipient, title, test_msg)
            )
            return {"success": True, "recipient": clean_recipient, "response": resp_json}
    except urllib.error.HTTPError as e:
        err_msg = e.read().decode('utf-8')
        execute(
            """INSERT INTO notifications (id, type, recipient, title, message, status, error_message)
               VALUES (?, 'whatsapp_test', ?, ?, ?, 'Failed', ?)""",
            (notif_id, clean_recipient, title, test_msg, f"HTTP {e.code}: {err_msg}")
        )
        return {"success": False, "error": f"HTTP {e.code}: {err_msg}"}
    except Exception as e:
        execute(
            """INSERT INTO notifications (id, type, recipient, title, message, status, error_message)
               VALUES (?, 'whatsapp_test', ?, ?, ?, 'Failed', ?)""",
            (notif_id, clean_recipient, title, test_msg, str(e))
        )
        return {"success": False, "error": str(e)}
