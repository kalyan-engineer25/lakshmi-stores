import { jsonResponse, getCorsHeaders, getSupabaseHeaders, getSupabaseUrl } from "../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestGet(context) {
  const env = context.env;
  const supabaseUrl = getSupabaseUrl(env);
  if (!supabaseUrl) return jsonResponse([]);
  try {
    const resp = await fetch(`${supabaseUrl}/rest/v1/notifications?select=*&order=created_at.desc&limit=50`, {
      headers: getSupabaseHeaders(env)
    });
    if (resp.ok) {
      const data = await resp.json();
      return jsonResponse(data);
    }
    return jsonResponse([]);
  } catch {
    return jsonResponse([]);
  }
}
