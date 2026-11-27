import { jsonResponse, getCorsHeaders, getSupabaseHeaders, getSupabaseUrl } from "../../../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestPost(context) {
  const { request, params, env } = context;
  const orderId = params.id;
  try {
    const body = await request.json().catch(() => ({}));
    const newStatus = body.status;
    const allowed = ['New', 'Accepted', 'Packed', 'Out for Delivery', 'Delivered', 'Cancelled'];
    if (!allowed.includes(newStatus)) {
      return jsonResponse({ error: `Invalid status. Must be one of: ${allowed.join(', ')}` }, 400);
    }

    const supabaseUrl = getSupabaseUrl(env);
    if (supabaseUrl) {
      await fetch(`${supabaseUrl}/rest/v1/orders?id=eq.${orderId}`, {
        method: "PATCH",
        headers: getSupabaseHeaders(env),
        body: JSON.stringify({ status: newStatus, updated_at: new Date().toISOString() })
      });
    }

    return jsonResponse({ message: `Order status updated to '${newStatus}'!` });
  } catch (err) {
    return jsonResponse({ error: err.message }, 500);
  }
}
