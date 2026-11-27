import { jsonResponse, getCorsHeaders, getSupabaseHeaders, getSupabaseUrl } from "../_supabase.js";

export async function onRequestOptions() {
  return new Response(null, { headers: getCorsHeaders() });
}

export async function onRequestGet(context) {
  const env = context.env;
  const supabaseUrl = getSupabaseUrl(env);
  const supabaseHeaders = getSupabaseHeaders(env);

  let totalSales = 0;
  let totalOrders = 0;
  let newOrders = 0;
  let deliveredOrders = 0;
  let totalProducts = 0;
  let recentOrders = [];

  if (supabaseUrl) {
    try {
      // 1. Fetch Orders from Supabase
      const ordersResp = await fetch(`${supabaseUrl}/rest/v1/orders?select=*&order=created_at.desc`, {
        headers: supabaseHeaders
      });
      if (ordersResp.ok) {
        const orders = await ordersResp.json();
        totalOrders = orders.length;
        orders.forEach(o => {
          totalSales += parseFloat(o.grand_total || 0);
          if (o.status === "New") newOrders++;
          if (o.status === "Delivered") deliveredOrders++;
        });
        recentOrders = orders.slice(0, 10);
      }

      // 2. Fetch Products Count
      const prodResp = await fetch(`${supabaseUrl}/rest/v1/products?select=id`, {
        headers: supabaseHeaders
      });
      if (prodResp.ok) {
        const prods = await prodResp.json();
        totalProducts = prods.length;
      }
    } catch (e) {
      console.warn("Supabase overview fetch notice:", e);
    }
  }

  return jsonResponse({
    total_sales: Math.round(totalSales * 100) / 100,
    total_orders: totalOrders,
    new_orders: newOrders,
    delivered_orders: deliveredOrders,
    cancelled_orders: 0,
    total_products: totalProducts || 24,
    low_stock_count: 0,
    total_customers: 1,
    recent_orders: recentOrders
  });
}
