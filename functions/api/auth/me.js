import { jsonResponse, getCorsHeaders } from "../../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestGet(context) {
  const authHeader = context.request.headers.get("Authorization") || "";
  const token = authHeader.replace(/^Bearer\s+/i, "").trim();

  if (!token) {
    return jsonResponse({ error: "Unauthorized" }, 401);
  }

  return jsonResponse({
    id: "usr-active",
    email: "customer@lakshmistore.in",
    full_name: "Valued Customer",
    role: "customer"
  });
}
