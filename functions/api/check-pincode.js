import { jsonResponse, getCorsHeaders } from "./_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestPost(context) {
  try {
    const body = await context.request.json().catch(() => ({}));
    const pin = String(body.pin_code || "").trim();

    if (!pin || pin.length !== 6 || !/^\d{6}$/.test(pin)) {
      return jsonResponse({ serviceable: false, message: "Please enter a valid 6-digit Indian PIN code." });
    }

    const pinNum = parseInt(pin, 10);
    // Tamil Nadu pincodes start with 600001 through 643253
    if (pinNum >= 600001 && pinNum <= 643253) {
      return jsonResponse({
        serviceable: true,
        pin_code: pin,
        state: "Tamil Nadu",
        estimated_delivery: "Same Day / Next Morning Express",
        message: "✓ Delivery available in your area across Tamil Nadu!"
      });
    }

    return jsonResponse({
      serviceable: false,
      pin_code: pin,
      message: "Currently we only deliver within Tamil Nadu (PIN codes 600001 - 643253)."
    });
  } catch (err) {
    return jsonResponse({ serviceable: false, error: err.message }, 500);
  }
}
