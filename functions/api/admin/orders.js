import { jsonResponse, getCorsHeaders, getSupabaseHeaders, getSupabaseUrl } from "../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestGet(context) {
  const env = context.env;
  const supabaseUrl = getSupabaseUrl(env);
  const supabaseHeaders = getSupabaseHeaders(env);

  if (!supabaseUrl) {
    return jsonResponse([]);
  }

  try {
    const url = new URL(context.request.url);
    const status = url.searchParams.get("status");

    let queryUrl = `${supabaseUrl}/rest/v1/orders?select=*,order_items(*)&order=created_at.desc`;
    if (status) {
      queryUrl += `&status=eq.${encodeURIComponent(status)}`;
    }

    const resp = await fetch(queryUrl, { headers: supabaseHeaders });
    if (!resp.ok) {
      return jsonResponse([]);
    }
    const orders = await resp.json();
    const formatted = orders.map(o => ({
      ...o,
      items: o.order_items || []
    }));
    return jsonResponse(formatted);
  } catch (err) {
    return jsonResponse({ error: err.message }, 500);
  }
}
