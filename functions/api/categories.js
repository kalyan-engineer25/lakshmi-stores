import { jsonResponse, getCorsHeaders, getSupabaseHeaders, getSupabaseUrl } from "./_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestGet(context) {
  const env = context.env;
  const supabaseUrl = getSupabaseUrl(env);

  if (supabaseUrl) {
    try {
      const resp = await fetch(`${supabaseUrl}/rest/v1/categories?select=*&order=display_order.asc`, {
        headers: getSupabaseHeaders(env)
      });
      if (resp.ok) {
        const data = await resp.json();
        if (data && data.length) return jsonResponse(data);
      }
    } catch (_) {}
  }

  // Fallback category catalog
  return jsonResponse([
    { id: "cat-rice", name: "Rice & Grains", tamil_name: "அரிசி மற்றும் தானியங்கள்", slug: "rice-and-grains", icon: "🌾" },
    { id: "cat-dal", name: "Dals & Pulses", tamil_name: "பருப்பு வகைகள்", slug: "dals-and-pulses", icon: "🥣" },
    { id: "cat-oil", name: "Cold-Pressed Oils & Ghee", tamil_name: "மரச்செக்கு எண்ணெய் & நெய்", slug: "cold-pressed-oils-and-ghee", icon: "🫒" },
    { id: "cat-masala", name: "Spices & Masalas", tamil_name: "மசாலா பொருட்கள்", slug: "spices-and-masalas", icon: "🌶️" },
    { id: "cat-veg", name: "Fresh Vegetables", tamil_name: "பச்சை காய்கறிகள்", slug: "fresh-vegetables", icon: "🥦" },
    { id: "cat-fruits", name: "Fresh Fruits", tamil_name: "பழ வகைகள்", slug: "fresh-fruits", icon: "🍎" },
    { id: "cat-dairy", name: "Dairy & Eggs", tamil_name: "பால் & முட்டை", slug: "dairy-and-eggs", icon: "🥛" },
    { id: "cat-snacks", name: "Traditional Snacks", tamil_name: "பாரம்பரிய தின்பண்டங்கள்", slug: "traditional-snacks", icon: "🥨" },
    { id: "cat-beverages", name: "Beverages & Filter Coffee", tamil_name: "பானங்கள் & ஃபில்டர் காபி", slug: "beverages", icon: "☕" },
    { id: "cat-pooja", name: "Pooja Needs", tamil_name: "பூஜை பொருட்கள்", slug: "pooja-needs", icon: "🪔" },
    { id: "cat-cleaning", name: "Cleaning & Household", tamil_name: "சுத்தப்படுத்தும் பொருட்கள்", slug: "cleaning-and-household", icon: "🧹" },
    { id: "cat-festivals", name: "Festival Specials", tamil_name: "பண்டிகை சிறப்பு பொருட்கள்", slug: "festival-specials", icon: "✨" },
    { id: "cat-sports", name: "Sports & Fitness", tamil_name: "விளையாட்டு பொருட்கள்", slug: "sports-and-fitness", icon: "🏸" }
  ]);
}
