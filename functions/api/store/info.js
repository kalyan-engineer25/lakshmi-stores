import { jsonResponse, getCorsHeaders } from "../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestGet(context) {
  const env = context.env;
  return jsonResponse({
    name: env.STORE_NAME || "LAKSHMI STORE",
    tagline: env.STORE_TAGLINE || "Everything Your Home Needs",
    phone: env.STORE_PHONE || "+91 44 2814 1008",
    email: env.STORE_EMAIL || "support@lakshmistore.in",
    address: env.STORE_ADDRESS || "No. 42, South Mada Street, Mylapore, Chennai, Tamil Nadu - 600004",
    whatsapp: env.ADMIN_WHATSAPP_NUMBER || env.STORE_OWNER_WHATSAPP || "919840155667",
    free_delivery_threshold: parseFloat(env.FREE_DELIVERY_THRESHOLD || "499.0"),
    delivery_fee: parseFloat(env.DEFAULT_DELIVERY_FEE || "40.0"),
    supabase_url: env.SUPABASE_URL || "",
    supabase_anon_key: env.SUPABASE_ANON_KEY || ""
  });
}
