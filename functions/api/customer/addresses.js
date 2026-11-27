import { jsonResponse, getCorsHeaders } from "../../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestGet() {
  return jsonResponse([]);
}

export async function onRequestPost(context) {
  const body = await context.request.json().catch(() => ({}));
  return jsonResponse({ success: true, message: "Address saved.", address: body });
}
