import { jsonResponse, getCorsHeaders } from "./_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestGet() {
  return jsonResponse([
    { id: "fest-pongal", name: "Pongal Thirunaal Special", tamil_name: "பொங்கல் திருநாள் சிறப்பு", slug: "pongal", banner_image: "https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=1200&q=80" },
    { id: "fest-diwali", name: "Deepavali Thirunaal Special", tamil_name: "தீபாவளி பண்டிகை சிறப்பு", slug: "deepavali", banner_image: "https://images.unsplash.com/photo-1577083552431-6e5fd01aa342?auto=format&fit=crop&w=1200&q=80" }
  ]);
}
