/**
 * LAKSHMI STORE - UI Components & Renderers
 * Pure, high-performance DOM renderers with interactive bindings
 */

// Format Currency in Indian numbering (₹)
function formatCurrency(amount) {
  const num = parseFloat(amount || 0);
  return '₹' + num.toLocaleString('en-IN', { minimumFractionDigits: 0, maximumFractionDigits: 2 });
}

// Global Toast System
function showToast(message, type = 'info') {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container';
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  
  let icon = '🔔';
  if (type === 'success') icon = '✅';
  if (type === 'error') icon = '⚠️';

  toast.innerHTML = `<span>${icon}</span><span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(20px)';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

// Render Single Product Card
function renderProductCard(p, options = {}) {
  const imgUrl = p.primary_image || 'https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=600&q=80';
  const price = p.min_price || 0;
  const original = p.original_price || price;
  const discount = p.discount_percent || (original > price ? Math.round(((original - price) / original) * 100) : 0);
  const variantText = p.default_variant || 'Standard';

  const discountHtml = discount > 0 ? `<span class="discount-pill">${discount}% OFF</span>` : `<span></span>`;

  return `
    <div class="product-card" data-product-id="${p.id}">
      <div class="product-badges-top">
        ${discountHtml}
        <button class="wishlist-toggle-btn" onclick="window.app.toggleWishlist('${p.id}', event)" title="Add to Wishlist">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg>
        </button>
      </div>

      <div class="product-img-wrap" onclick="window.app.openProductModal('${p.id}')">
        <img src="${imgUrl}" alt="${p.name}" loading="lazy" onerror="this.src='https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=600&q=80'">
      </div>

      <div class="product-brand">${p.brand || 'LAKSHMI STORE'}</div>
      <h3 class="product-title" onclick="window.app.openProductModal('${p.id}')">${p.name}</h3>
      ${p.tamil_name ? `<div class="product-tamil-title">${p.tamil_name}</div>` : ''}

      <div class="product-rating-line">
        <span class="rating-star-badge">★ ${p.rating || '4.5'}</span>
        <span>(${p.review_count || 12})</span>
        <span style="margin-left:auto; font-weight:600; color:var(--text-muted);">${variantText}</span>
      </div>

      <div class="product-pricing">
        <span class="price-current">${formatCurrency(price)}</span>
        ${original > price ? `<span class="price-original">${formatCurrency(original)}</span>` : ''}
      </div>

      <div class="card-actions-row">
        <button class="btn-add-cart" onclick="window.app.quickAddToCart('${p.id}', event)">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="9" cy="21" r="1"></circle><circle cx="20" cy="21" r="1"></circle><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"></path></svg>
          Add to Cart
        </button>
        <button class="btn-buy-now" onclick="window.app.buyNow('${p.id}', event)">
          Buy Now
        </button>
      </div>
    </div>
  `;
}

// Render Category Card for Homepage
function renderCategoryCard(cat) {
  const imgUrl = cat.image_url || 'https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=600&q=80';
  return `
    <div class="category-card" onclick="window.app.navigateToCategory('${cat.slug}')" style="--cat-accent:${cat.theme_color || '#145A38'}">
      <div class="category-thumb-wrap">
        <img src="${imgUrl}" alt="${cat.name}" loading="lazy">
      </div>
      <h4 class="category-card-name">${cat.name}</h4>
      ${cat.tamil_name ? `<div class="category-card-tamil">${cat.tamil_name}</div>` : ''}
      <span class="category-card-count">${cat.product_count || 0}+ Items</span>
    </div>
  `;
}

// Render Testimonial Card
function renderTestimonialCard(t) {
  return `
    <div style="background:#FFF; border:1px solid var(--border-light); border-radius:var(--radius-lg); padding:24px; box-shadow:var(--shadow-sm); display:flex; flex-direction:column; justify-content:space-between;">
      <div>
        <div style="color:#F59E0B; margin-bottom:8px; font-size:1.1rem;">★★★★★</div>
        <p style="font-size:0.925rem; color:var(--text-main); line-height:1.6; font-style:italic; margin-bottom:16px;">"${t.comment}"</p>
      </div>
      <div style="display:flex; align-items:center; gap:12px; border-top:1px solid var(--border-light); padding-top:12px;">
        <div style="width:40px; height:40px; border-radius:50%; background:var(--cream); color:var(--primary); font-weight:800; display:flex; align-items:center; justify-content:center;">${t.name.charAt(0)}</div>
        <div>
          <div style="font-weight:700; font-size:0.9rem; color:var(--primary);">${t.name}</div>
          <div style="font-size:0.775rem; color:var(--text-light);">${t.location} • Verified Family Customer</div>
        </div>
      </div>
    </div>
  `;
}

window.components = {
  formatCurrency,
  showToast,
  renderProductCard,
  renderCategoryCard,
  renderTestimonialCard
};
