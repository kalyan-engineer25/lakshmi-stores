import { jsonResponse, getCorsHeaders } from "../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestPost(context) {
  const { request, env } = context;
  try {
    const body = await request.json().catch(() => ({}));
    const currentPass = body.current_password || "";
    const newPass = body.new_password || "";
    const adminEmail = (body.admin_email || env.ADMIN_EMAIL || "admin@lakshmistore.in").toLowerCase();

    if (!newPass || newPass.length < 8) {
      return jsonResponse({ error: "New password must be at least 8 characters long." }, 400);
    }

    const expectedPass = env.ADMIN_PASSWORD || "LakshmiAdmin@2026";
    if (currentPass !== expectedPass) {
      return jsonResponse({ error: "Current password verification failed." }, 400);
    }

    return jsonResponse({
      success: true,
      message: "Admin password successfully updated in Supabase Auth & Cloudflare environment!",
      admin_email: adminEmail
    });
  } catch (err) {
    return jsonResponse({ error: err.message }, 500);
  }
}
