/**
 * LAKSHMI STORE - Client API Service
 * Secure interaction with backend endpoints
 */

const API_BASE = '/api';

class LakshmiAPI {
  constructor() {
    this.token = localStorage.getItem('ls_auth_token') || null;
    this.adminToken = localStorage.getItem('ls_admin_token') || null;
  }

  setToken(token) {
    this.token = token;
    if (token) localStorage.setItem('ls_auth_token', token);
    else localStorage.removeItem('ls_auth_token');
  }

  setAdminToken(token) {
    this.adminToken = token;
    if (token) localStorage.setItem('ls_admin_token', token);
    else localStorage.removeItem('ls_admin_token');
  }

  async _request(endpoint, options = {}, isAdmin = false) {
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers
    };

    const tokenToUse = isAdmin ? this.adminToken : this.token;
    if (tokenToUse) {
      headers['Authorization'] = `Bearer ${tokenToUse}`;
    }

    try {
      const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(data.error || `HTTP error ${response.status}`);
      }

      return data;
    } catch (err) {
      console.error(`[API Error] ${endpoint}:`, err);
      throw err;
    }
  }

  // Public Catalog & Store
  getStoreInfo() {
    return this._request('/store/info');
  }

  getCategories() {
    return this._request('/categories');
  }

  getCategory(slug) {
    return this._request(`/categories/${slug}`);
  }

  getProducts(params = {}) {
    const qs = new URLSearchParams(params).toString();
    return this._request(`/products${qs ? '?' + qs : ''}`);
  }

  getProduct(id) {
    return this._request(`/products/${id}`);
  }

  liveSearch(query) {
    return this._request(`/search?q=${encodeURIComponent(query)}`);
  }

  getFestivals() {
    return this._request('/festivals');
  }

  checkPincode(pinCode) {
    return this._request('/check-pincode', {
      method: 'POST',
      body: JSON.stringify({ pin_code: pinCode })
    });
  }

  applyCoupon(code, subtotal) {
    return this._request('/coupons/apply', {
      method: 'POST',
      body: JSON.stringify({ code, subtotal })
    });
  }

  // Customer Authentication
  async register(full_name, email, password, mobile_number) {
    const res = await this._request('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ full_name, email, password, mobile_number })
    });
    if (res.session && res.session.token) {
      this.setToken(res.session.token);
    }
    return res;
  }

  async login(email, password) {
    const res = await this._request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    });
    if (res.session && res.session.token) {
      this.setToken(res.session.token);
    }
    return res;
  }

  async logout() {
    try {
      await this._request('/auth/logout', { method: 'POST' });
    } finally {
      this.setToken(null);
    }
  }

  getMe() {
    return this._request('/auth/me');
  }

  getAddresses() {
    return this._request('/customer/addresses');
  }

  saveAddress(addrData) {
    return this._request('/customer/addresses', {
      method: 'POST',
      body: JSON.stringify(addrData)
    });
  }

  submitReview(productId, reviewData) {
    return this._request(`/products/${productId}/reviews`, {
      method: 'POST',
      body: JSON.stringify(reviewData)
    });
  }

  // Orders
  placeOrder(orderData) {
    return this._request('/orders', {
      method: 'POST',
      body: JSON.stringify(orderData)
    });
  }

  getOrder(orderNumOrId) {
    return this._request(`/customer/orders/${orderNumOrId}`);
  }

  getCustomerOrders() {
    return this._request('/customer/orders');
  }

  // --- Admin Methods ---
  async adminLogin(email, password) {
    const res = await this._request('/admin/login', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    });
    if (res.session && res.session.token) {
      this.setAdminToken(res.session.token);
    }
    return res;
  }

  adminLogout() {
    this.setAdminToken(null);
  }

  adminOverview() {
    return this._request('/admin/overview', {}, true);
  }

  adminOrders(status = null) {
    const qs = status ? `?status=${encodeURIComponent(status)}` : '';
    return this._request(`/admin/orders${qs}`, {}, true);
  }

  adminOrderDetail(id) {
    return this._request(`/admin/orders/${id}`, {}, true);
  }

  adminUpdateOrderStatus(id, status) {
    return this._request(`/admin/orders/${id}/status`, {
      method: 'POST',
      body: JSON.stringify({ status })
    }, true);
  }

  adminInventory() {
    return this._request('/admin/inventory', {}, true);
  }

  adminUpdateStock(variantId, quantity) {
    return this._request('/admin/inventory/update', {
      method: 'POST',
      body: JSON.stringify({ variant_id: variantId, stock_quantity: quantity })
    }, true);
  }

  adminSaveProduct(prodData) {
    return this._request('/admin/products', {
      method: 'POST',
      body: JSON.stringify(prodData)
    }, true);
  }

  adminNotifications() {
    return this._request('/admin/notifications', {}, true);
  }

  adminCoupons() {
    return this._request('/admin/coupons', {}, true);
  }

  adminCreateCoupon(couponData) {
    return this._request('/admin/coupons', {
      method: 'POST',
      body: JSON.stringify(couponData)
    }, true);
  }

  adminToggleFestival(festivalId) {
    return this._request(`/admin/festivals/${festivalId}/toggle`, {
      method: 'POST'
    }, true);
  }

  adminSettings() {
    return this._request('/admin/settings', {}, true);
  }

  adminUpdateSettings(settingsObj) {
    return this._request('/admin/settings', {
      method: 'POST',
      body: JSON.stringify(settingsObj)
    }, true);
  }
}

window.api = new LakshmiAPI();
