import { jsonResponse, getCorsHeaders, getSupabaseHeaders, getSupabaseUrl } from "../../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestPost(context) {
  const { request, env } = context;
  try {
    const body = await request.json().catch(() => ({}));
    const email = (body.email || "").trim().toLowerCase();
    const fullName = (body.full_name || "").trim();
    const mobile = (body.mobile_number || "").trim();
    const password = body.password || "";

    if (!email || !password || !fullName || !mobile) {
      return jsonResponse({ error: "All fields are required (Name, Email, Mobile, Password)." }, 400);
    }

    const userId = crypto.randomUUID();
    const token = `usr-${crypto.randomUUID()}`;
    const supabaseUrl = getSupabaseUrl(env);
    const supabaseHeaders = getSupabaseHeaders(env);

    if (supabaseUrl) {
      // 1. Supabase Auth Signup
      try {
        await fetch(`${supabaseUrl}/auth/v1/signup`, {
          method: "POST",
          headers: supabaseHeaders,
          body: JSON.stringify({
            email,
            password,
            data: { full_name: fullName, mobile_number: mobile }
          })
        });
      } catch (e) {
        console.warn("Supabase Auth signup notice:", e);
      }

      // 2. Insert into profiles table
      try {
        await fetch(`${supabaseUrl}/rest/v1/profiles`, {
          method: "POST",
          headers: supabaseHeaders,
          body: JSON.stringify({
            id: userId,
            email,
            full_name: fullName,
            phone_number: mobile,
            role: "customer"
          })
        });
      } catch (e) {
        console.warn("Supabase profile insert notice:", e);
      }
    }

    return jsonResponse({
      success: true,
      user: {
        id: userId,
        email,
        full_name: fullName,
        mobile_number: mobile,
        role: "customer"
      },
      session: {
        token,
        expires_at: new Date(Date.now() + 30 * 24 * 3600 * 1000).toISOString()
      },
      message: "Customer account registered successfully!"
    }, 201);
  } catch (err) {
    return jsonResponse({ error: err.message }, 500);
  }
}
