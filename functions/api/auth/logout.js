import { jsonResponse, getCorsHeaders } from "../../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestPost() {
  return jsonResponse({ success: true, message: "Logged out successfully." });
}
