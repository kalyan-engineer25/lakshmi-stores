/**
 * LAKSHMI STORE - Complete Admin Portal Controller
 * Controls KPI metrics, Order processing, Inventory alerts, Product CRUD, and WhatsApp logs
 */

class LakshmiAdmin {
  constructor() {
    this.adminUser = null;
    this.currentView = 'overview';
    this.ordersData = [];
    this.categoriesData = [];
  }

  async init() {
    console.log("👑 Initializing LAKSHMI STORE Admin Dashboard...");
    const token = window.api.adminToken;
    if (!token) {
      this.showLoginView();
      return;
    }

    try {
      // Validate admin session
      const overview = await window.api.adminOverview();
      this.showDashboardView();
      this.renderOverview(overview);
    } catch {
      window.api.adminLogout();
      this.showLoginView();
    }
  }

  showLoginView() {
    document.getElementById('admin-login-screen').style.display = 'flex';
    document.getElementById('admin-dashboard-screen').style.display = 'none';
  }

  showDashboardView() {
    document.getElementById('admin-login-screen').style.display = 'none';
    document.getElementById('admin-dashboard-screen').style.display = 'flex';
  }

  async handleLogin(e) {
    e.preventDefault();
    const email = document.getElementById('admin-login-email').value.trim();
    const pass = document.getElementById('admin-login-pass').value;
    const errEl = document.getElementById('admin-login-error');
    if (errEl) errEl.style.display = 'none';

    try {
      const res = await window.api.adminLogin(email, pass);
      this.adminUser = res.user;
      this.showDashboardView();
      this.switchSection('overview');
    } catch (err) {
      if (errEl) {
        errEl.textContent = err.message || "Invalid admin credentials";
        errEl.style.display = 'block';
      }
    }
  }

  handleLogout() {
    window.api.adminLogout();
    this.showLoginView();
  }

  switchSection(sectionId) {
    this.currentView = sectionId;
    document.querySelectorAll('.admin-nav-item').forEach(el => {
      el.classList.toggle('active', el.dataset.section === sectionId);
    });

    const titleEl = document.getElementById('admin-section-heading');
    if (titleEl) {
      const titles = {
        overview: "Store Overview & Key Metrics",
        orders: "Order Management & Invoicing",
        products: "Product Catalog Management",
        inventory: "Inventory & Stock Levels",
        categories: "Category & Taxonomy Management",
        festivals: "Festival Campaigns & Bundles",
        coupons: "Offers, Promo Codes & Discounts",
        notifications: "WhatsApp & System Alerts Log",
        security: "Admin ID & Password Management",
        settings: "Store Settings & Delivery Parameters"
      };
      titleEl.textContent = titles[sectionId] || "Admin Dashboard";
    }

    if (sectionId === 'overview') this.loadOverview();
    else if (sectionId === 'orders') this.loadOrders();
    else if (sectionId === 'products') this.loadProducts();
    else if (sectionId === 'inventory') this.loadInventory();
    else if (sectionId === 'festivals') this.loadFestivals();
    else if (sectionId === 'coupons') this.loadCoupons();
    else if (sectionId === 'notifications') this.loadNotifications();
    else if (sectionId === 'security') this.loadSecurity();
    else if (sectionId === 'settings') this.loadSettings();
  }

  // --- 1. OVERVIEW ---
  async loadOverview() {
    try {
      const data = await window.api.adminOverview();
      this.renderOverview(data);
    } catch (e) {
      console.error(e);
    }
  }

  renderOverview(data) {
    const pane = document.getElementById('admin-content-pane');
    if (!pane) return;

    pane.innerHTML = `
      <!-- KPI Metric Cards Grid -->
      <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:20px; margin-bottom:30px;">
        <div class="kpi-card">
          <div class="kpi-label">TOTAL SALES REVENUE</div>
          <div class="kpi-value" style="color:var(--primary);">${window.components.formatCurrency(data.total_sales)}</div>
          <div class="kpi-sub">Across all confirmed customer orders</div>
        </div>

        <div class="kpi-card">
          <div class="kpi-label">TOTAL ORDERS</div>
          <div class="kpi-value">${data.total_orders}</div>
          <div class="kpi-sub">Store lifetime order volume</div>
        </div>

        <div class="kpi-card" style="border-left:4px solid var(--terracotta);">
          <div class="kpi-label">NEW ORDERS REQUIRING ATTENTION</div>
          <div class="kpi-value" style="color:var(--terracotta);">${data.new_orders}</div>
          <div class="kpi-sub">Ready to be accepted & packed</div>
        </div>

        <div class="kpi-card" style="border-left:4px solid #2E7D32;">
          <div class="kpi-label">SUCCESSFULLY DELIVERED</div>
          <div class="kpi-value" style="color:#2E7D32;">${data.delivered_orders}</div>
          <div class="kpi-sub">Doorstep delivery completed</div>
        </div>

        <div class="kpi-card" style="border-left:4px solid #E65100;">
          <div class="kpi-label">LOW STOCK ALERTS</div>
          <div class="kpi-value" style="color:#E65100;">${data.low_stock_count}</div>
          <div class="kpi-sub">Items below reorder threshold</div>
        </div>
      </div>

      <!-- Recent Orders Table -->
      <div class="admin-table-card">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:18px;">
          <h3 style="font-weight:800; color:var(--primary);">Recent Customer Orders</h3>
          <button class="btn-primary" style="padding:6px 16px; font-size:0.85rem;" onclick="window.admin.switchSection('orders')">View All Orders</button>
        </div>

        <table class="admin-data-table">
          <thead>
            <tr>
              <th>Order ID</th>
              <th>Customer</th>
              <th>Mobile</th>
              <th>Items</th>
              <th>Total</th>
              <th>Payment</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            ${(data.recent_orders || []).map(o => `
              <tr>
                <td><strong>${o.order_number}</strong></td>
                <td>${o.customer_name}</td>
                <td>${o.customer_mobile}</td>
                <td>${o.item_count || 1} items</td>
                <td><strong>${window.components.formatCurrency(o.grand_total)}</strong></td>
                <td><span class="pay-pill">${o.payment_method}</span></td>
                <td><span class="status-pill status-${o.status.toLowerCase().replace(/ /g, '-')}">${o.status}</span></td>
                <td>
                  <button class="action-table-btn" onclick="window.admin.viewOrderDetails('${o.id}')">Manage</button>
                </td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    `;
  }

  // --- 2. ORDER MANAGEMENT ---
  async loadOrders(status = null) {
    try {
      this.ordersData = await window.api.adminOrders(status);
      this.renderOrders(status);
    } catch (e) {
      console.error(e);
    }
  }

  renderOrders(activeFilter = null) {
    const pane = document.getElementById('admin-content-pane');
    if (!pane) return;

    pane.innerHTML = `
      <div class="admin-table-card">
        <!-- Filter Bar -->
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:20px;">
          <div style="display:flex; gap:8px; overflow-x:auto;">
            ${['All', 'New', 'Accepted', 'Packed', 'Out for Delivery', 'Delivered', 'Cancelled'].map(s => `
              <button class="filter-pill ${(!activeFilter && s === 'All') || (activeFilter === s) ? 'active' : ''}" onclick="window.admin.loadOrders(${s === 'All' ? 'null' : `'${s}'`})">
                ${s}
              </button>
            `).join('')}
          </div>

          <input type="text" placeholder="Search order ID or phone..." oninput="window.admin.filterOrdersList(this.value)" style="border:1px solid var(--border-light); border-radius:var(--radius-md); padding:8px 14px; font-size:0.875rem;">
        </div>

        <table class="admin-data-table">
          <thead>
            <tr>
              <th>Order ID</th>
              <th>Date & Time</th>
              <th>Customer</th>
              <th>Delivery Address</th>
              <th>Grand Total</th>
              <th>Status</th>
              <th>WhatsApp Alert</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody id="orders-table-body">
            ${this.ordersData.map(o => this.renderOrderRow(o)).join('')}
          </tbody>
        </table>
      </div>
    `;
  }

  renderOrderRow(o) {
    return `
      <tr>
        <td><strong>${o.order_number}</strong></td>
        <td>${new Date(o.created_at).toLocaleString('en-IN', { dateStyle: 'short', timeStyle: 'short' })}</td>
        <td>
          <div style="font-weight:700;">${o.customer_name}</div>
          <div style="font-size:0.75rem; color:var(--text-muted);">${o.customer_mobile}</div>
        </td>
        <td style="max-width:240px; font-size:0.8rem; line-height:1.3;">${o.delivery_address} - ${o.pin_code}</td>
        <td><strong>${window.components.formatCurrency(o.grand_total)}</strong></td>
        <td><span class="status-pill status-${o.status.toLowerCase().replace(/ /g, '-')}">${o.status}</span></td>
        <td>
          <span style="font-size:0.8rem; color:${o.whatsapp_notified ? '#2E7D32' : '#E65100'}; font-weight:700;">
            ${o.whatsapp_notified ? '✓ Sent to Owner' : 'Logged (Ready)'}
          </span>
        </td>
        <td>
          <button class="action-table-btn" onclick="window.admin.viewOrderDetails('${o.id}')">View / Status</button>
          <button class="action-table-btn" style="background:var(--gold); color:#FFF; margin-left:4px;" onclick="window.admin.printInvoice('${o.id}')">Invoice</button>
        </td>
      </tr>
    `;
  }

  filterOrdersList(query) {
    const q = query.toLowerCase().trim();
    const rows = document.querySelectorAll('#orders-table-body tr');
    rows.forEach(r => {
      r.style.display = r.textContent.toLowerCase().includes(q) ? '' : 'none';
    });
  }

  async viewOrderDetails(orderId) {
    const order = await window.api.adminOrderDetail(orderId);
    const modal = document.getElementById('admin-order-modal');
    const content = document.getElementById('admin-order-modal-content');
    if (!modal || !content) return;

    content.innerHTML = `
      <div style="padding:24px;">
        <div style="display:flex; justify-content:space-between; align-items:flex-start; border-bottom:1px solid var(--border-light); padding-bottom:16px; margin-bottom:20px;">
          <div>
            <h2 style="font-size:1.6rem; font-weight:800; color:var(--primary);">Order #${order.order_number}</h2>
            <div style="font-size:0.85rem; color:var(--text-muted);">Placed on: ${new Date(order.created_at).toLocaleString()}</div>
          </div>
          <span class="status-pill status-${order.status.toLowerCase().replace(/ /g, '-')}" style="font-size:1rem; padding:6px 14px;">${order.status}</span>
        </div>

        <div style="display:grid; grid-template-columns:1fr 1fr; gap:20px; margin-bottom:24px;">
          <div style="background:var(--cream-light); padding:16px; border-radius:var(--radius-md);">
            <h4 style="font-weight:700; color:var(--primary); margin-bottom:8px;">Customer Information</h4>
            <p><strong>Name:</strong> ${order.customer_name}</p>
            <p><strong>Mobile:</strong> ${order.customer_mobile}</p>
            <p><strong>Email:</strong> ${order.customer_email || 'N/A'}</p>
          </div>

          <div style="background:var(--cream-light); padding:16px; border-radius:var(--radius-md);">
            <h4 style="font-weight:700; color:var(--primary); margin-bottom:8px;">Delivery & Payment</h4>
            <p><strong>Address:</strong> ${order.delivery_address}</p>
            <p><strong>PIN Code:</strong> ${order.pin_code}</p>
            <p><strong>Payment:</strong> ${order.payment_method} (${order.payment_status})</p>
            ${order.delivery_instructions ? `<p><strong>Instructions:</strong> ${order.delivery_instructions}</p>` : ''}
          </div>
        </div>

        <!-- Line Items -->
        <h4 style="font-weight:700; color:var(--primary); margin-bottom:12px;">Ordered Products</h4>
        <table class="admin-data-table" style="margin-bottom:20px;">
          <thead>
            <tr>
              <th>Product</th>
              <th>Variant</th>
              <th>Price</th>
              <th>Qty</th>
              <th>Total</th>
            </tr>
          </thead>
          <tbody>
            ${(order.items || []).map(i => `
              <tr>
                <td><strong>${i.product_name}</strong></td>
                <td>${i.variant_name}</td>
                <td>${window.components.formatCurrency(i.price)}</td>
                <td>${i.quantity}</td>
                <td><strong>${window.components.formatCurrency(i.total)}</strong></td>
              </tr>
            `).join('')}
          </tbody>
        </table>

        <!-- Summary -->
        <div style="text-align:right; font-size:0.95rem; line-height:1.6; margin-bottom:24px;">
          <div>Subtotal: <strong>${window.components.formatCurrency(order.subtotal)}</strong></div>
          ${order.discount > 0 ? `<div style="color:#2E7D32;">Discount: <strong>-${window.components.formatCurrency(order.discount)}</strong></div>` : ''}
          <div>Delivery Fee: <strong>${window.components.formatCurrency(order.delivery_charge)}</strong></div>
          <div style="font-size:1.3rem; font-weight:800; color:var(--primary); margin-top:6px;">Grand Total: ${window.components.formatCurrency(order.grand_total)}</div>
        </div>

        <!-- Status Transition Actions -->
        <div style="background:#F9FAFB; border-top:1px solid var(--border-light); padding:18px; border-radius:var(--radius-md);">
          <h4 style="font-weight:700; margin-bottom:10px;">Update Order Status:</h4>
          <div style="display:flex; gap:10px; flex-wrap:wrap;">
            ${['Accepted', 'Packed', 'Out for Delivery', 'Delivered', 'Cancelled'].map(st => `
              <button class="btn-secondary" style="font-size:0.85rem; padding:8px 14px; ${order.status === st ? 'background:var(--primary); color:#FFF;' : ''}" onclick="window.admin.updateStatus('${order.id}', '${st}')">
                Mark as ${st}
              </button>
            `).join('')}
            <button class="btn-primary" style="margin-left:auto; background:var(--gold);" onclick="window.admin.printInvoice('${order.id}')">
              Print Official Invoice
            </button>
          </div>
        </div>
      </div>
    `;

    modal.classList.add('active');
  }

  closeOrderModal() {
    const modal = document.getElementById('admin-order-modal');
    if (modal) modal.classList.remove('active');
  }

  async updateStatus(orderId, newStatus) {
    try {
      await window.api.adminUpdateOrderStatus(orderId, newStatus);
      window.components.showToast(`Order status updated to '${newStatus}'!`, "success");
      this.closeOrderModal();
      this.loadOrders();
    } catch (e) {
      window.components.showToast(e.message || "Failed to update status", "error");
    }
  }

  async printInvoice(orderId) {
    const order = await window.api.adminOrderDetail(orderId);
    const win = window.open('', '_blank');
    win.document.write(`
      <!DOCTYPE html>
      <html>
      <head>
        <title>Tax Invoice - ${order.order_number} - LAKSHMI STORE</title>
        <style>
          body { font-family: 'Helvetica Neue', Arial, sans-serif; padding: 40px; color: #1C2520; }
          .header { display: flex; justify-content: space-between; border-bottom: 2px solid #145A38; padding-bottom: 16px; margin-bottom: 24px; }
          .brand { font-size: 26px; font-weight: 800; color: #145A38; }
          .tamil { font-size: 16px; color: #9A422C; font-weight: bold; }
          .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 24px; font-size: 14px; }
          table { width: 100%; border-collapse: collapse; margin-bottom: 24px; font-size: 14px; }
          th { background: #145A38; color: #FFF; text-align: left; padding: 10px; }
          td { border-bottom: 1px solid #EBE3D5; padding: 10px; }
          .total-box { text-align: right; font-size: 15px; line-height: 1.6; }
          .grand { font-size: 20px; font-weight: bold; color: #145A38; }
          .footer { margin-top: 40px; border-top: 1px solid #CCC; padding-top: 16px; font-size: 12px; text-align: center; color: #666; }
        </style>
      </head>
      <body>
        <div class="header">
          <div>
            <div class="brand">LAKSHMI STORE</div>
            <div class="tamil">லட்சுமி ஸ்டோர் - மளிகை & சூப்பர் மார்க்கெட்</div>
            <div>No. 42, South Mada Street, Mylapore, Chennai, Tamil Nadu - 600004</div>
            <div>Helpline: +91 44 2814 1008 | FSSAI Lic. No: 12415008000214</div>
          </div>
          <div style="text-align:right;">
            <h2>RETAIL TAX INVOICE</h2>
            <div><strong>Invoice No:</strong> ${order.order_number}</div>
            <div><strong>Date:</strong> ${new Date(order.created_at).toLocaleDateString()}</div>
          </div>
        </div>

        <div class="grid">
          <div>
            <strong>BILLED TO:</strong><br>
            ${order.customer_name}<br>
            Mobile: ${order.customer_mobile}<br>
            ${order.customer_email ? 'Email: ' + order.customer_email : ''}
          </div>
          <div>
            <strong>DELIVERY ADDRESS:</strong><br>
            ${order.delivery_address}<br>
            PIN: ${order.pin_code}, Tamil Nadu<br>
            Payment Mode: ${order.payment_method}
          </div>
        </div>

        <table>
          <thead>
            <tr>
              <th>Sl</th>
              <th>Product Description</th>
              <th>Variant</th>
              <th>Price</th>
              <th>Qty</th>
              <th>Amount (INR)</th>
            </tr>
          </thead>
          <tbody>
            ${(order.items || []).map((it, idx) => `
              <tr>
                <td>${idx + 1}</td>
                <td><strong>${it.product_name}</strong></td>
                <td>${it.variant_name}</td>
                <td>₹${it.price.toFixed(2)}</td>
                <td>${it.quantity}</td>
                <td>₹${it.total.toFixed(2)}</td>
              </tr>
            `).join('')}
          </tbody>
        </table>

        <div class="total-box">
          <div>Subtotal: ₹${order.subtotal.toFixed(2)}</div>
          ${order.discount > 0 ? `<div>Discount: -₹${order.discount.toFixed(2)}</div>` : ''}
          <div>Delivery Charges: ₹${order.delivery_charge.toFixed(2)}</div>
          <div class="grand">Grand Total: ₹${order.grand_total.toFixed(2)}</div>
        </div>

        <div class="footer">
          Thank you for shopping at LAKSHMI STORE! Everything your home needs.<br>
          This is a computer-generated invoice and requires no physical signature.
        </div>
        <script>window.onload = function() { window.print(); };</script>
      </body>
      </html>
    `);
    win.document.close();
  }

  // --- 3. INVENTORY MANAGEMENT ---
  async loadInventory() {
    const pane = document.getElementById('admin-content-pane');
    if (!pane) return;
    try {
      const inv = await window.api.adminInventory();
      pane.innerHTML = `
        <div class="admin-table-card">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;">
            <h3 style="font-weight:800; color:var(--primary);">Real-Time Inventory & Stock Manager</h3>
          </div>

          <table class="admin-data-table">
            <thead>
              <tr>
                <th>Product Name</th>
                <th>Brand</th>
                <th>Variant</th>
                <th>Selling Price</th>
                <th>Stock Quantity</th>
                <th>Status</th>
                <th>Quick Restock</th>
              </tr>
            </thead>
            <tbody>
              ${inv.map(i => `
                <tr>
                  <td><strong>${i.product_name}</strong></td>
                  <td>${i.brand}</td>
                  <td>${i.weight_or_size}</td>
                  <td>${window.components.formatCurrency(i.selling_price)}</td>
                  <td><strong style="font-size:1.05rem;">${i.stock_quantity}</strong></td>
                  <td>
                    ${i.stock_quantity <= i.low_stock_threshold ? 
                      `<span class="status-pill" style="background:#FFEBEE; color:#C62828;">Low Stock (≤ ${i.low_stock_threshold})</span>` : 
                      `<span class="status-pill" style="background:#E8F5E9; color:#2E7D32;">Adequate Stock</span>`
                    }
                  </td>
                  <td>
                    <button class="action-table-btn" onclick="window.admin.quickRestock('${i.variant_id}', ${i.stock_quantity + 25})">+25 Units</button>
                    <button class="action-table-btn" onclick="window.admin.quickRestock('${i.variant_id}', ${i.stock_quantity + 50})">+50 Units</button>
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      `;
    } catch (e) {
      console.error(e);
    }
  }

  async quickRestock(variantId, newQty) {
    try {
      await window.api.adminUpdateStock(variantId, newQty);
      window.components.showToast("Stock quantity updated successfully!", "success");
      this.loadInventory();
    } catch {
      window.components.showToast("Failed to update stock", "error");
    }
  }

  // --- 4. PRODUCT MANAGEMENT ---
  async loadProducts() {
    const pane = document.getElementById('admin-content-pane');
    if (!pane) return;
    try {
      const prods = await window.api.getProducts({ limit: 100 });
      this.categoriesData = await window.api.getCategories();

      pane.innerHTML = `
        <div class="admin-table-card">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:20px;">
            <h3 style="font-weight:800; color:var(--primary);">Product Catalog (${prods.length} Products)</h3>
            <button class="btn-primary" onclick="window.admin.openProductEditor()">+ Add New Product</button>
          </div>

          <table class="admin-data-table">
            <thead>
              <tr>
                <th>Image</th>
                <th>Product Name</th>
                <th>Tamil Name</th>
                <th>Brand</th>
                <th>Category</th>
                <th>Selling Price</th>
                <th>Stock</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              ${prods.map(p => `
                <tr>
                  <td><img src="${p.primary_image || 'https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=60&q=80'}" style="width:40px; height:40px; border-radius:4px; object-fit:cover;"></td>
                  <td><strong>${p.name}</strong></td>
                  <td style="font-family:var(--font-tamil); color:var(--terracotta);">${p.tamil_name || ''}</td>
                  <td>${p.brand}</td>
                  <td>${p.category_name}</td>
                  <td>${window.components.formatCurrency(p.min_price)}</td>
                  <td>${p.total_stock || 50} units</td>
                  <td><span class="status-pill status-delivered">Active</span></td>
                  <td>
                    <button class="action-table-btn" onclick="window.admin.openProductEditor('${p.id}')">Edit</button>
                  </td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      `;
    } catch (e) {
      console.error(e);
    }
  }

  async openProductEditor(productId = null) {
    let p = null;
    if (productId) {
      p = await window.api.getProduct(productId);
    }

    const modal = document.getElementById('admin-product-modal');
    const content = document.getElementById('admin-product-modal-content');
    if (!modal || !content) return;

    content.innerHTML = `
      <div style="padding:24px;">
        <h2 style="font-size:1.5rem; font-weight:800; color:var(--primary); margin-bottom:18px;">
          ${p ? 'Edit Product: ' + p.name : 'Add New Departmental Store Product'}
        </h2>

        <form id="product-editor-form" onsubmit="window.admin.saveProduct(event, '${productId || ''}')">
          <div class="form-grid-2">
            <div class="form-group">
              <label>Product Name (English) *</label>
              <input type="text" id="pe-name" value="${p ? p.name : ''}" required>
            </div>
            <div class="form-group">
              <label>Tamil Name (தமிழ் பெயர்)</label>
              <input type="text" id="pe-tamil" value="${p ? p.tamil_name || '' : ''}">
            </div>
          </div>

          <div class="form-grid-2">
            <div class="form-group">
              <label>Brand *</label>
              <input type="text" id="pe-brand" value="${p ? p.brand : ''}" required>
            </div>
            <div class="form-group">
              <label>Category *</label>
              <select id="pe-category">
                ${this.categoriesData.map(c => `
                  <option value="${c.id}" ${p && p.category_id === c.id ? 'selected' : ''}>${c.name}</option>
                `).join('')}
              </select>
            </div>
          </div>

          <!-- Product Photo Upload from Device (Camera / Gallery / Files) -->
          <div class="form-group" style="margin-bottom:18px;">
            <label style="font-weight:700; color:#145A38; margin-bottom:8px; display:block;">
              📸 Product Photo (Upload from Mobile Gallery / PC) *
            </label>
            <input type="file" id="pe-file-input" accept="image/*" style="display:none;" onchange="window.admin.handleImageUpload(event)">
            
            <div id="pe-drop-zone" onclick="document.getElementById('pe-file-input').click()"
                 style="border:2px dashed #B68A42; border-radius:12px; padding:24px; text-align:center; background:#FAFAF5; cursor:pointer; transition:all 0.2s;">
              <div id="pe-upload-status" style="display:flex; flex-direction:column; align-items:center; gap:8px;">
                <div style="font-size:2.4rem;">📸</div>
                <div style="font-weight:700; font-size:1.05rem; color:#145A38;">Select Product Photo from Device</div>
                <div style="font-size:0.82rem; color:#6B7280;">Choose photo directly from phone gallery or computer (JPG, PNG, WEBP, Max 2MB)</div>
                <button type="button" class="btn-primary" style="margin-top:6px; background:#145A38; border:1px solid #B68A42; color:#FFFFFF; font-weight:700; padding:8px 20px; border-radius:6px; font-size:0.9rem; cursor:pointer;" onclick="event.stopPropagation(); document.getElementById('pe-file-input').click();">
                  📁 Choose Photo from Device
                </button>
              </div>
              <div id="pe-preview-container" style="${(p && (p.primary_image || (p.images && p.images[0]))) ? 'display:block;' : 'display:none;'} margin-top:14px;">
                <img id="pe-preview-img" src="${(p && (p.primary_image || (p.images && p.images[0] && p.images[0].image_url))) || ''}" 
                     style="max-height:160px; max-width:100%; border-radius:8px; object-fit:contain; border:1px solid #E5E7EB; box-shadow:0 2px 8px rgba(0,0,0,0.1); background:#FFFFFF; padding:4px;">
                <div style="font-size:0.8rem; color:#166534; font-weight:700; margin-top:6px;">✓ Photo ready & attached</div>
              </div>
            </div>
            
            <input type="hidden" id="pe-img" value="${(p && (p.primary_image || (p.images && p.images[0] && p.images[0].image_url))) || ''}">
          </div>

          <div class="form-group">
            <label>Detailed Description *</label>
            <textarea id="pe-desc" rows="3" required>${p ? p.description : ''}</textarea>
          </div>

          <div class="form-grid-2">
            <div class="form-group">
              <label>Variant Name (e.g. 1 kg Pack) *</label>
              <input type="text" id="pe-var-name" value="${p && p.variants && p.variants[0] ? p.variants[0].variant_name : '1 kg Pack'}" required>
            </div>
            <div class="form-group">
              <label>Weight / Size *</label>
              <input type="text" id="pe-weight" value="${p && p.variants && p.variants[0] ? p.variants[0].weight_or_size : '1 kg'}" required>
            </div>
          </div>

          <div class="form-grid-2">
            <div class="form-group">
              <label>Selling Price (₹) *</label>
              <input type="number" step="0.5" id="pe-selling" value="${p && p.variants && p.variants[0] ? p.variants[0].selling_price : 100}" required>
            </div>
            <div class="form-group">
              <label>Original MRP (₹)</label>
              <input type="number" step="0.5" id="pe-original" value="${p && p.variants && p.variants[0] ? p.variants[0].original_price : 120}">
            </div>
          </div>

          <div class="form-group">
            <label>Stock Quantity in Inventory *</label>
            <input type="number" id="pe-stock" value="${p && p.variants && p.variants[0] ? p.variants[0].stock_quantity : 50}" required>
          </div>

          <div style="display:flex; justify-content:flex-end; gap:12px; margin-top:20px;">
            <button type="button" class="btn-secondary" onclick="window.admin.closeProductModal()">Cancel</button>
            <button type="submit" class="btn-primary">Save Product</button>
          </div>
        </form>
      </div>
    `;

    modal.classList.add('active');
  }

  closeProductModal() {
    const modal = document.getElementById('admin-product-modal');
    if (modal) modal.classList.remove('active');
  }

  async handleImageUpload(e) {
    const file = e.target.files && e.target.files[0];
    if (!file) return;

    // Strict 2MB size limit
    const MAX_SIZE = 2 * 1024 * 1024;
    if (file.size > MAX_SIZE) {
      window.components.showToast(`File size is ${(file.size / (1024 * 1024)).toFixed(1)}MB. Maximum allowed image size is 2MB.`, "error");
      e.target.value = '';
      return;
    }

    // Strict type check (JPG, PNG, WEBP)
    const allowed = ['image/jpeg', 'image/png', 'image/webp'];
    if (!allowed.includes(file.type)) {
      window.components.showToast("Invalid format. Please select a JPG, PNG, or WEBP image.", "error");
      e.target.value = '';
      return;
    }

    const statusEl = document.getElementById('pe-upload-status');
    const previewEl = document.getElementById('pe-preview-img');
    const containerEl = document.getElementById('pe-preview-container');
    const imgHidden = document.getElementById('pe-img');
    const oldImageUrl = imgHidden ? imgHidden.value : null;

    // Show live preview immediately from device
    const localReader = new FileReader();
    localReader.onload = (evt) => {
      if (previewEl) previewEl.src = evt.target.result;
      if (containerEl) containerEl.style.display = 'block';
    };
    localReader.readAsDataURL(file);

    if (statusEl) {
      statusEl.innerHTML = `
        <div style="font-size:1.8rem;">⏳</div>
        <div style="font-weight:700; color:#145A38;">Uploading to Supabase Storage 'product-images'...</div>
        <div style="font-size:0.75rem; color:#6B7280;">${file.name} (${Math.round(file.size / 1024)} KB)</div>
      `;
    }

    try {
      const res = await window.api.adminUploadProductImage(file, oldImageUrl);
      imgHidden.value = res.image_url;
      if (previewEl) previewEl.src = res.image_url;
      if (containerEl) containerEl.style.display = 'block';
      if (statusEl) {
        statusEl.innerHTML = `
          <div style="font-size:1.8rem;">✅</div>
          <div style="font-weight:700; color:#166534;">Photo Saved in Supabase Storage!</div>
          <div style="font-size:0.75rem; color:#4B5563;">File: ${file.name} (Max 2MB verified) • Tap to replace</div>
        `;
      }
      window.components.showToast("Photo uploaded to Supabase 'product-images' bucket successfully!", "success");
    } catch (err) {
      if (statusEl) {
        statusEl.innerHTML = `
          <div style="font-size:1.8rem;">❌</div>
          <div style="font-weight:700; color:#DC2626;">Upload Failed</div>
          <div style="font-size:0.75rem; color:#6B7280;">Click to select another photo</div>
        `;
      }
      window.components.showToast("Failed to upload image: " + (err.message || "Unknown error"), "error");
    }
  }

  async saveProduct(e, existingId) {
    e.preventDefault();
    const submitBtn = e.target.querySelector('button[type="submit"]');
    const originalBtnText = submitBtn ? submitBtn.innerHTML : 'Save Product';

    let imgVal = document.getElementById('pe-img').value.trim();
    if (!imgVal) {
      imgVal = 'https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=600&q=80';
    }

    const data = {
      id: existingId || null,
      name: document.getElementById('pe-name').value.trim(),
      tamil_name: document.getElementById('pe-tamil').value.trim(),
      brand: document.getElementById('pe-brand').value.trim(),
      category_id: document.getElementById('pe-category').value,
      image_url: imgVal,
      description: document.getElementById('pe-desc').value.trim(),
      variant_name: document.getElementById('pe-var-name').value.trim(),
      weight_or_size: document.getElementById('pe-weight').value.trim(),
      selling_price: parseFloat(document.getElementById('pe-selling').value),
      original_price: parseFloat(document.getElementById('pe-original').value || document.getElementById('pe-selling').value),
      stock_quantity: parseInt(document.getElementById('pe-stock').value, 10)
    };

    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.innerHTML = '<span>⏳</span> Saving to Supabase...';
    }

    try {
      await window.api.adminSaveProduct(data);
      window.components.showToast("✅ Product saved and verified in Supabase!", "success");
      this.closeProductModal();
      this.loadProducts();
    } catch (err) {
      window.components.showToast(`⚠️ Save Failed: ${err.message || "Could not save product"}`, "error");
    } finally {
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalBtnText;
      }
    }
  }

  // --- 5. NOTIFICATIONS LOG ---
  async loadNotifications() {
    const pane = document.getElementById('admin-content-pane');
    if (!pane) return;
    try {
      const notifs = await window.api.adminNotifications();
      pane.innerHTML = `
        <div class="admin-table-card">
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:14px; margin-bottom:20px; border-bottom:1px solid #E5E7EB; padding-bottom:14px;">
            <div>
              <h3 style="font-weight:800; color:var(--primary); margin:0 0 4px 0;">WhatsApp Cloud API & System Alerts Log</h3>
              <p style="font-size:0.85rem; color:var(--text-muted); margin:0;">
                Real-time official WhatsApp business order notifications dispatched to the store administrator.
              </p>
            </div>
            <button id="send-test-whatsapp-btn" class="btn-primary" onclick="window.admin.sendTestWhatsApp()" 
                    style="background:#25D366; color:#0B2C1B; font-weight:800; font-size:0.9rem; padding:10px 18px; border-radius:8px; display:inline-flex; align-items:center; gap:8px;">
              <span>📱</span> Send Test WhatsApp
            </button>
          </div>

          <table class="admin-data-table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Type</th>
                <th>Recipient</th>
                <th>Title</th>
                <th>Message Content</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              ${notifs.map(n => `
                <tr>
                  <td>${new Date(n.created_at).toLocaleString()}</td>
                  <td><span class="pay-pill">${n.type.toUpperCase()}</span></td>
                  <td><strong>${n.recipient}</strong></td>
                  <td>${n.title}</td>
                  <td style="max-width:320px; font-family:monospace; font-size:0.75rem; white-space:pre-wrap; background:#F9FAFB; padding:8px; border-radius:4px;">${n.message}</td>
                  <td><span class="status-pill status-${n.status.toLowerCase()}">${n.status}</span></td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      `;
    } catch (e) {
      console.error(e);
    }
  }

  async sendTestWhatsApp() {
    const btn = document.getElementById('send-test-whatsapp-btn');
    const originalText = btn ? btn.innerHTML : 'Send Test WhatsApp';
    if (btn) {
      btn.disabled = true;
      btn.innerHTML = '<span>⏳</span> Sending Test WhatsApp...';
    }

    try {
      const res = await window.api.adminTestWhatsApp();
      if (res.success) {
        window.components.showToast(`✅ Test WhatsApp message dispatched to ${res.recipient}!`, "success");
      } else {
        window.components.showToast(`⚠️ WhatsApp Notice: ${res.message || res.error || 'Check environment credentials'}`, "error");
      }
      this.loadNotifications();
    } catch (err) {
      window.components.showToast(`WhatsApp test failed: ${err.message}`, "error");
    } finally {
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = originalText;
      }
    }
  }

  // --- 6. ADMIN ID & PASSWORD SECURITY ---
  loadSecurity() {
    const pane = document.getElementById('admin-content-pane');
    if (!pane) return;
    const currentEmail = (this.adminUser && this.adminUser.email) || 'admin@lakshmistore.in';
    const currentName = (this.adminUser && this.adminUser.full_name) || 'Lakshmi Owner';

    pane.innerHTML = `
      <div class="admin-table-card" style="max-width:700px;">
        <div style="display:flex; align-items:center; gap:14px; margin-bottom:20px; border-bottom:1px solid #E5E7EB; padding-bottom:14px;">
          <div style="width:48px; height:48px; background:#145A38; border-radius:12px; display:flex; align-items:center; justify-content:center; color:#B68A42; font-size:1.5rem; border:2px solid #B68A42;">
            🔐
          </div>
          <div>
            <h3 style="font-weight:800; color:#145A38; margin:0; font-size:1.3rem;">Admin ID & Password Management</h3>
            <div style="font-size:0.8rem; color:#6B7280;">Securely update administrator login email ID and secret password</div>
          </div>
        </div>

        <div style="background:#FFFBEB; border-left:4px solid #B68A42; padding:12px 16px; border-radius:8px; margin-bottom:22px; font-size:0.85rem; color:#92400E;">
          <strong>Security Notice:</strong> You must enter your current password to verify your identity before changes are applied.
        </div>

        <form onsubmit="window.admin.saveSecurity(event)">
          <div class="form-group" style="margin-bottom:16px;">
            <label style="font-weight:700; color:#374151;">Current Admin Email / Login ID</label>
            <input type="text" value="${currentEmail}" disabled style="background:#F3F4F6; cursor:not-allowed; font-weight:600; color:#6B7280;">
          </div>

          <div class="form-group" style="margin-bottom:16px;">
            <label style="font-weight:700; color:#374151;">New Admin Email / Login ID *</label>
            <input type="email" id="sec-new-email" value="${currentEmail}" required placeholder="e.g. owner@lakshmistore.in">
            <small style="color:#6B7280; font-size:0.75rem;">This will be your new username to sign into the Lakshmi Store admin panel.</small>
          </div>

          <div class="form-group" style="margin-bottom:16px;">
            <label style="font-weight:700; color:#374151;">Admin Display Name</label>
            <input type="text" id="sec-new-name" value="${currentName}" placeholder="e.g. Lakshmi Store Owner">
          </div>

          <hr style="border:0; border-top:1px solid #E5E7EB; margin:22px 0;">

          <div class="form-group" style="margin-bottom:16px;">
            <label style="font-weight:700; color:#374151;">New Password (Leave blank to keep current password unchanged)</label>
            <input type="password" id="sec-new-password" placeholder="Enter new password (min 6 characters)">
          </div>

          <div class="form-group" style="margin-bottom:22px;">
            <label style="font-weight:700; color:#374151;">Confirm New Password</label>
            <input type="password" id="sec-confirm-password" placeholder="Re-enter new password">
          </div>

          <hr style="border:0; border-top:1px solid #E5E7EB; margin:22px 0;">

          <div class="form-group" style="margin-bottom:24px; background:#F9FAFB; padding:16px; border-radius:8px; border:1px solid #E5E7EB;">
            <label style="font-weight:800; color:#145A38;">Verify Current Password *</label>
            <input type="password" id="sec-current-password" required placeholder="Enter your current password to authorize changes">
            <small style="color:#6B7280; font-size:0.75rem;">Required for security verification.</small>
          </div>

          <button type="submit" class="btn-primary" style="background:#145A38; padding:12px 28px; font-size:0.95rem; font-weight:700; border-radius:8px; cursor:pointer;">
            💾 Save Admin ID & Password
          </button>
        </form>
      </div>
    `;
  }

  async saveSecurity(e) {
    e.preventDefault();
    const currentPassword = document.getElementById('sec-current-password').value;
    const newEmail = document.getElementById('sec-new-email').value.trim();
    const newName = document.getElementById('sec-new-name').value.trim();
    const newPassword = document.getElementById('sec-new-password').value;
    const confirmPassword = document.getElementById('sec-confirm-password').value;

    if (!currentPassword) {
      window.components.showToast("Current password is required to verify identity", "error");
      return;
    }

    if (newPassword) {
      // Validate minimum 8 characters per security requirements
      if (newPassword.length < 8) {
        window.components.showToast("New password must be at least 8 characters long.", "error");
        return;
      }
      if (newPassword !== confirmPassword) {
        window.components.showToast("New password and confirmation do not match!", "error");
        return;
      }
    }

    try {
      if (newPassword) {
        await window.api.adminChangePasswordSupabase(currentPassword, newPassword);
      }
      if (newEmail || newName) {
        const res = await window.api.adminChangeCredentials(currentPassword, newEmail, null, newName || null);
        if (this.adminUser) {
          this.adminUser.email = res.email || newEmail;
          this.adminUser.full_name = res.full_name || newName;
        }
      }
      window.components.showToast("Admin credentials and password updated in Supabase Auth & Database!", "success");
      document.getElementById('sec-current-password').value = '';
      document.getElementById('sec-new-password').value = '';
      document.getElementById('sec-confirm-password').value = '';
      this.loadSecurity();
    } catch (err) {
      window.components.showToast(err.message || "Failed to update admin credentials", "error");
    }
  }

  // --- Login Screen Password Modal Handlers ---
  openForgotPasswordModal() {
    const m = document.getElementById('forgot-password-modal');
    if (m) m.classList.add('active');
  }

  closeForgotPasswordModal() {
    const m = document.getElementById('forgot-password-modal');
    if (m) m.classList.remove('active');
  }

  async handleForgotPasswordSubmit(e) {
    e.preventDefault();
    const email = document.getElementById('forgot-email-input').value.trim();
    try {
      const res = await window.api.adminForgotPasswordSupabase(email);
      window.components.showToast(res.message || "Password recovery email dispatched via Supabase Auth!", "success");
      this.closeForgotPasswordModal();
    } catch (err) {
      window.components.showToast(err.message || "Could not dispatch reset email", "error");
    }
  }

  openResetPasswordModal() {
    const m = document.getElementById('direct-reset-password-modal');
    if (m) m.classList.add('active');
  }

  closeResetPasswordModal() {
    const m = document.getElementById('direct-reset-password-modal');
    if (m) m.classList.remove('active');
  }

  async handleDirectResetSubmit(e) {
    e.preventDefault();
    const email = document.getElementById('direct-reset-email').value.trim();
    const currentPass = document.getElementById('direct-reset-current-pass').value;
    const newPass = document.getElementById('direct-reset-new-pass').value;
    const confirmPass = document.getElementById('direct-reset-confirm-pass').value;

    if (!currentPass) {
      window.components.showToast("Current password is required", "error");
      return;
    }
    if (newPass.length < 8) {
      window.components.showToast("New password must be at least 8 characters long.", "error");
      return;
    }
    if (newPass !== confirmPass) {
      window.components.showToast("Passwords do not match!", "error");
      return;
    }

    try {
      const res = await window.api.adminResetPassword(email, currentPass, newPass);
      window.components.showToast(res.message || "Password updated successfully!", "success");
      const loginPassEl = document.getElementById('admin-login-pass');
      if (loginPassEl) loginPassEl.value = newPass;
      this.closeResetPasswordModal();
    } catch (err) {
      window.components.showToast(err.message || "Password reset failed", "error");
    }
  }

  // --- 7. STORE SETTINGS ---
  async loadSettings() {
    const pane = document.getElementById('admin-content-pane');
    if (!pane) return;
    try {
      const settings = await window.api.adminSettings();
      const sMap = {};
      settings.forEach(s => sMap[s.setting_key] = s.setting_value);

      pane.innerHTML = `
        <div class="admin-table-card" style="max-width:800px;">
          <h3 style="font-weight:800; color:var(--primary); margin-bottom:18px;">Store Operational Settings</h3>

          <form onsubmit="window.admin.saveSettings(event)">
            <div class="form-group">
              <label>Store Brand Name</label>
              <input type="text" id="set-store-name" value="${sMap.store_name || 'LAKSHMI STORE'}" required>
            </div>

            <div class="form-group">
              <label>Customer Support Helpline</label>
              <input type="text" id="set-phone" value="${sMap.phone || '+91 44 2814 1008'}" required>
            </div>

            <div class="form-group">
              <label>Store Owner WhatsApp Number (For Instant Order Receipts) *</label>
              <input type="text" id="set-whatsapp" value="${sMap.whatsapp_number || '+919840155667'}" required>
              <small style="color:var(--text-muted);">Include country code without spaces (e.g. +919840155667)</small>
            </div>

            <div class="form-grid-2">
              <div class="form-group">
                <label>Free Delivery Threshold (₹)</label>
                <input type="number" id="set-free-thresh" value="${sMap.free_delivery_threshold || 499}" required>
              </div>
              <div class="form-group">
                <label>Standard Delivery Fee (₹)</label>
                <input type="number" id="set-del-fee" value="${sMap.delivery_fee || 40}" required>
              </div>
            </div>

            <div class="form-group">
              <label>Physical Store Address</label>
              <textarea id="set-address" rows="2" required>${sMap.address || ''}</textarea>
            </div>

            <button type="submit" class="btn-primary" style="margin-top:14px;">Save Settings</button>
          </form>
        </div>
      `;
    } catch (e) {
      console.error(e);
    }
  }

  async saveSettings(e) {
    e.preventDefault();
    const payload = {
      store_name: document.getElementById('set-store-name').value.trim(),
      phone: document.getElementById('set-phone').value.trim(),
      whatsapp_number: document.getElementById('set-whatsapp').value.trim(),
      free_delivery_threshold: document.getElementById('set-free-thresh').value,
      delivery_fee: document.getElementById('set-del-fee').value,
      address: document.getElementById('set-address').value.trim()
    };

    try {
      await window.api.adminUpdateSettings(payload);
      window.components.showToast("Store settings updated successfully!", "success");
    } catch {
      window.components.showToast("Failed to update settings", "error");
    }
  }
}

window.admin = new LakshmiAdmin();
document.addEventListener('DOMContentLoaded', () => {
  window.admin.init();
});
