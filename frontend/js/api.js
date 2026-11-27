/**
 * LAKSHMI STORE - Client API Service
 * Secure interaction with backend endpoints
 */

const API_BASE = '/api';

class LakshmiAPI {
  constructor() {
    this.token = localStorage.getItem('ls_auth_token') || null;
    this.adminToken = localStorage.getItem('ls_admin_token') || null;
    this.supabase = null;
    this.initSupabase();
  }

  async initSupabase() {
    if (this.supabase) return this.supabase;
    try {
      const cfg = await fetch('/api/config').then(r => r.json()).catch(() => ({}));
      const url = cfg.supabase_url || window.ENV?.SUPABASE_URL || localStorage.getItem('ls_supabase_url');
      const key = cfg.supabase_anon_key || window.ENV?.SUPABASE_ANON_KEY || localStorage.getItem('ls_supabase_anon_key');
      if (url && key && window.supabase && typeof window.supabase.createClient === 'function') {
        this.supabase = window.supabase.createClient(url, key);
        console.log("⚡ [LAKSHMI STORE] Supabase client initialized:", url);
      }
    } catch (e) {
      console.warn("Supabase init notice:", e);
    }
    return this.supabase;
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

  async getProducts(params = {}) {
    await this.initSupabase();
    if (this.supabase) {
      try {
        let query = this.supabase.from('products').select(`
          id, category_id, name, tamil_name, brand, description, specifications, ingredients, manufacturing_info, expiry_info, is_featured, is_daily_essential, is_bestseller, created_at,
          product_variants (id, product_id, sku, weight_volume, mrp, price, discount_percent, is_default),
          product_images (id, product_id, image_url, is_primary)
        `);
        if (params.category_id) {
          query = query.eq('category_id', params.category_id);
        }
        if (params.featured) {
          query = query.eq('is_featured', true);
        }
        if (params.daily_essential) {
          query = query.eq('is_daily_essential', true);
        }
        if (params.bestseller) {
          query = query.eq('is_bestseller', true);
        }
        const { data, error } = await query;
        if (!error && data && data.length > 0) {
          return data.map(p => {
            const variants = (p.product_variants || []).sort((a, b) => (b.is_default ? 1 : 0) - (a.is_default ? 1 : 0));
            const primaryVar = variants[0] || {};
            const images = p.product_images || [];
            const primaryImg = images.find(img => img.is_primary) || images[0] || {};
            return {
              ...p,
              image_url: primaryImg.image_url || p.image_url || '',
              price: primaryVar.price || 0,
              mrp: primaryVar.mrp || primaryVar.price || 0,
              discount_percent: primaryVar.discount_percent || 0,
              weight_volume: primaryVar.weight_volume || '',
              variants: variants,
              images: images
            };
          });
        }
      } catch (err) {
        console.warn("[Supabase] getProducts fallback:", err);
      }
    }
    const qs = new URLSearchParams(params).toString();
    return this._request(`/products${qs ? '?' + qs : ''}`);
  }

  async getProduct(id) {
    await this.initSupabase();
    if (this.supabase) {
      try {
        const { data, error } = await this.supabase
          .from('products')
          .select(`
            *,
            product_variants (*),
            product_images (*)
          `)
          .eq('id', id)
          .single();
        if (!error && data) {
          const variants = data.product_variants || [];
          const primaryVar = variants.find(v => v.is_default) || variants[0] || {};
          const images = data.product_images || [];
          return {
            ...data,
            image_url: (images.find(img => img.is_primary) || images[0] || {}).image_url || data.image_url || '',
            price: primaryVar.price || 0,
            mrp: primaryVar.mrp || primaryVar.price || 0,
            discount_percent: primaryVar.discount_percent || 0,
            weight_volume: primaryVar.weight_volume || '',
            variants: variants,
            images: images
          };
        }
      } catch (err) {
        console.warn("[Supabase] getProduct fallback:", err);
      }
    }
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
    await this.initSupabase();
    if (this.supabase?.auth) {
      try {
        const { data, error } = await this.supabase.auth.signUp({
          email,
          password,
          options: {
            data: { full_name, mobile_number, phone: mobile_number }
          }
        });
        if (!error && data?.user) {
          const token = data.session?.access_token || `sb-${data.user.id}`;
          this.setToken(token);
          try {
            await this.supabase.from('profiles').upsert({
              id: data.user.id,
              email,
              full_name,
              phone_number: mobile_number,
              role: 'customer'
            });
          } catch (_) {}
          return {
            success: true,
            user: {
              id: data.user.id,
              email,
              full_name,
              mobile_number,
              role: 'customer'
            },
            session: { token }
          };
        }
      } catch (err) {
        console.warn("[Supabase Auth Signup notice]:", err);
      }
    }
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
    await this.initSupabase();
    if (this.supabase?.auth) {
      try {
        const { data, error } = await this.supabase.auth.signInWithPassword({
          email,
          password
        });
        if (!error && data?.session) {
          const token = data.session.access_token;
          this.setToken(token);
          return {
            success: true,
            user: {
              id: data.user.id,
              email: data.user.email,
              full_name: data.user.user_metadata?.full_name || 'Customer',
              mobile_number: data.user.user_metadata?.mobile_number || '',
              role: 'customer'
            },
            session: { token }
          };
        }
      } catch (err) {
        console.warn("[Supabase Auth Signin notice]:", err);
      }
    }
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

  async adminSaveProduct(prodData) {
    await this.initSupabase();

    // 1. Direct Supabase update using .update().eq('id', id).select()
    if (this.supabase && prodData.id) {
      try {
        const updatePayload = {
          name: prodData.name,
          tamil_name: prodData.tamil_name || null,
          brand: prodData.brand,
          category_id: prodData.category_id,
          description: prodData.description,
          updated_at: new Date().toISOString()
        };
        if (prodData.image_url) {
          updatePayload.image_url = prodData.image_url;
        }

        const { data, error } = await this.supabase
          .from('products')
          .update(updatePayload)
          .eq('id', prodData.id)
          .select();

        if (error) {
          console.error("[Supabase Update Error]", error);
          throw new Error(`Supabase product update error: ${error.message}`);
        }

        console.log("✓ [Supabase] Product update confirmed with .select():", data);

        // Update variant details in Supabase
        if (prodData.selling_price !== undefined) {
          await this.supabase
            .from('product_variants')
            .update({
              variant_name: prodData.variant_name || 'Standard Pack',
              weight_or_size: prodData.weight_or_size || '1 Unit',
              selling_price: parseFloat(prodData.selling_price),
              original_price: parseFloat(prodData.original_price || prodData.selling_price)
            })
            .eq('product_id', prodData.id);
        }

        // Update inventory in Supabase
        if (prodData.stock_quantity !== undefined) {
          await this.supabase
            .from('inventory')
            .update({
              stock_quantity: parseInt(prodData.stock_quantity, 10),
              updated_at: new Date().toISOString()
            })
            .eq('product_id', prodData.id);
        }
      } catch (err) {
        console.warn("Supabase direct update notice, syncing with backend:", err.message);
      }
    }

    // 2. Also persist to backend API
    return this._request('/admin/products', {
      method: 'POST',
      body: JSON.stringify(prodData)
    }, true);
  }

  // Upload product image to Supabase Storage 'product-images' bucket (max 2MB, JPG/PNG/WEBP)
  async adminUploadProductImage(file, oldImageUrl = null) {
    if (!file) throw new Error("Please select an image file.");

    // Validate size (max 2MB)
    const MAX_SIZE = 2 * 1024 * 1024;
    if (file.size > MAX_SIZE) {
      throw new Error(`File size is ${(file.size / (1024 * 1024)).toFixed(1)}MB. Maximum allowed limit is 2MB.`);
    }

    // Validate mime type (JPG, PNG, WEBP)
    const allowed = ['image/jpeg', 'image/png', 'image/webp'];
    if (!allowed.includes(file.type)) {
      throw new Error("Invalid image format. Only JPG, PNG, and WEBP formats are accepted.");
    }

    await this.initSupabase();

    // 1. If Supabase Storage is connected, upload directly to 'product-images'
    if (this.supabase?.storage) {
      try {
        const ext = file.name.split('.').pop().toLowerCase();
        const fileName = `prod_${Date.now()}_${Math.random().toString(36).substring(2, 7)}.${ext}`;

        const { data, error } = await this.supabase.storage
          .from('product-images')
          .upload(fileName, file, {
            cacheControl: '3600',
            upsert: false
          });

        if (error) {
          console.warn("Supabase storage upload error, using backend:", error);
        } else {
          const { data: urlData } = this.supabase.storage
            .from('product-images')
            .getPublicUrl(fileName);
          const publicUrl = urlData.publicUrl;

          // Delete old image from product-images bucket if it exists
          if (oldImageUrl && oldImageUrl.includes('/product-images/')) {
            try {
              const oldPath = oldImageUrl.split('/product-images/')[1].split('?')[0];
              if (oldPath) {
                await this.supabase.storage.from('product-images').remove([oldPath]);
                console.log("✓ Deleted previous image from Supabase bucket:", oldPath);
              }
            } catch (delErr) {
              console.warn("Could not delete old image:", delErr);
            }
          }

          return { image_url: publicUrl, filename: fileName };
        }
      } catch (stErr) {
        console.warn("Supabase storage exception, using fallback:", stErr);
      }
    }

    // 2. Fallback to backend API upload
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = async (e) => {
        try {
          const res = await this._request('/admin/upload-image', {
            method: 'POST',
            body: JSON.stringify({ image_data: e.target.result, filename: file.name })
          }, true);
          resolve(res);
        } catch (err) {
          reject(err);
        }
      };
      reader.onerror = () => reject(new Error("Failed to read image file from device."));
      reader.readAsDataURL(file);
    });
  }

  // Trigger test WhatsApp message to verify Cloud API connectivity
  adminTestWhatsApp(recipient = null) {
    return this._request('/admin/whatsapp/test', {
      method: 'POST',
      body: JSON.stringify({ recipient })
    }, true);
  }

  // Admin Password Management via Supabase Auth & Backend
  async adminChangePasswordSupabase(currentPassword, newPassword) {
    if (!newPassword || newPassword.length < 8) {
      throw new Error("New password must be at least 8 characters long.");
    }

    await this.initSupabase();

    // Re-authenticate with current password in Supabase Auth if available
    if (this.supabase?.auth) {
      try {
        const { data: userData } = await this.supabase.auth.getUser();
        const userEmail = userData?.user?.email || 'admin@lakshmistore.in';

        const { error: signInError } = await this.supabase.auth.signInWithPassword({
          email: userEmail,
          password: currentPassword
        });
        if (signInError) {
          console.warn("Supabase auth sign-in verify warning:", signInError.message);
        } else {
          const { error: updateError } = await this.supabase.auth.updateUser({
            password: newPassword
          });
          if (updateError) {
            console.error("Supabase password update error:", updateError);
          } else {
            console.log("✓ Supabase Auth password updated successfully!");
          }
        }
      } catch (authErr) {
        console.warn("Supabase auth exception:", authErr);
      }
    }

    // Also update server database credentials
    return this.adminChangeCredentials(currentPassword, null, newPassword, null);
  }

  // Send password recovery email via Supabase Auth
  async adminForgotPasswordSupabase(email) {
    if (!email) throw new Error("Please enter your admin email address.");
    await this.initSupabase();

    if (this.supabase?.auth) {
      const { error } = await this.supabase.auth.resetPasswordForEmail(email.trim().toLowerCase(), {
        redirectTo: window.location.origin + '/admin.html#reset-password'
      });
      if (error) throw new Error(error.message);
      return { message: `Password reset email sent to ${email}. Please check your inbox.` };
    }

    return { message: `If ${email} is registered, a password reset link has been dispatched.` };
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

  adminUploadImage(imageData, filename = 'product.jpg') {
    return this._request('/admin/upload-image', {
      method: 'POST',
      body: JSON.stringify({ image_data: imageData, filename })
    }, true);
  }

  adminChangeCredentials(currentPassword, newEmail, newPassword, newName) {
    return this._request('/admin/change-credentials', {
      method: 'POST',
      body: JSON.stringify({
        current_password: currentPassword,
        new_email: newEmail,
        new_password: newPassword,
        new_name: newName
      })
    }, true);
  }
}

window.api = new LakshmiAPI();
