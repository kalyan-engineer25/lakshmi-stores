import { jsonResponse, getCorsHeaders } from "../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestPost(context) {
  const { request, env } = context;
  try {
    const body = await request.json().catch(() => ({}));
    const email = (body.email || "").trim().toLowerCase();
    const password = body.password || "";

    const adminEmail = (env.ADMIN_EMAIL || "admin@lakshmistore.in").toLowerCase();
    const adminPass = env.ADMIN_PASSWORD || "LakshmiAdmin@2026";

    if (email === adminEmail && password === adminPass) {
      const token = `cf-adm-${crypto.randomUUID()}`;
      return jsonResponse({
        success: true,
        user: {
          id: "admin-owner-001",
          email: adminEmail,
          full_name: env.ADMIN_NAME || "Lakshmi Store Administrator",
          role: "admin"
        },
        session: {
          token,
          expires_at: new Date(Date.now() + 7 * 24 * 3600 * 1000).toISOString()
        }
      });
    }

    return jsonResponse({ error: "Invalid admin email or password." }, 401);
  } catch (err) {
    return jsonResponse({ error: err.message }, 500);
  }
}
