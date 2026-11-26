/**
 * LAKSHMI STORE - Main Customer Application Controller
 * Handles SPA navigation, cart, checkout, live search, and modals
 */

class LakshmiApp {
  constructor() {
    this.cart = this.loadCart();
    this.appliedCoupon = null;
    this.user = null;
    this.currentPincode = localStorage.getItem('ls_pincode') || '600004';
    this.currentProduct = null;
    this.activeVariant = null;
    this.heroSlideIndex = 0;
    this.heroInterval = null;
    this.storeInfo = null;
    this.wishlist = JSON.parse(localStorage.getItem('ls_wishlist') || '[]');
    this.currentLang = localStorage.getItem('ls_lang') || 'en';
  }

  async init() {
    console.log("🌾 Initializing LAKSHMI STORE Client App...");
    await this.fetchStoreInfo();
    await this.checkAuthStatus();
    this.updateCartBadge();
    this.updatePincodeUI();
    this.updateLanguageUI();
    this.setupLiveSearch();
    this.setupHeroSlider();
    this.renderHomePage();
  }

  updateLanguageUI() {
    const label = document.getElementById('lang-label');
    if (label) {
      label.textContent = this.currentLang === 'ta' ? 'English' : 'தமிழ்';
    }
  }

  toggleLanguage() {
    this.currentLang = (this.currentLang === 'ta') ? 'en' : 'ta';
    localStorage.setItem('ls_lang', this.currentLang);
    this.updateLanguageUI();
    window.components.showToast(
      this.currentLang === 'ta' ? "தமிழ் மொழிக்கு மாற்றப்பட்டது (Switched to Tamil)" : "Switched to English",
      "info"
    );
    this.renderHomePage();
  }

  loadCart() {
    try {
      return JSON.parse(localStorage.getItem('ls_cart') || '[]');
    } catch {
      return [];
    }
  }

  saveCart() {
    localStorage.setItem('ls_cart', JSON.stringify(this.cart));
    this.updateCartBadge();
    this.renderCartDrawer();
  }

  async fetchStoreInfo() {
    try {
      this.storeInfo = await window.api.getStoreInfo();
      const phoneElems = document.querySelectorAll('.store-phone-val');
      phoneElems.forEach(el => el.textContent = this.storeInfo.phone);
    } catch (e) {
      console.warn("Could not fetch store settings, using defaults.");
    }
  }

  async checkAuthStatus() {
    if (window.api.token) {
      try {
        const res = await window.api.getMe();
        this.user = res.user;
        this.updateUserUI();
      } catch (e) {
        window.api.setToken(null);
        this.user = null;
        this.updateUserUI();
      }
    } else {
      this.updateUserUI();
    }
  }

  updateUserUI() {
    const authBtn = document.getElementById('header-auth-btn');
    if (!authBtn) return;
    if (this.user) {
      authBtn.innerHTML = `
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
        <span>${this.user.full_name.split(' ')[0]}</span>
      `;
      authBtn.onclick = () => this.navigateTo('my-account');
    } else {
      authBtn.innerHTML = `
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
        <span>Login / Sign Up</span>
      `;
      authBtn.onclick = () => this.openAuthModal();
    }
  }

  updatePincodeUI() {
    const badge = document.getElementById('current-pincode-display');
    if (badge) {
      badge.textContent = this.currentPincode;
    }
  }

  openPincodeModal() {
    const modal = document.getElementById('pincode-modal');
    if (modal) modal.classList.add('active');
  }

  closePincodeModal() {
    const modal = document.getElementById('pincode-modal');
    if (modal) modal.classList.remove('active');
  }

  async setPincode(pin) {
    if (!pin || pin.length !== 6) {
      window.components.showToast("Please enter a valid 6-digit Tamil Nadu PIN code.", "error");
      return;
    }
    try {
      const res = await window.api.checkPincode(pin);
      if (res.is_serviceable) {
        this.currentPincode = pin;
        localStorage.setItem('ls_pincode', pin);
        this.updatePincodeUI();
        this.closePincodeModal();
        window.components.showToast(`Delivery location set to PIN ${pin}! ${res.message}`, "success");
      } else {
        window.components.showToast(res.message, "error");
      }
    } catch {
      window.components.showToast("Could not verify PIN code.", "error");
    }
  }

  // --- Cart Operations ---
  updateCartBadge() {
    const badges = document.querySelectorAll('.cart-badge-count');
    const totalCount = this.cart.reduce((sum, item) => sum + item.quantity, 0);
    badges.forEach(b => {
      b.textContent = totalCount;
      b.style.display = totalCount > 0 ? 'flex' : 'none';
    });
  }

  openCart() {
    this.renderCartDrawer();
    const overlay = document.getElementById('cart-drawer-overlay');
    const drawer = document.getElementById('cart-drawer');
    if (overlay && drawer) {
      overlay.classList.add('active');
      drawer.classList.add('active');
    }
  }

  closeCart() {
    const overlay = document.getElementById('cart-drawer-overlay');
    const drawer = document.getElementById('cart-drawer');
    if (overlay && drawer) {
      overlay.classList.remove('active');
      drawer.classList.remove('active');
    }
  }

  async quickAddToCart(productId, event) {
    if (event) event.stopPropagation();
    try {
      const prod = await window.api.getProduct(productId);
      if (!prod || !prod.variants || prod.variants.length === 0) {
        window.components.showToast("Product unavailable", "error");
        return;
      }
      const variant = prod.variants.find(v => v.is_default) || prod.variants[0];
      this.addToCart(prod, variant, 1);
    } catch (e) {
      window.components.showToast("Failed to add product to cart", "error");
    }
  }

  addToCart(product, variant, qty = 1) {
    const existing = this.cart.find(item => item.variant_id === variant.id);
    const stockAvailable = variant.stock_quantity !== undefined ? variant.stock_quantity : 50;

    if (existing) {
      if (existing.quantity + qty > stockAvailable) {
        window.components.showToast(`Sorry, only ${stockAvailable} units available in stock.`, "error");
        return;
      }
      existing.quantity += qty;
    } else {
      if (qty > stockAvailable) {
        window.components.showToast(`Sorry, only ${stockAvailable} units available in stock.`, "error");
        return;
      }
      this.cart.push({
        product_id: product.id,
        variant_id: variant.id,
        name: product.name,
        tamil_name: product.tamil_name || '',
        variant_name: variant.variant_name,
        weight_or_size: variant.weight_or_size,
        price: variant.selling_price,
        original_price: variant.original_price,
        image_url: (product.images && product.images[0] ? product.images[0].image_url : null) || product.primary_image || '',
        quantity: qty
      });
    }

    this.saveCart();
    window.components.showToast(`Added ${qty}x ${product.name} (${variant.weight_or_size}) to cart!`, "success");
    this.openCart();
  }

  updateCartQty(variantId, delta) {
    const item = this.cart.find(i => i.variant_id === variantId);
    if (!item) return;

    item.quantity += delta;
    if (item.quantity <= 0) {
      this.cart = this.cart.filter(i => i.variant_id !== variantId);
    }
    this.saveCart();
  }

  removeCartItem(variantId) {
    this.cart = this.cart.filter(i => i.variant_id !== variantId);
    this.saveCart();
    window.components.showToast("Item removed from cart.", "info");
  }

  addMonthlyProvisionBasket() {
    const itemsToAdd = [
      {
        variant_id: 'prod-deluxe-ponni-rice-var-3',
        name: 'Thanjavur Aged Deluxe Ponni Boiled Rice',
        weight_or_size: '25 kg Master Sack',
        price: 1499,
        image_url: 'https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=400&q=80',
        quantity: 1
      },
      {
        variant_id: 'prod-udhayam-toor-var-2',
        name: 'Udhayam Premium Toor Dal',
        weight_or_size: '1 kg Economy Pack',
        price: 185,
        image_url: 'https://images.unsplash.com/photo-1585994114434-2e2e7b51fca8?auto=format&fit=crop&w=400&q=80',
        quantity: 1
      },
      {
        variant_id: 'prod-idhayam-gingelly-var-2',
        name: 'Idhayam Pure Gingelly (Sesame) Oil',
        weight_or_size: '1 Litre Bottle',
        price: 380,
        image_url: 'https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?auto=format&fit=crop&w=400&q=80',
        quantity: 1
      },
      {
        variant_id: 'prod-grb-ghee-var-2',
        name: 'GRB Pure Cow Ghee (மணமணக்கும் நெய்)',
        weight_or_size: '500 ml Jar',
        price: 395,
        image_url: 'https://images.unsplash.com/photo-1628088062854-d1870b4553da?auto=format&fit=crop&w=400&q=80',
        quantity: 1
      }
    ];

    itemsToAdd.forEach(item => {
      const existing = this.cart.find(c => c.variant_id === item.variant_id);
      if (existing) {
        existing.quantity += item.quantity;
      } else {
        this.cart.push(item);
      }
    });

    this.saveCart();
    window.components.showToast("🎉 மாதாந்திர குடும்ப மளிகை கூடை கார்ட்டில் சேர்க்கப்பட்டது! (Family Provision Basket added to Cart)", "success");
    this.openCart();
  }

  renderCartDrawer() {
    const container = document.getElementById('cart-items-container');
    const subtotalEl = document.getElementById('cart-subtotal-val');
    const discountEl = document.getElementById('cart-discount-val');
    const deliveryEl = document.getElementById('cart-delivery-val');
    const grandTotalEl = document.getElementById('cart-grand-total-val');
    const freeShipText = document.getElementById('free-ship-text');
    const freeShipFill = document.getElementById('free-ship-progress-fill');

    if (!container) return;

    if (this.cart.length === 0) {
      container.innerHTML = `
        <div style="text-align:center; padding:50px 20px; color:var(--text-muted);">
          <div style="font-size:3rem; margin-bottom:12px;">🛒</div>
          <h4 style="font-size:1.15rem; font-weight:700; color:var(--primary); margin-bottom:6px;">Your Cart is Empty</h4>
          <p style="font-size:0.875rem;">Explore authentic Tamil Nadu groceries, pulses, and festival specials!</p>
          <button class="btn-primary" style="margin-top:20px;" onclick="window.app.closeCart(); window.app.navigateTo('home');">Shop Now</button>
        </div>
      `;
      if (subtotalEl) subtotalEl.textContent = '₹0';
      if (discountEl) discountEl.textContent = '-₹0';
      if (deliveryEl) deliveryEl.textContent = '₹0';
      if (grandTotalEl) grandTotalEl.textContent = '₹0';
      if (freeShipFill) freeShipFill.style.width = '0%';
      return;
    }

    let subtotal = 0;
    container.innerHTML = this.cart.map(item => {
      const lineTotal = item.price * item.quantity;
      subtotal += lineTotal;
      return `
        <div class="cart-item-card">
          <img src="${item.image_url}" class="cart-item-thumb" alt="${item.name}">
          <div class="cart-item-info">
            <h4 class="cart-item-title">${item.name}</h4>
            <div class="cart-item-variant">${item.weight_or_size}</div>
            <div class="cart-item-bottom">
              <span class="cart-item-price">${window.components.formatCurrency(lineTotal)}</span>
              <div class="cart-item-qty-row">
                <button class="cart-qty-btn" onclick="window.app.updateCartQty('${item.variant_id}', -1)">−</button>
                <span style="font-weight:700; font-size:0.9rem; min-width:20px; text-align:center;">${item.quantity}</span>
                <button class="cart-qty-btn" onclick="window.app.updateCartQty('${item.variant_id}', 1)">+</button>
              </div>
            </div>
          </div>
        </div>
      `;
    }).join('');

    const thresh = this.storeInfo ? this.storeInfo.free_delivery_threshold : 499;
    const defFee = this.storeInfo ? this.storeInfo.delivery_fee : 40;

    let discount = 0;
    if (this.appliedCoupon) {
      discount = this.appliedCoupon.discount;
    }

    const netSubtotal = Math.max(0, subtotal - discount);
    const deliveryFee = netSubtotal >= thresh || netSubtotal === 0 ? 0 : defFee;
    const grandTotal = netSubtotal + deliveryFee;

    if (subtotalEl) subtotalEl.textContent = window.components.formatCurrency(subtotal);
    if (discountEl) discountEl.textContent = discount > 0 ? `-${window.components.formatCurrency(discount)}` : '₹0';
    if (deliveryEl) deliveryEl.textContent = deliveryFee === 0 ? 'FREE' : window.components.formatCurrency(deliveryFee);
    if (grandTotalEl) grandTotalEl.textContent = window.components.formatCurrency(grandTotal);

    if (freeShipText && freeShipFill) {
      if (netSubtotal >= thresh) {
        freeShipText.textContent = "🎉 Congratulations! You have unlocked FREE Delivery!";
        freeShipFill.style.width = '100%';
      } else {
        const diff = thresh - netSubtotal;
        freeShipText.textContent = `Add ${window.components.formatCurrency(diff)} more for FREE Delivery!`;
        const pct = Math.min(100, Math.round((netSubtotal / thresh) * 100));
        freeShipFill.style.width = `${pct}%`;
      }
    }
  }

  async applyCouponCode() {
    const input = document.getElementById('coupon-code-input');
    if (!input || !input.value.trim()) {
      window.components.showToast("Please enter a coupon code.", "error");
      return;
    }
    const code = input.value.trim().toUpperCase();
    const subtotal = this.cart.reduce((s, i) => s + (i.price * i.quantity), 0);

    try {
      const res = await window.api.applyCoupon(code, subtotal);
      this.appliedCoupon = res;
      window.components.showToast(`Coupon '${code}' applied! Saved ${window.components.formatCurrency(res.discount)}.`, "success");
      this.renderCartDrawer();
    } catch (e) {
      window.components.showToast(e.message || "Invalid coupon code", "error");
    }
  }

  // --- Hero Banner Autoplay Slider ---
  setupHeroSlider() {
    const slides = document.querySelectorAll('.hero-slide');
    const dotsContainer = document.querySelector('.slider-dots');
    if (!slides.length || !dotsContainer) return;

    dotsContainer.innerHTML = '';
    slides.forEach((_, idx) => {
      const dot = document.createElement('div');
      dot.className = `slider-dot ${idx === 0 ? 'active' : ''}`;
      dot.onclick = () => this.goToSlide(idx);
      dotsContainer.appendChild(dot);
    });

    if (this.heroInterval) clearInterval(this.heroInterval);
    this.heroInterval = setInterval(() => {
      this.nextSlide();
    }, 5500);
  }

  goToSlide(idx) {
    const slides = document.querySelectorAll('.hero-slide');
    const dots = document.querySelectorAll('.slider-dot');
    if (!slides.length) return;

    slides.forEach(s => s.classList.remove('active'));
    dots.forEach(d => d.classList.remove('active'));

    this.heroSlideIndex = (idx + slides.length) % slides.length;
    slides[this.heroSlideIndex].classList.add('active');
    if (dots[this.heroSlideIndex]) dots[this.heroSlideIndex].classList.add('active');
  }

  nextSlide() {
    this.goToSlide(this.heroSlideIndex + 1);
  }

  prevSlide() {
    this.goToSlide(this.heroSlideIndex - 1);
  }

  // --- Live Search ---
  setupLiveSearch() {
    const searchInput = document.getElementById('main-search-input');
    const dropdown = document.getElementById('search-suggestions-box');
    if (!searchInput || !dropdown) return;

    let debounceTimer = null;
    searchInput.addEventListener('input', (e) => {
      clearTimeout(debounceTimer);
      const query = e.target.value.trim();
      if (!query) {
        dropdown.style.display = 'none';
        return;
      }
      debounceTimer = setTimeout(async () => {
        try {
          const results = await window.api.liveSearch(query);
          if (results.length === 0) {
            dropdown.innerHTML = `<div style="padding:16px; text-align:center; color:var(--text-muted); font-size:0.875rem;">No products found for "${query}"</div>`;
          } else {
            dropdown.innerHTML = results.map(item => `
              <div class="suggestion-item" onclick="window.app.openProductModal('${item.id}')">
                <img src="${item.image_url || 'https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=100&q=80'}" class="suggestion-thumb" alt="${item.name}">
                <div class="suggestion-details">
                  <div class="suggestion-title">${item.name}</div>
                  ${item.tamil_name ? `<div class="suggestion-tamil">${item.tamil_name}</div>` : ''}
                  <span class="suggestion-price">${window.components.formatCurrency(item.min_price)} (${item.default_variant || '1 Unit'})</span>
                </div>
              </div>
            `).join('');
          }
          dropdown.style.display = 'block';
        } catch {
          dropdown.style.display = 'none';
        }
      }, 250);
    });

    document.addEventListener('click', (e) => {
      if (!searchInput.contains(e.target) && !dropdown.contains(e.target)) {
        dropdown.style.display = 'none';
      }
    });
  }

  // --- Product Detail Modal ---
  async openProductModal(productId) {
    try {
      const p = await window.api.getProduct(productId);
      this.currentProduct = p;
      this.activeVariant = p.variants.find(v => v.is_default) || p.variants[0];

      const modal = document.getElementById('product-detail-modal');
      const body = document.getElementById('product-modal-content');
      if (!modal || !body) return;

      const primaryImg = (p.images && p.images[0] ? p.images[0].image_url : null) || 'https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=600&q=80';

      body.innerHTML = `
        <div class="product-detail-layout">
          <!-- Gallery -->
          <div>
            <div class="gallery-main-image">
              <img id="modal-main-img" src="${primaryImg}" alt="${p.name}">
            </div>
            <div class="gallery-thumbs-row">
              ${(p.images || []).map((img, i) => `
                <button class="thumb-btn ${i === 0 ? 'active' : ''}" onclick="window.app.switchModalImage('${img.image_url}', this)">
                  <img src="${img.image_url}" alt="${p.name}">
                </button>
              `).join('')}
            </div>
          </div>

          <!-- Product Details -->
          <div>
            <div class="detail-brand">${p.brand || 'LAKSHMI STORE'}</div>
            <h2 class="detail-title">${p.name}</h2>
            ${p.tamil_name ? `<div class="detail-tamil">${p.tamil_name}</div>` : ''}

            <div class="product-rating-line" style="margin-bottom:14px;">
              <span class="rating-star-badge">★ ${p.rating || '4.8'}</span>
              <span style="font-weight:600;">(${p.review_count || 12} customer reviews)</span>
              <span style="color:var(--text-light);">• In Stock</span>
            </div>

            <div class="detail-price-box">
              <span class="detail-current-price" id="modal-selling-price">${window.components.formatCurrency(this.activeVariant.selling_price)}</span>
              <span class="detail-original-price" id="modal-original-price">${window.components.formatCurrency(this.activeVariant.original_price)}</span>
              <span class="discount-pill" id="modal-discount-pill">${this.activeVariant.discount_percent || 0}% OFF</span>
            </div>

            <!-- Variant Selector -->
            <div class="variant-pills-label">Available Weights & Sizes:</div>
            <div class="variant-pills-row" id="modal-variants-list">
              ${p.variants.map(v => `
                <button class="variant-pill ${v.id === this.activeVariant.id ? 'active' : ''}" onclick="window.app.selectVariant('${v.id}')">
                  ${v.weight_or_size}
                </button>
              `).join('')}
            </div>

            <div id="modal-stock-badge" class="stock-status-badge ${this.activeVariant.stock_quantity > 10 ? 'stock-in' : 'stock-low'}">
              ● ${this.activeVariant.stock_quantity > 0 ? `In Stock (${this.activeVariant.stock_quantity} available)` : 'Out of Stock'}
            </div>

            <!-- Quantity & Actions -->
            <div class="quantity-action-row">
              <div class="qty-counter">
                <button class="qty-btn" onclick="window.app.changeModalQty(-1)">−</button>
                <span class="qty-val" id="modal-qty-val">1</span>
                <button class="qty-btn" onclick="window.app.changeModalQty(1)">+</button>
              </div>

              <button class="btn-primary" style="flex:1;" onclick="window.app.modalAddToCart()">
                Add to Cart
              </button>
              <button class="btn-buy-now" style="padding:12px 24px; font-size:0.95rem;" onclick="window.app.modalBuyNow()">
                Buy Now
              </button>
            </div>

            <!-- PIN Code Delivery Check -->
            <div class="pincode-checker-box">
              <div style="font-weight:700; font-size:0.875rem; color:var(--primary); display:flex; align-items:center; gap:6px;">
                <span>🚚</span> Check Tamil Nadu Delivery Availability
              </div>
              <div class="pincode-input-row">
                <input type="text" id="modal-pincode-input" value="${this.currentPincode}" maxlength="6" placeholder="Enter 6-digit PIN code">
                <button onclick="window.app.checkModalPincode()">Check</button>
              </div>
              <div class="pincode-status-text" id="modal-pincode-msg" style="color:#2E7D32;">
                ✓ Express 24-hour delivery available in ${this.currentPincode}!
              </div>
            </div>

            <!-- Product Tabs -->
            <div class="detail-tabs-nav">
              <button class="tab-btn active" onclick="window.app.switchModalTab('desc', this)">Description</button>
              <button class="tab-btn" onclick="window.app.switchModalTab('specs', this)">Specifications</button>
              <button class="tab-btn" onclick="window.app.switchModalTab('ingredients', this)">Ingredients</button>
              <button class="tab-btn" onclick="window.app.switchModalTab('reviews', this)">Reviews (${(p.reviews || []).length})</button>
            </div>

            <div class="tab-content" id="modal-tab-desc">
              <p>${p.description}</p>
              ${p.manufacturing_info ? `<p style="margin-top:10px;"><strong>Manufacturing & Sourcing:</strong> ${p.manufacturing_info}</p>` : ''}
              ${p.expiry_info ? `<p style="margin-top:4px;"><strong>Shelf Life & Expiry:</strong> ${p.expiry_info}</p>` : ''}
            </div>

            <div class="tab-content" id="modal-tab-specs" style="display:none;">
              <p>${p.specifications || 'Standard supermarket packaging, food-grade verified.'}</p>
            </div>

            <div class="tab-content" id="modal-tab-ingredients" style="display:none;">
              <p>${p.ingredients || '100% pure authentic South Indian ingredients. No artificial colorings added.'}</p>
            </div>

            <div class="tab-content" id="modal-tab-reviews" style="display:none;">
              <div style="margin-bottom:18px;">
                <h4 style="font-weight:700; color:var(--primary); margin-bottom:8px;">Customer Ratings & Experiences</h4>
                ${(p.reviews || []).map(r => `
                  <div style="border-bottom:1px solid var(--border-light); padding:10px 0;">
                    <div style="display:flex; justify-content:space-between; font-weight:700; font-size:0.875rem;">
                      <span>${r.user_name}</span>
                      <span style="color:#F59E0B;">★ ${r.rating}/5</span>
                    </div>
                    <p style="font-size:0.85rem; color:var(--text-muted); margin-top:4px;">${r.comment}</p>
                  </div>
                `).join('')}
              </div>

              <!-- Write Review Form -->
              <div style="background:var(--cream-light); border-radius:var(--radius-md); padding:16px;">
                <h5 style="font-weight:700; color:var(--primary); margin-bottom:8px;">Write a Review</h5>
                <div style="display:flex; gap:8px; margin-bottom:8px;">
                  <select id="review-rating-select" style="background:#FFF; padding:6px 10px; border-radius:var(--radius-sm); font-weight:700;">
                    <option value="5">★★★★★ (5 - Excellent)</option>
                    <option value="4">★★★★☆ (4 - Very Good)</option>
                    <option value="3">★★★☆☆ (3 - Good)</option>
                  </select>
                </div>
                <textarea id="review-comment-input" rows="2" placeholder="Share your experience with this product..." style="width:100%; background:#FFF; border:1px solid var(--border-light); border-radius:var(--radius-sm); padding:8px; font-size:0.875rem;"></textarea>
                <button class="btn-primary" style="margin-top:8px; padding:8px 16px; font-size:0.825rem;" onclick="window.app.submitProductReview('${p.id}')">Submit Review</button>
              </div>
            </div>

          </div>
        </div>
      `;

      modal.classList.add('active');
    } catch (e) {
      window.components.showToast("Failed to load product details.", "error");
    }
  }

  closeProductModal() {
    const modal = document.getElementById('product-detail-modal');
    if (modal) modal.classList.remove('active');
  }

  switchModalImage(url, btn) {
    const mainImg = document.getElementById('modal-main-img');
    if (mainImg) mainImg.src = url;
    document.querySelectorAll('.thumb-btn').forEach(b => b.classList.remove('active'));
    if (btn) btn.classList.add('active');
  }

  selectVariant(variantId) {
    if (!this.currentProduct) return;
    const variant = this.currentProduct.variants.find(v => v.id === variantId);
    if (!variant) return;

    this.activeVariant = variant;
    document.querySelectorAll('.variant-pill').forEach(b => {
      b.classList.toggle('active', b.textContent.trim() === variant.weight_or_size);
    });

    const sellEl = document.getElementById('modal-selling-price');
    const origEl = document.getElementById('modal-original-price');
    const discEl = document.getElementById('modal-discount-pill');
    const stockEl = document.getElementById('modal-stock-badge');

    if (sellEl) sellEl.textContent = window.components.formatCurrency(variant.selling_price);
    if (origEl) origEl.textContent = window.components.formatCurrency(variant.original_price);
    if (discEl) discEl.textContent = `${variant.discount_percent || 0}% OFF`;
    if (stockEl) {
      stockEl.className = `stock-status-badge ${variant.stock_quantity > 10 ? 'stock-in' : 'stock-low'}`;
      stockEl.innerHTML = `● ${variant.stock_quantity > 0 ? `In Stock (${variant.stock_quantity} available)` : 'Out of Stock'}`;
    }
  }

  changeModalQty(delta) {
    const valEl = document.getElementById('modal-qty-val');
    if (!valEl) return;
    let curr = parseInt(valEl.textContent) || 1;
    curr = Math.max(1, curr + delta);
    valEl.textContent = curr;
  }

  modalAddToCart() {
    if (!this.currentProduct || !this.activeVariant) return;
    const qty = parseInt(document.getElementById('modal-qty-val').textContent) || 1;
    this.addToCart(this.currentProduct, this.activeVariant, qty);
    this.closeProductModal();
  }

  modalBuyNow() {
    if (!this.currentProduct || !this.activeVariant) return;
    const qty = parseInt(document.getElementById('modal-qty-val').textContent) || 1;
    this.addToCart(this.currentProduct, this.activeVariant, qty);
    this.closeProductModal();
    this.navigateTo('checkout');
  }

  async checkModalPincode() {
    const pin = document.getElementById('modal-pincode-input').value.trim();
    const msg = document.getElementById('modal-pincode-msg');
    if (!pin || pin.length !== 6) {
      if (msg) {
        msg.style.color = '#D32F2F';
        msg.textContent = 'Please enter a valid 6-digit Tamil Nadu PIN code.';
      }
      return;
    }
    const res = await window.api.checkPincode(pin);
    if (msg) {
      msg.style.color = res.is_serviceable ? '#2E7D32' : '#D32F2F';
      msg.textContent = res.message;
    }
  }

  switchModalTab(tabName, btn) {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(c => c.style.display = 'none');
    if (btn) btn.classList.add('active');
    const target = document.getElementById(`modal-tab-${tabName}`);
    if (target) target.style.display = 'block';
  }

  async submitProductReview(productId) {
    const rating = document.getElementById('review-rating-select').value;
    const comment = document.getElementById('review-comment-input').value.trim();
    if (!comment) {
      window.components.showToast("Please enter a review comment.", "error");
      return;
    }
    try {
      await window.api.submitReview(productId, { rating: parseInt(rating), comment });
      window.components.showToast("Thank you! Your review has been submitted.", "success");
      this.openProductModal(productId);
    } catch (e) {
      window.components.showToast(e.message || "Could not submit review", "error");
    }
  }

  // --- SPA Navigation ---
  navigateTo(view, param = null) {
    window.scrollTo({ top: 0, behavior: 'smooth' });
    const content = document.getElementById('app-main-content');
    if (!content) return;

    if (view === 'home') {
      this.renderHomePage();
    } else if (view === 'category') {
      this.renderCategoryPage(param);
    } else if (view === 'all-categories') {
      this.renderAllCategoriesPage();
    } else if (view === 'festivals') {
      this.renderFestivalsPage(param);
    } else if (view === 'checkout') {
      this.renderCheckoutPage();
    } else if (view === 'my-account') {
      this.renderMyAccountPage();
    } else if (view === 'order-track') {
      this.renderOrderTrackingPage(param);
    }
  }

  navigateToCategory(slug) {
    this.navigateTo('category', slug);
  }

  // --- Render Views ---
  async renderHomePage() {
    const main = document.getElementById('app-main-content');
    if (!main) return;

    // Show Hero Slider on home
    const heroSection = document.getElementById('hero-slider-section');
    if (heroSection) heroSection.style.display = 'block';

    const categories = await window.api.getCategories();
    const freshVegetables = await window.api.getProducts({ category: 'fresh-vegetables', limit: 8 });
    const sportsProds = await window.api.getProducts({ category: 'sports-and-fitness', limit: 6 });
    const featuredProds = await window.api.getProducts({ featured: '1', limit: 8 });
    const dailyEssentials = await window.api.getProducts({ daily_essential: '1', limit: 8 });
    const bestsellers = await window.api.getProducts({ bestseller: '1', limit: 8 });
    const newArrivals = await window.api.getProducts({ new_arrival: '1', limit: 4 });
    const festivals = await window.api.getFestivals();

    main.innerHTML = `
      <!-- 2. Rotating Promo Banners Strip -->
      <section style="background:var(--cream); padding:14px 20px; border-bottom:1px solid var(--border-light);">
        <div class="section-container" style="padding:0; display:flex; justify-content:space-around; align-items:center; flex-wrap:wrap; gap:16px;">
          <div style="display:flex; align-items:center; gap:10px;">
            <span style="font-size:1.4rem;">🌾</span>
            <div>
              <strong style="color:var(--primary); font-size:0.95rem;">Tamil Nadu Express Delivery</strong>
              <div style="font-size:0.775rem; color:var(--text-muted);">Mylapore, Madurai, Coimbatore & All Districts</div>
            </div>
          </div>
          <div style="display:flex; align-items:center; gap:10px;">
            <span style="font-size:1.4rem;">🏷️</span>
            <div>
              <strong style="color:var(--terracotta); font-size:0.95rem;">Use Code: VANAKKAM10</strong>
              <div style="font-size:0.775rem; color:var(--text-muted);">Get 10% OFF on your first grocery basket</div>
            </div>
          </div>
          <div style="display:flex; align-items:center; gap:10px;">
            <span style="font-size:1.4rem;">🚚</span>
            <div>
              <strong style="color:var(--gold); font-size:0.95rem;">FREE Delivery on ₹499+</strong>
              <div style="font-size:0.775rem; color:var(--text-muted);">Zero delivery fee across Tamil Nadu</div>
            </div>
          </div>
        </div>
      </section>

      <!-- WhatsApp Handwritten List / Photo Order Banner ("போட்டோ அனுப்பி ஆர்டர்") -->
      <section class="section-container" style="margin-top:20px; margin-bottom:10px;">
        <div style="background:linear-gradient(135deg, #1B5E20 0%, #2E7D32 60%, #15803D 100%); border-radius:18px; padding:22px 28px; color:#FFFFFF; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:20px; box-shadow:0 6px 20px rgba(27,94,32,0.22); border:2px solid #86EFAC;">
          <div style="display:flex; align-items:center; gap:18px; max-width:680px;">
            <div style="width:62px; height:62px; background:rgba(255,255,255,0.2); border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:2rem; flex-shrink:0;">
              📝
            </div>
            <div>
              <div style="display:inline-block; background:#FEF08A; color:#854D0E; font-size:0.75rem; font-weight:800; padding:2px 10px; border-radius:9999px; margin-bottom:6px; letter-spacing:0.04em;">
                ⚡ EASY 1-MINUTE ORDERING
              </div>
              <h3 style="font-size:1.35rem; font-weight:800; margin:0 0 6px 0; color:#FFFFFF;">
                மளிகை லிஸ்ட் சீட்டை போட்டோ எடுத்து அனுப்புங்க!
              </h3>
              <p style="margin:0; font-size:0.9rem; color:rgba(255,255,255,0.92); line-height:1.4;">
                Take a photo of your handwritten grocery list or send items on WhatsApp. Our store assistants will pack & deliver straight to your home!
              </p>
            </div>
          </div>
          <div>
            <a href="https://wa.me/919840155667?text=Vanakkam%20Lakshmi%20Store%2C%20I%20am%20sending%20my%20grocery%20list%20photo%20for%20order%20packing." 
               target="_blank" class="btn-primary" 
               style="background:#25D366; color:#0B2C1B; font-weight:800; font-size:1rem; padding:12px 24px; border-radius:12px; display:inline-flex; align-items:center; gap:10px; text-decoration:none; box-shadow:0 4px 12px rgba(0,0,0,0.2);">
              <span style="font-size:1.3rem;">💬</span>
              <span>Send List on WhatsApp →</span>
            </a>
          </div>
        </div>
      </section>

      <!-- 3. Shop by Category -->
      <section class="section-container">
        <div class="section-header">
          <div class="section-title-wrap">
            <span class="section-badge">All-in-One Supermarket</span>
            <h2 class="section-title">Shop by Category</h2>
            <span class="section-tamil-title">அனைத்து மளிகை மற்றும் வீட்டுப் பொருட்கள்</span>
          </div>
          <a href="javascript:void(0)" class="view-all-link" onclick="window.app.navigateTo('all-categories')">
            View All 26 Categories →
          </a>
        </div>
        <div class="category-grid">
          ${categories.slice(0, 12).map(c => window.components.renderCategoryCard(c)).join('')}
        </div>
      </section>

      <!-- 4. Best Sellers -->
      <section class="section-container" style="background:var(--white); border-radius:var(--radius-xl); margin:20px auto; padding:36px 24px; box-shadow:var(--shadow-sm);">
        <div class="section-header">
          <div class="section-title-wrap">
            <span class="section-badge">Customer Favorites</span>
            <h2 class="section-title">Best Sellers</h2>
            <span class="section-tamil-title">அதிகம் விற்பனையாகும் பொருட்கள்</span>
          </div>
        </div>
        <div class="product-grid">
          ${bestsellers.map(p => window.components.renderProductCard(p)).join('')}
        </div>
      </section>

      <!-- Monthly Family Provision Basket ("மாதாந்திர குடும்ப மளிகை கூடை") -->
      <section class="section-container" style="margin-top:20px; margin-bottom:24px;">
        <div style="background:linear-gradient(135deg, #FFFDF7 0%, #FFF8E7 100%); border:2px solid #B68A42; border-radius:20px; padding:30px 26px; box-shadow:0 6px 20px rgba(182,138,66,0.12);">
          <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:18px; margin-bottom:20px;">
            <div>
              <div style="display:inline-flex; align-items:center; gap:6px; background:#145A38; color:#B68A42; padding:4px 12px; border-radius:9999px; font-size:0.75rem; font-weight:800; margin-bottom:8px;">
                <span>🧺</span> TAMIL NADU FAMILY PROVISION SPECIAL
              </div>
              <h2 style="font-size:1.65rem; font-weight:800; color:#145A38; margin:0 0 6px 0;">
                மாதாந்திர குடும்ப மளிகை கூடை (Monthly Family Provision Basket)
              </h2>
              <div style="font-size:0.9rem; color:#4B5563;">
                Complete 30-day household pack: Ponni Rice 25kg, Udhayam Toor Dal, Idhayam Gingelly Oil, GRB Cow Ghee & Daily Masalas.
              </div>
            </div>
            <div style="text-align:right;">
              <div style="font-size:0.8rem; color:#9CA3AF; text-decoration:line-through;">Original MRP: ₹2,850</div>
              <div style="font-size:1.8rem; font-weight:900; color:#145A38;">₹2,459 <span style="font-size:0.85rem; color:#2E7D32; font-weight:700;">(Save ₹391)</span></div>
              <span style="background:#E8F5E9; color:#166534; font-size:0.75rem; font-weight:800; padding:2px 8px; border-radius:4px;">FREE Delivery Across Tamil Nadu</span>
            </div>
          </div>

          <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:12px; margin-bottom:20px;">
            <div style="background:#FFFFFF; border:1px solid #E5E7EB; border-radius:8px; padding:10px; display:flex; align-items:center; gap:10px;">
              <span style="font-size:1.5rem;">🌾</span>
              <div>
                <strong style="font-size:0.82rem; color:#145A38;">Ponni Rice (25kg Master Sack)</strong>
                <div style="font-size:0.72rem; color:#6B7280;">Aged Boiled Rice</div>
              </div>
            </div>
            <div style="background:#FFFFFF; border:1px solid #E5E7EB; border-radius:8px; padding:10px; display:flex; align-items:center; gap:10px;">
              <span style="font-size:1.5rem;">🍲</span>
              <div>
                <strong style="font-size:0.82rem; color:#145A38;">Udhayam Toor Dal (1kg)</strong>
                <div style="font-size:0.72rem; color:#6B7280;">1st Grade Sambar Dal</div>
              </div>
            </div>
            <div style="background:#FFFFFF; border:1px solid #E5E7EB; border-radius:8px; padding:10px; display:flex; align-items:center; gap:10px;">
              <span style="font-size:1.5rem;">🫗</span>
              <div>
                <strong style="font-size:0.82rem; color:#145A38;">Idhayam Gingelly Oil (1L)</strong>
                <div style="font-size:0.72rem; color:#6B7280;">Pure Chekku Oil</div>
              </div>
            </div>
            <div style="background:#FFFFFF; border:1px solid #E5E7EB; border-radius:8px; padding:10px; display:flex; align-items:center; gap:10px;">
              <span style="font-size:1.5rem;">🧈</span>
              <div>
                <strong style="font-size:0.82rem; color:#145A38;">GRB Cow Ghee (500ml)</strong>
                <div style="font-size:0.72rem; color:#6B7280;">Aroma Cow Ghee</div>
              </div>
            </div>
          </div>

          <div style="display:flex; justify-content:flex-end;">
            <button class="btn-primary" onclick="window.app.addMonthlyProvisionBasket()" 
                    style="background:#145A38; font-weight:800; font-size:0.95rem; padding:12px 24px; border-radius:8px; display:inline-flex; align-items:center; gap:8px;">
              <span>🛒</span> Add Full Family Basket to Cart (₹2,459)
            </button>
          </div>
        </div>
      </section>

      <!-- 5. Daily Essentials -->
      <section class="section-container">
        <div class="section-header">
          <div class="section-title-wrap">
            <span class="section-badge">Daily Kitchen Staples</span>
            <h2 class="section-title">Daily Essentials</h2>
            <span class="section-tamil-title">தினசரி சமையலறை அத்தியாவசியங்கள்</span>
          </div>
        </div>
        <div class="product-grid">
          ${dailyEssentials.map(p => window.components.renderProductCard(p)).join('')}
        </div>
      </section>

      <!-- 6. Fresh Farm Vegetables Spotlight ("பச்சை காய்கறிகள்") -->
      ${freshVegetables.length > 0 ? `
        <section class="section-container" style="background:#F0FDF4; border:1px solid #BBF7D0; border-radius:var(--radius-xl); padding:32px 24px; margin:24px auto;">
          <div class="section-header">
            <div class="section-title-wrap">
              <span class="section-badge" style="background:#2E7D32; color:#FFF;">Farm Fresh Daily Harvest</span>
              <h2 class="section-title" style="color:#145A38;">Fresh Farm Vegetables</h2>
              <span class="section-tamil-title">பச்சை காய்கறிகள் & சாம்பார் காய்கள்</span>
            </div>
            <a href="javascript:void(0)" class="view-all-link" onclick="window.app.navigateToCategory('fresh-vegetables')" style="color:#15803D;">
              View All Farm Vegetables →
            </a>
          </div>
          <div class="product-grid">
            ${freshVegetables.map(p => window.components.renderProductCard(p)).join('')}
          </div>
        </section>
      ` : ''}

      <!-- 7. Sports & Fitness Equipment Spotlight -->
      ${sportsProds.length > 0 ? `
        <section class="section-container" style="background:#EFF6FF; border:1px solid #BFDBFE; border-radius:var(--radius-xl); padding:32px 24px; margin:24px auto;">
          <div class="section-header">
            <div class="section-title-wrap">
              <span class="section-badge" style="background:#1D4ED8; color:#FFF;">Active Living & Recreation</span>
              <h2 class="section-title" style="color:#1E3A8A;">Sports, Carrom & Fitness</h2>
              <span class="section-tamil-title">விளையாட்டுப் பொருட்கள் & உடற்பயிற்சி</span>
            </div>
            <a href="javascript:void(0)" class="view-all-link" onclick="window.app.navigateToCategory('sports-and-fitness')" style="color:#1D4ED8;">
              View All Sports Gear →
            </a>
          </div>
          <div class="product-grid">
            ${sportsProds.map(p => window.components.renderProductCard(p)).join('')}
          </div>
        </section>
      ` : ''}

      <!-- 6 & 11. Festival Shopping Showcase -->
      <section class="section-container" style="background:linear-gradient(135deg, #581845 0%, #800020 50%, #B68A42 100%); border-radius:var(--radius-xl); color:#FFF; padding:44px 32px; margin:40px auto; position:relative; overflow:hidden;">
        <div style="position:relative; z-index:5;">
          <div style="display:inline-block; background:rgba(255,255,255,0.2); padding:4px 14px; border-radius:var(--radius-full); font-weight:700; font-size:0.85rem; margin-bottom:12px; color:#FFD54F;">
            🌾 தமிழ் பாரம்பரிய பண்டிகைகள்
          </div>
          <h2 style="font-size:2.4rem; font-weight:800; line-height:1.2; margin-bottom:8px;">Festival Shopping Collections</h2>
          <p style="font-size:1.1rem; max-width:620px; color:rgba(255,255,255,0.9); margin-bottom:24px;">
            Pongal, Tamil New Year, Deepavali, and Ayudha Pooja special bundles, pooja kits, and celebratory sweets.
          </p>
          <button class="btn-primary" style="background:#FFD54F; color:#1C2520;" onclick="window.app.navigateTo('festivals')">
            Explore Festival Hub →
          </button>
        </div>
      </section>

      <!-- 8. Traditional Tamil Nadu Grocery Collection -->
      <section class="section-container">
        <div class="section-header">
          <div class="section-title-wrap">
            <span class="section-badge">Pure Heritage Sourcing</span>
            <h2 class="section-title">Traditional Tamil Nadu Collection</h2>
            <span class="section-tamil-title">பாரம்பரிய அரிசி, செக்கு எண்ணெய் & மசாலா</span>
          </div>
        </div>
        <div class="product-grid">
          ${featuredProds.map(p => window.components.renderProductCard(p)).join('')}
        </div>
      </section>

      <!-- 12. Newly Arrived Products -->
      ${newArrivals.length > 0 ? `
        <section class="section-container" style="background:var(--white); border-radius:var(--radius-xl); padding:36px 24px; box-shadow:var(--shadow-sm);">
          <div class="section-header">
            <div class="section-title-wrap">
              <span class="section-badge">Fresh In Stock</span>
              <h2 class="section-title">Newly Arrived Products</h2>
              <span class="section-tamil-title">புதிதாக வந்துள்ள பொருட்கள்</span>
            </div>
          </div>
          <div class="product-grid">
            ${newArrivals.map(p => window.components.renderProductCard(p)).join('')}
          </div>
        </section>
      ` : ''}

      <!-- 14. Customer Testimonials -->
      <section class="section-container" style="margin-top:30px;">
        <div class="section-header" style="text-align:center; display:block; margin-bottom:32px;">
          <span class="section-badge">Over 1,00,000 Happy Homes</span>
          <h2 class="section-title">Loved by Families Across Tamil Nadu</h2>
          <span class="section-tamil-title">வாடிக்கையாளர்களின் நன்மதிப்பைப் பெற்ற லட்சுமி ஸ்டோர்</span>
        </div>
        <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:24px;">
          ${[
            { name: "K. Meenakshi Sundaram", location: "Mylapore, Chennai", comment: "We have been buying our monthly provisions from Lakshmi Store. The Udhayam Toor dal and Idhayam Gingelly oil are always fresh and unadulterated." },
            { name: "Dr. Senthil Kumar", location: "KK Nagar, Madurai", comment: "The Ponni rice quality is unmatched. Delivered right to our doorstep with real-time WhatsApp updates. Very trustworthy!" },
            { name: "Anand & Priya", location: "RS Puram, Coimbatore", comment: "Ordered the full Pongal festival combo. Clay pot, sugarcane, raw rice, jaggery and ghee all arrived in perfect packaging." }
          ].map(t => window.components.renderTestimonialCard(t)).join('')}
        </div>
      </section>
    `;
  }

  async renderCategoryPage(slug) {
    const main = document.getElementById('app-main-content');
    const heroSection = document.getElementById('hero-slider-section');
    if (heroSection) heroSection.style.display = 'none';

    try {
      const cat = await window.api.getCategory(slug);
      let themeClass = 'theme-grocery';
      if (slug.includes('oil')) themeClass = 'theme-oils';
      if (slug.includes('snack')) themeClass = 'theme-snacks';
      if (slug.includes('personal')) themeClass = 'theme-personal';
      if (slug.includes('cleaning')) themeClass = 'theme-cleaning';
      if (slug.includes('sport')) themeClass = 'theme-sports';
      if (slug.includes('kitchen') || slug.includes('plastic')) themeClass = 'theme-household';

      main.innerHTML = `
        <div class="${themeClass}">
          <!-- Category Hero -->
          <div class="category-hero" style="padding:48px 24px; border-bottom:4px solid var(--gold);">
            <div class="section-container" style="padding:0;">
              <div style="font-size:0.85rem; margin-bottom:8px; opacity:0.9;">
                <a href="javascript:void(0)" onclick="window.app.navigateTo('home')">Home</a> / 
                <a href="javascript:void(0)" onclick="window.app.navigateTo('all-categories')">Categories</a> / 
                <strong>${cat.name}</strong>
              </div>
              <h1 style="font-size:2.6rem; font-weight:800; margin-bottom:6px;">${cat.name}</h1>
              ${cat.tamil_name ? `<div style="font-family:var(--font-tamil); font-size:1.4rem; color:var(--cream); margin-bottom:12px;">${cat.tamil_name}</div>` : ''}
              <p style="font-size:1.05rem; max-width:700px; opacity:0.9;">${cat.description}</p>
            </div>
          </div>

          <!-- Product Listing -->
          <div class="section-container">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:24px; padding-bottom:14px; border-bottom:1px solid var(--border-light);">
              <span style="font-weight:700; color:var(--text-muted);">${cat.products ? cat.products.length : 0} items available</span>
              <div style="display:flex; align-items:center; gap:8px;">
                <label style="font-size:0.85rem; font-weight:700; color:var(--text-muted);">Sort By:</label>
                <select style="background:#FFF; border:1px solid var(--border-light); border-radius:var(--radius-sm); padding:6px 12px; font-weight:600;">
                  <option>Featured & Popular</option>
                  <option>Price: Low to High</option>
                  <option>Price: High to Low</option>
                  <option>Customer Rating</option>
                </select>
              </div>
            </div>

            <div class="product-grid">
              ${(cat.products || []).map(p => window.components.renderProductCard(p)).join('')}
            </div>
          </div>
        </div>
      `;
    } catch (e) {
      main.innerHTML = `<div class="section-container" style="text-align:center; padding:80px 20px;"><h2>Category Not Found</h2><button class="btn-primary" style="margin-top:20px;" onclick="window.app.navigateTo('home')">Return Home</button></div>`;
    }
  }

  async renderAllCategoriesPage() {
    const main = document.getElementById('app-main-content');
    const heroSection = document.getElementById('hero-slider-section');
    if (heroSection) heroSection.style.display = 'none';

    const categories = await window.api.getCategories();

    main.innerHTML = `
      <div class="section-container">
        <div class="section-header" style="margin-bottom:32px;">
          <div class="section-title-wrap">
            <span class="section-badge">Departmental Store Catalog (A to Z)</span>
            <h1 class="section-title">All Product Categories</h1>
            <span class="section-tamil-title">அனைத்து மளிகை மற்றும் வீட்டு உபயோக பிரிவுகள்</span>
          </div>
        </div>

        <div class="category-grid" style="grid-template-columns:repeat(auto-fill, minmax(200px, 1fr)); gap:20px;">
          ${categories.map(c => window.components.renderCategoryCard(c)).join('')}
        </div>
      </div>
    `;
  }

  async renderFestivalsPage(selectedSlug = null) {
    const main = document.getElementById('app-main-content');
    const heroSection = document.getElementById('hero-slider-section');
    if (heroSection) heroSection.style.display = 'none';

    const festivals = await window.api.getFestivals();
    const activeFest = festivals.find(f => f.slug === selectedSlug) || festivals[0];

    main.innerHTML = `
      <div class="theme-festivals">
        <div class="category-hero" style="padding:60px 24px; border-bottom:4px solid var(--gold);">
          <div class="section-container" style="padding:0; position:relative; z-index:5;">
            <div style="background:#FFD54F; color:#1C2520; display:inline-block; padding:4px 14px; border-radius:var(--radius-full); font-weight:800; font-size:0.85rem; margin-bottom:12px;">
              ✨ தமிழ் திருவிழா சிறப்பு விற்பனை
            </div>
            <h1 style="font-size:2.8rem; font-weight:800; margin-bottom:8px;">${activeFest.name}</h1>
            <div style="font-family:var(--font-tamil); font-size:1.6rem; color:#FFD54F; margin-bottom:14px;">${activeFest.tamil_name}</div>
            <p style="font-size:1.15rem; max-width:700px; color:rgba(255,255,255,0.95); line-height:1.6;">${activeFest.description}</p>
          </div>
        </div>

        <!-- Festival Tabs -->
        <div style="background:var(--cream); padding:16px 20px; border-bottom:1px solid var(--border-light);">
          <div class="section-container" style="padding:0; display:flex; gap:12px; overflow-x:auto;">
            ${festivals.map(f => `
              <button class="btn-secondary ${f.id === activeFest.id ? 'active' : ''}" style="${f.id === activeFest.id ? 'background:var(--primary); color:#FFF; font-weight:700;' : 'background:#FFF; color:var(--text-main);'}" onclick="window.app.renderFestivalsPage('${f.slug}')">
                ${f.name}
              </button>
            `).join('')}
          </div>
        </div>

        <!-- Festival Products -->
        <div class="section-container">
          <div class="section-header">
            <div>
              <span class="section-badge">Curated Festive Specials</span>
              <h2 class="section-title">${activeFest.name} Shopping List</h2>
            </div>
          </div>

          <div class="product-grid">
            ${(activeFest.products || []).map(p => window.components.renderProductCard(p)).join('')}
          </div>
        </div>
      </div>
    `;
  }

  // --- Multi-Step Checkout ---
  async renderCheckoutPage() {
    if (this.cart.length === 0) {
      this.navigateTo('home');
      window.components.showToast("Your cart is empty. Please add items before checking out.", "info");
      return;
    }

    const main = document.getElementById('app-main-content');
    const heroSection = document.getElementById('hero-slider-section');
    if (heroSection) heroSection.style.display = 'none';

    let savedAddresses = [];
    if (this.user) {
      try {
        savedAddresses = await window.api.getAddresses();
      } catch {}
    }

    const subtotal = this.cart.reduce((s, i) => s + (i.price * i.quantity), 0);
    let discount = this.appliedCoupon ? this.appliedCoupon.discount : 0;
    const thresh = this.storeInfo ? this.storeInfo.free_delivery_threshold : 499;
    const defFee = this.storeInfo ? this.storeInfo.delivery_fee : 40;
    const deliveryFee = (subtotal - discount) >= thresh ? 0 : defFee;
    const grandTotal = Math.max(0, subtotal - discount) + deliveryFee;

    main.innerHTML = `
      <div class="section-container" style="max-width:1100px;">
        <h1 style="font-size:2rem; font-weight:800; color:var(--primary); margin-bottom:24px;">Secure Checkout</h1>

        <div class="checkout-grid">
          <div>
            <!-- Customer Information Card -->
            <div class="checkout-card">
              <h3 class="checkout-card-title">1. Customer Details</h3>
              <div class="form-grid-2">
                <div class="form-group">
                  <label>Full Name *</label>
                  <input type="text" id="checkout-name" value="${this.user ? this.user.full_name : ''}" placeholder="e.g. S. Meenakshi Sundaram" required>
                </div>
                <div class="form-group">
                  <label>Mobile Number (For WhatsApp Updates) *</label>
                  <input type="tel" id="checkout-mobile" value="${this.user ? this.user.mobile_number : ''}" placeholder="e.g. 9840123456" required>
                </div>
              </div>
              <div class="form-group">
                <label>Email Address</label>
                <input type="email" id="checkout-email" value="${this.user ? this.user.email : ''}" placeholder="e.g. meenakshi@example.com">
              </div>
            </div>

            <!-- Delivery Address Card -->
            <div class="checkout-card">
              <h3 class="checkout-card-title">2. Tamil Nadu Delivery Address</h3>
              
              <div class="form-grid-2">
                <div class="form-group">
                  <label>Door / Flat / House No. *</label>
                  <input type="text" id="checkout-house" placeholder="e.g. Old No. 14, New No. 28" required>
                </div>
                <div class="form-group">
                  <label>Street / Road Name *</label>
                  <input type="text" id="checkout-street" placeholder="e.g. South Mada Street" required>
                </div>
              </div>

              <div class="form-grid-2">
                <div class="form-group">
                  <label>Area / Locality *</label>
                  <input type="text" id="checkout-area" placeholder="e.g. Mylapore / Anna Nagar" required>
                </div>
                <div class="form-group">
                  <label>Landmark (Optional)</label>
                  <input type="text" id="checkout-landmark" placeholder="e.g. Near Kapaleeshwarar Temple">
                </div>
              </div>

              <div class="form-grid-2">
                <div class="form-group">
                  <label>District *</label>
                  <select id="checkout-district">
                    <option value="Chennai">Chennai</option>
                    <option value="Madurai">Madurai</option>
                    <option value="Coimbatore">Coimbatore</option>
                    <option value="Tiruchirappalli">Tiruchirappalli (Trichy)</option>
                    <option value="Salem">Salem</option>
                    <option value="Tirunelveli">Tirunelveli</option>
                    <option value="Erode">Erode</option>
                    <option value="Thanjavur">Thanjavur</option>
                    <option value="Vellore">Vellore</option>
                    <option value="Dindigul">Dindigul</option>
                    <option value="Kanchipuram">Kanchipuram</option>
                    <option value="Chengalpattu">Chengalpattu</option>
                    <option value="Tiruvallur">Tiruvallur</option>
                    <option value="Cuddalore">Cuddalore</option>
                    <option value="Villupuram">Villupuram</option>
                    <option value="Karur">Karur</option>
                    <option value="Namakkal">Namakkal</option>
                    <option value="Nagapattinam">Nagapattinam</option>
                    <option value="Kanyakumari">Kanyakumari</option>
                    <option value="Theni">Theni</option>
                    <option value="Virudhunagar">Virudhunagar</option>
                    <option value="Sivaganga">Sivaganga</option>
                    <option value="Ramanathapuram">Ramanathapuram</option>
                    <option value="Thoothukudi">Thoothukudi (Tuticorin)</option>
                    <option value="Nilgiris">Nilgiris (Ooty)</option>
                    <option value="Tiruppur">Tiruppur</option>
                    <option value="Dharmapuri">Dharmapuri</option>
                    <option value="Krishnagiri">Krishnagiri</option>
                    <option value="Pudukkottai">Pudukkottai</option>
                    <option value="Ariyalur">Ariyalur</option>
                    <option value="Perambalur">Perambalur</option>
                    <option value="Tiruvannamalai">Tiruvannamalai</option>
                    <option value="Ranipet">Ranipet</option>
                    <option value="Tirupathur">Tirupathur</option>
                    <option value="Kallakurichi">Kallakurichi</option>
                    <option value="Mayiladuthurai">Mayiladuthurai</option>
                    <option value="Tenkasi">Tenkasi</option>
                  </select>
                </div>
                <div class="form-group">
                  <label>PIN Code *</label>
                  <input type="text" id="checkout-pin" value="${this.currentPincode}" maxlength="6" required>
                </div>
              </div>

              <div class="form-group">
                <label>Delivery Instructions (Optional)</label>
                <input type="text" id="checkout-instructions" placeholder="e.g. Ring bell, leave package with security">
              </div>
            </div>

            <!-- Payment Options Card -->
            <div class="checkout-card">
              <h3 class="checkout-card-title">3. Payment Option</h3>
              <div class="payment-methods-grid">
                <div class="payment-option-card selected" id="pay-opt-cod" onclick="window.app.selectPaymentMethod('COD')">
                  <div class="payment-option-title">
                    <input type="radio" name="payment_method" value="COD" checked>
                    <span>Cash on Delivery (COD)</span>
                  </div>
                  <p style="font-size:0.8rem; color:var(--text-muted);">Pay securely by cash or UPI QR upon doorstep delivery.</p>
                </div>

                <div class="payment-option-card" id="pay-opt-upi" onclick="window.app.selectPaymentMethod('UPI')">
                  <div class="payment-option-title">
                    <input type="radio" name="payment_method" value="UPI">
                    <span>UPI / Instant QR Payment</span>
                  </div>
                  <p style="font-size:0.8rem; color:var(--text-muted);">Pay using Google Pay, PhonePe, Paytm, or BHIM.</p>
                </div>
              </div>

              <!-- Instant UPI QR Code Box -->
              <div id="upi-qr-box" style="display:none; margin-top:16px; background:#F0FDF4; border:1px solid #BBF7D0; border-radius:12px; padding:16px; text-align:center;">
                <div style="font-weight:800; color:#145A38; font-size:0.95rem; margin-bottom:4px;">📲 Instant UPI QR Code</div>
                <div style="font-size:0.8rem; color:#4B5563; margin-bottom:10px;">Scan using Google Pay, PhonePe, Paytm, or BHIM</div>
                <div style="background:#FFFFFF; display:inline-block; padding:10px; border-radius:12px; border:1px solid #E5E7EB; box-shadow:0 2px 8px rgba(0,0,0,0.06);">
                  <img src="https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=upi://pay?pa=lakshmistore@upi%26pn=LakshmiStore%26am=${grandTotal}%26cu=INR" 
                       style="width:140px; height:140px; display:block;" alt="Lakshmi Store UPI QR">
                </div>
                <div style="font-size:0.85rem; font-weight:800; color:#166534; margin-top:8px;">UPI ID: lakshmistore@upi</div>
                <div style="font-size:0.75rem; color:#6B7280;">Amount: ${window.components.formatCurrency(grandTotal)}</div>
              </div>
            </div>
          </div>

          <!-- Order Summary Side -->
          <div>
            <div class="checkout-card" style="position:sticky; top:90px;">
              <h3 class="checkout-card-title">Order Summary</h3>

              <div style="max-height:220px; overflow-y:auto; margin-bottom:16px; border-bottom:1px solid var(--border-light); padding-bottom:12px;">
                ${this.cart.map(i => `
                  <div style="display:flex; justify-content:space-between; margin-bottom:8px; font-size:0.875rem;">
                    <div>
                      <strong>${i.name}</strong> (${i.weight_or_size}) x ${i.quantity}
                    </div>
                    <span style="font-weight:700;">${window.components.formatCurrency(i.price * i.quantity)}</span>
                  </div>
                `).join('')}
              </div>

              <div class="bill-row">
                <span>Subtotal</span>
                <span>${window.components.formatCurrency(subtotal)}</span>
              </div>
              <div class="bill-row" style="color:#2E7D32;">
                <span>Discounts</span>
                <span>-${window.components.formatCurrency(discount)}</span>
              </div>
              <div class="bill-row">
                <span>Delivery Charge</span>
                <span>${deliveryFee === 0 ? '<strong style="color:#2E7D32;">FREE</strong>' : window.components.formatCurrency(deliveryFee)}</span>
              </div>

              <div class="bill-total-row">
                <span>Grand Total</span>
                <span>${window.components.formatCurrency(grandTotal)}</span>
              </div>

              <div class="whatsapp-alert-banner" style="margin:16px 0;">
                <span style="font-size:1.2rem;">📱</span>
                <div>
                  <strong>Official WhatsApp Alerts Enabled</strong>
                  <div style="font-size:0.75rem;">You & the store manager will receive order receipts on WhatsApp.</div>
                </div>
              </div>

              <button class="btn-checkout-proceed" id="place-order-submit-btn" onclick="window.app.submitOrder()">
                Place Order (${window.components.formatCurrency(grandTotal)})
              </button>
            </div>
          </div>
        </div>
      </div>
    `;
  }

  selectPaymentMethod(method) {
    document.getElementById('pay-opt-cod').classList.toggle('selected', method === 'COD');
    document.getElementById('pay-opt-upi').classList.toggle('selected', method === 'UPI');
    const qrBox = document.getElementById('upi-qr-box');
    if (qrBox) qrBox.style.display = (method === 'UPI') ? 'block' : 'none';
    const radios = document.getElementsByName('payment_method');
    radios.forEach(r => { if (r.value === method) r.checked = true; });
  }

  async submitOrder() {
    const name = document.getElementById('checkout-name').value.trim();
    const mobile = document.getElementById('checkout-mobile').value.trim();
    const email = document.getElementById('checkout-email').value.trim();
    const house = document.getElementById('checkout-house').value.trim();
    const street = document.getElementById('checkout-street').value.trim();
    const area = document.getElementById('checkout-area').value.trim();
    const landmark = document.getElementById('checkout-landmark').value.trim();
    const district = document.getElementById('checkout-district').value;
    const pin = document.getElementById('checkout-pin').value.trim();
    const instructions = document.getElementById('checkout-instructions').value.trim();

    if (!name || !mobile || !house || !street || !area || !pin) {
      window.components.showToast("Please fill in all required customer and delivery address fields.", "error");
      return;
    }

    let paymentMethod = 'COD';
    const radios = document.getElementsByName('payment_method');
    radios.forEach(r => { if (r.checked) paymentMethod = r.value; });

    const fullAddress = `${house}, ${street}, ${area}${landmark ? ', Landmark: ' + landmark : ''}, ${district}, Tamil Nadu`;

    const payload = {
      customer_name: name,
      customer_mobile: mobile,
      customer_email: email,
      delivery_address: fullAddress,
      pin_code: pin,
      delivery_instructions: instructions,
      payment_method: paymentMethod,
      coupon_code: this.appliedCoupon ? this.appliedCoupon.code : null,
      items: this.cart.map(i => ({ variant_id: i.variant_id, quantity: i.quantity }))
    };

    const submitBtn = document.getElementById('place-order-submit-btn');
    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = "Processing Order...";
    }

    try {
      const res = await window.api.placeOrder(payload);
      this.cart = [];
      this.appliedCoupon = null;
      this.saveCart();
      window.components.showToast(`Order ${res.order_number} confirmed! WhatsApp notification triggered.`, "success");
      this.navigateTo('order-track', res.order_number);
    } catch (e) {
      window.components.showToast(e.message || "Could not place order. Please verify stock.", "error");
      if (submitBtn) {
        submitBtn.disabled = false;
        submitBtn.textContent = "Place Order";
      }
    }
  }

  // --- Order Tracking Screen ---
  async renderOrderTrackingPage(orderNum) {
    const main = document.getElementById('app-main-content');
    const heroSection = document.getElementById('hero-slider-section');
    if (heroSection) heroSection.style.display = 'none';

    try {
      const order = await window.api.getOrder(orderNum);

      const statuses = ['New', 'Accepted', 'Packed', 'Out for Delivery', 'Delivered'];
      const currentIdx = statuses.indexOf(order.status);

      main.innerHTML = `
        <div class="section-container">
          <div class="order-success-card">
            <div class="success-icon-wrap">✓</div>
            <h2 style="font-size:1.8rem; font-weight:800; color:var(--primary); margin-bottom:4px;">Thank You For Your Order!</h2>
            <div style="font-family:var(--font-tamil); font-size:1.1rem; color:var(--terracotta); font-weight:700; margin-bottom:12px;">உங்கள் ஆர்டர் வெற்றிகரமாக பதிவு செய்யப்பட்டது!</div>
            
            <div class="success-order-num">Order ID: ${order.order_number}</div>
            <p style="color:var(--text-muted); font-size:0.95rem;">A confirmation has been recorded in our store management system.</p>

            <div class="whatsapp-alert-banner">
              <span style="font-size:1.5rem;">📱</span>
              <div>
                <strong>WhatsApp Order Alert Sent to Store Owner</strong>
                <div style="font-size:0.75rem; margin-top:2px;">Official notification sent to <strong>+91 98401 55667</strong> with line items, total of ${window.components.formatCurrency(order.grand_total)}, and delivery address.</div>
              </div>
            </div>

            <!-- Timeline -->
            <div class="tracking-timeline">
              ${statuses.map((s, idx) => {
                let cls = '';
                if (idx < currentIdx) cls = 'completed';
                else if (idx === currentIdx) cls = 'active';
                return `
                  <div class="tracking-step ${cls}">
                    <div class="tracking-dot">${idx < currentIdx ? '✓' : idx + 1}</div>
                    <span>${s}</span>
                  </div>
                `;
              }).join('')}
            </div>

            <div style="background:var(--cream-light); border-radius:var(--radius-lg); padding:20px; text-align:left; margin-top:24px;">
              <h4 style="font-weight:700; color:var(--primary); margin-bottom:10px;">Delivery Details</h4>
              <p style="font-size:0.875rem; margin-bottom:4px;"><strong>Recipient:</strong> ${order.customer_name} (${order.customer_mobile})</p>
              <p style="font-size:0.875rem; margin-bottom:4px;"><strong>Address:</strong> ${order.delivery_address} - ${order.pin_code}</p>
              <p style="font-size:0.875rem;"><strong>Payment Method:</strong> ${order.payment_method} (${order.payment_status})</p>
            </div>

            <button class="btn-primary" style="margin-top:24px;" onclick="window.app.navigateTo('home')">
              Continue Shopping
            </button>
          </div>
        </div>
      `;
    } catch {
      main.innerHTML = `<div class="section-container" style="text-align:center; padding:80px;"><h2>Order Not Found</h2></div>`;
    }
  }

  // --- Customer Account Page ---
  async renderMyAccountPage() {
    if (!this.user) {
      this.openAuthModal();
      return;
    }

    const main = document.getElementById('app-main-content');
    const heroSection = document.getElementById('hero-slider-section');
    if (heroSection) heroSection.style.display = 'none';

    try {
      const orders = await window.api.getCustomerOrders();

      main.innerHTML = `
        <div class="section-container" style="max-width:1000px;">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:28px;">
            <div>
              <h1 style="font-size:2rem; font-weight:800; color:var(--primary);">My Account</h1>
              <p style="color:var(--text-muted);">Welcome back, ${this.user.full_name} (${this.user.mobile_number})</p>
            </div>
            <button class="btn-secondary" style="color:#D32F2F; border-color:#D32F2F;" onclick="window.app.logoutUser()">
              Log Out
            </button>
          </div>

          <div class="checkout-card">
            <h3 class="checkout-card-title">My Order History</h3>
            ${orders.length === 0 ? `
              <p style="color:var(--text-muted); font-size:0.9rem;">You haven't placed any orders yet.</p>
            ` : `
              <div style="display:flex; flex-direction:column; gap:16px;">
                ${orders.map(o => `
                  <div style="border:1px solid var(--border-light); border-radius:var(--radius-md); padding:16px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
                    <div>
                      <div style="font-weight:800; color:var(--primary); font-size:1.05rem;">Order #${o.order_number}</div>
                      <div style="font-size:0.775rem; color:var(--text-muted);">${new Date(o.created_at).toLocaleDateString()} • ${o.payment_method}</div>
                      <div style="font-size:0.85rem; margin-top:4px;">${o.delivery_address}</div>
                    </div>
                    <div style="text-align:right;">
                      <div style="font-weight:800; font-size:1.1rem; color:var(--primary);">${window.components.formatCurrency(o.grand_total)}</div>
                      <span class="discount-pill" style="background:${o.status === 'Delivered' ? '#2E7D32' : 'var(--gold)'};">${o.status}</span>
                      <div style="margin-top:8px;">
                        <button class="btn-secondary" style="padding:4px 12px; font-size:0.775rem;" onclick="window.app.navigateTo('order-track', '${o.order_number}')">
                          Track Order
                        </button>
                      </div>
                    </div>
                  </div>
                `).join('')}
              </div>
            `}
          </div>
        </div>
      `;
    } catch {
      main.innerHTML = `<div class="section-container">Failed to load account details.</div>`;
    }
  }

  // --- Auth Modal Dialog ---
  openAuthModal() {
    const modal = document.getElementById('auth-modal');
    if (modal) modal.classList.add('active');
  }

  closeAuthModal() {
    const modal = document.getElementById('auth-modal');
    if (modal) modal.classList.remove('active');
  }

  switchAuthTab(tab) {
    document.querySelectorAll('.auth-tab-btn').forEach(b => b.classList.remove('active'));
    document.getElementById(`auth-tab-btn-${tab}`).classList.add('active');
    document.getElementById('auth-form-login').style.display = tab === 'login' ? 'block' : 'none';
    document.getElementById('auth-form-register').style.display = tab === 'register' ? 'block' : 'none';
  }

  async submitLogin(e) {
    e.preventDefault();
    const email = document.getElementById('login-email').value.trim();
    const pass = document.getElementById('login-password').value;
    try {
      const res = await window.api.login(email, pass);
      this.user = res.user;
      this.updateUserUI();
      this.closeAuthModal();
      window.components.showToast(`Welcome back, ${this.user.full_name}!`, "success");
    } catch (err) {
      window.components.showToast(err.message || "Invalid credentials", "error");
    }
  }

  async submitRegister(e) {
    e.preventDefault();
    const name = document.getElementById('reg-name').value.trim();
    const email = document.getElementById('reg-email').value.trim();
    const pass = document.getElementById('reg-password').value;
    const mobile = document.getElementById('reg-mobile').value.trim();

    try {
      const res = await window.api.register(name, email, pass, mobile);
      this.user = res.user;
      this.updateUserUI();
      this.closeAuthModal();
      window.components.showToast(`Account created! Welcome, ${this.user.full_name}.`, "success");
    } catch (err) {
      window.components.showToast(err.message || "Registration failed", "error");
    }
  }

  async logoutUser() {
    await window.api.logout();
    this.user = null;
    this.updateUserUI();
    this.navigateTo('home');
    window.components.showToast("Logged out successfully.", "info");
  }

  toggleWishlist(prodId, event) {
    if (event) event.stopPropagation();
    const idx = this.wishlist.indexOf(prodId);
    if (idx >= 0) {
      this.wishlist.splice(idx, 1);
      window.components.showToast("Removed from Wishlist", "info");
    } else {
      this.wishlist.push(prodId);
      window.components.showToast("Saved to your Wishlist!", "success");
    }
    localStorage.setItem('ls_wishlist', JSON.stringify(this.wishlist));
    const btn = event ? event.currentTarget : null;
    if (btn) btn.classList.toggle('active', this.wishlist.includes(prodId));
  }
}

window.app = new LakshmiApp();
document.addEventListener('DOMContentLoaded', () => {
  window.app.init();
});
