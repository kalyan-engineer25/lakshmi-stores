import { jsonResponse, getCorsHeaders, getSupabaseHeaders, getSupabaseUrl } from "./_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestPost(context) {
  const { request, env } = context;
  try {
    const body = await request.json();
    const items = body.items || [];
    if (!items.length) {
      return jsonResponse({ error: "Your shopping cart is empty." }, 400);
    }

    const custName = (body.customer_name || "").trim();
    const custMobile = (body.customer_mobile || "").trim();
    const deliveryAddress = (body.delivery_address || "").trim();
    const pinCode = String(body.pin_code || "").trim();

    if (!custName || !custMobile || !deliveryAddress || !pinCode) {
      return jsonResponse({ error: "Customer name, mobile number, delivery address, and PIN code are required." }, 400);
    }

    const orderId = crypto.randomUUID();
    const orderSeq = Math.floor(1000 + Math.random() * 9000);
    const orderNumber = `LS${orderSeq}`;

    let subtotal = 0;
    const itemDetails = items.map(item => {
      const price = parseFloat(item.price || item.selling_price || 0);
      const qty = parseInt(item.quantity || 1, 10);
      const total = price * qty;
      subtotal += total;
      return {
        product_id: item.product_id || null,
        variant_id: item.variant_id || null,
        product_name: item.product_name || item.name || "Item",
        variant_name: item.variant_name || "Standard",
        price,
        quantity: qty,
        total
      };
    });

    const threshold = parseFloat(env.FREE_DELIVERY_THRESHOLD || "499.0");
    const defaultFee = parseFloat(env.DEFAULT_DELIVERY_FEE || "40.0");
    const discount = parseFloat(body.discount || 0);
    const deliveryCharge = (subtotal - discount) >= threshold ? 0 : defaultFee;
    const grandTotal = Math.round((subtotal - discount + deliveryCharge) * 100) / 100;

    const supabaseUrl = getSupabaseUrl(env);
    const supabaseHeaders = getSupabaseHeaders(env);

    // 1. Insert into Supabase 'orders' table
    if (supabaseUrl) {
      try {
        const orderRow = {
          id: orderId,
          order_number: orderNumber,
          customer_name: custName,
          customer_mobile: custMobile,
          customer_email: body.customer_email || "",
          delivery_address: deliveryAddress,
          pin_code: pinCode,
          delivery_instructions: body.delivery_instructions || "",
          status: "New",
          subtotal,
          discount,
          coupon_code: body.coupon_code || "",
          delivery_charge: deliveryCharge,
          grand_total: grandTotal,
          payment_method: body.payment_method || "COD",
          payment_status: body.payment_method === "COD" ? "Pending" : "Paid",
          upi_ref: body.upi_ref || ""
        };

        await fetch(`${supabaseUrl}/rest/v1/orders`, {
          method: "POST",
          headers: supabaseHeaders,
          body: JSON.stringify(orderRow)
        });

        // 2. Insert order items
        const itemsRows = itemDetails.map(it => ({
          order_id: orderId,
          product_name: it.product_name,
          variant_name: it.variant_name,
          price: it.price,
          quantity: it.quantity,
          total: it.total
        }));

        await fetch(`${supabaseUrl}/rest/v1/order_items`, {
          method: "POST",
          headers: supabaseHeaders,
          body: JSON.stringify(itemsRows)
        });
      } catch (dbErr) {
        console.error("Supabase order insert warning:", dbErr);
      }
    }

    // 3. Dispatch WhatsApp Notification to Store Admin
    const waToken = env.WHATSAPP_TOKEN || env.WHATSAPP_ACCESS_TOKEN;
    const phoneId = env.PHONE_NUMBER_ID || env.WHATSAPP_PHONE_NUMBER_ID;
    const rawAdminNum = env.ADMIN_WHATSAPP_NUMBER || env.STORE_OWNER_WHATSAPP || "919840155667";
    const adminNumber = rawAdminNum.replace(/[^0-9]/g, "");

    let whatsappResult = { status: "simulated", mode: "Ready" };

    if (waToken && phoneId) {
      try {
        const itemsListText = itemDetails.map(i => `• ${i.product_name} (${i.variant_name}) x ${i.quantity} = ₹${i.total.toFixed(2)}`).join("\n");
        const messageText = `🌾 *LAKSHMI STORE – NEW ORDER RECEIVED!*\n\n` +
          `📋 *Order ID:* ${orderNumber}\n` +
          `👤 *Customer:* ${custName}\n` +
          `📱 *Mobile:* ${custMobile}\n` +
          `📍 *Address:* ${deliveryAddress} (PIN: ${pinCode})\n\n` +
          `🛒 *Items:*\n${itemsListText}\n\n` +
          `💵 *Subtotal:* ₹${subtotal.toFixed(2)}\n` +
          `🚚 *Delivery:* ${deliveryCharge === 0 ? "FREE" : "₹" + deliveryCharge.toFixed(2)}\n` +
          `💳 *Total Amount:* ₹${grandTotal.toFixed(2)}\n` +
          `💰 *Payment:* ${body.payment_method || "COD"}\n\n` +
          `⚡ *Packed with care at Lakshmi Store, Tamil Nadu*`;

        const waResp = await fetch(`https://graph.facebook.com/v19.0/${phoneId}/messages`, {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${waToken}`,
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            messaging_product: "whatsapp",
            recipient_type: "individual",
            to: adminNumber,
            type: "text",
            text: { body: messageText }
          })
        });

        const waData = await waResp.json().catch(() => ({}));
        whatsappResult = {
          status: waResp.ok ? "sent" : "failed",
          http_code: waResp.status,
          response: waData
        };

        // Log notification in Supabase
        if (supabaseUrl) {
          await fetch(`${supabaseUrl}/rest/v1/notifications`, {
            method: "POST",
            headers: supabaseHeaders,
            body: JSON.stringify({
              recipient_mobile: adminNumber,
              message_type: "NEW_ORDER_ALERT",
              status: waResp.ok ? "Delivered" : "Failed",
              related_order_id: orderId,
              message_payload: messageText
            })
          }).catch(() => {});
        }
      } catch (waErr) {
        console.error("WhatsApp notification error:", waErr);
        whatsappResult = { status: "error", error: waErr.message };
      }
    }

    return jsonResponse({
      success: true,
      order_id: orderId,
      order_number: orderNumber,
      grand_total: grandTotal,
      status: "New",
      whatsapp_notification: whatsappResult,
      message: `Order ${orderNumber} placed successfully! You will receive updates via WhatsApp.`
    }, 201);
  } catch (err) {
    return jsonResponse({ error: err.message || "Failed to place order" }, 500);
  }
}
