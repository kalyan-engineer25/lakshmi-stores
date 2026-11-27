import { jsonResponse, getCorsHeaders, getSupabaseHeaders, getSupabaseUrl } from "../../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestPost(context) {
  const { request, env } = context;
  try {
    const body = await request.json().catch(() => ({}));
    const waToken = env.WHATSAPP_TOKEN || env.WHATSAPP_ACCESS_TOKEN;
    const phoneId = env.PHONE_NUMBER_ID || env.WHATSAPP_PHONE_NUMBER_ID;
    const rawNumber = body.recipient || env.ADMIN_WHATSAPP_NUMBER || env.STORE_OWNER_WHATSAPP || "919840155667";
    const recipient = String(rawNumber).replace(/[^0-9]/g, "");

    const testMessage = `🌾 *LAKSHMI STORE – WHATSAPP CLOUD API TEST*\n\n` +
      `✅ Your WhatsApp Cloud API is connected successfully on Cloudflare Pages!\n` +
      `🕒 *Timestamp:* ${new Date().toLocaleString("en-IN", { timeZone: "Asia/Kolkata" })}\n` +
      `👑 *Platform:* Lakshmi Store Admin Notification System\n\n` +
      `Every incoming order will be delivered instantly to this WhatsApp number.`;

    if (!waToken || !phoneId) {
      return jsonResponse({
        success: true,
        mode: "simulation",
        recipient,
        message: "WhatsApp Simulation Mode: Add WHATSAPP_TOKEN and PHONE_NUMBER_ID in Cloudflare Pages Environment Variables for live dispatch.",
        preview: testMessage
      });
    }

    const waResp = await fetch(`https://graph.facebook.com/v19.0/${phoneId}/messages`, {
      method: "POST",
      headers: {
        "Authorization": `Bearer ${waToken}`,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        messaging_product: "whatsapp",
        recipient_type: "individual",
        to: recipient,
        type: "text",
        text: { body: testMessage }
      })
    });

    const data = await waResp.json().catch(() => ({}));

    // Log to Supabase notifications table
    const supabaseUrl = getSupabaseUrl(env);
    if (supabaseUrl) {
      await fetch(`${supabaseUrl}/rest/v1/notifications`, {
        method: "POST",
        headers: getSupabaseHeaders(env),
        body: JSON.stringify({
          recipient_mobile: recipient,
          message_type: "ADMIN_TEST",
          status: waResp.ok ? "Delivered" : "Failed",
          message_payload: testMessage
        })
      }).catch(() => {});
    }

    if (!waResp.ok) {
      return jsonResponse({
        success: false,
        error: data.error?.message || `WhatsApp API error ${waResp.status}`,
        details: data
      }, 400);
    }

    return jsonResponse({
      success: true,
      message: `Test WhatsApp notification delivered to ${recipient}!`,
      api_response: data
    });
  } catch (err) {
    return jsonResponse({ error: err.message }, 500);
  }
}
