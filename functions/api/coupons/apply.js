import { jsonResponse, getCorsHeaders } from "../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestPost(context) {
  try {
    const body = await context.request.json().catch(() => ({}));
    const code = String(body.code || "").trim().toUpperCase();
    const subtotal = parseFloat(body.subtotal || 0);

    const coupons = {
      VANAKKAM10: { min: 299, pct: 10, max: 100, desc: "10% off for Tamil Nadu families" },
      PONGAL15: { min: 599, pct: 15, max: 200, desc: "15% off Festival Special" },
      FREESHIP: { min: 299, pct: 0, fixed: 40, desc: "Free delivery coupon" }
    };

    const c = coupons[code];
    if (!c) {
      return jsonResponse({ valid: false, message: "Invalid coupon code." }, 400);
    }

    if (subtotal < c.min) {
      return jsonResponse({ valid: false, message: `Minimum cart value of ₹${c.min} required for this coupon.` }, 400);
    }

    let discount = 0;
    if (c.pct > 0) {
      discount = Math.min((subtotal * c.pct) / 100, c.max);
    } else if (c.fixed) {
      discount = c.fixed;
    }

    return jsonResponse({
      valid: true,
      code,
      discount_amount: Math.round(discount * 100) / 100,
      description: c.desc,
      message: `Coupon '${code}' applied successfully! Saved ₹${discount.toFixed(2)}`
    });
  } catch (err) {
    return jsonResponse({ valid: false, error: err.message }, 500);
  }
}
