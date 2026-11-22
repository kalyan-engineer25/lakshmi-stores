# 🌾 LAKSHMI STORE – Premium Tamil Nadu Departmental Store E-Commerce Platform

> **"Everything Your Home Needs"** • *Your Trusted Family Shopping Destination*  
> **"லட்சுமி ஸ்டோர் – உங்கள் இல்லத்திற்கு தேவையான அனைத்தும்"**

A complete, production-ready, enterprise-grade e-commerce platform built for **LAKSHMI STORE**, a premier departmental store located in Tamil Nadu, India.

---

## 🎨 1. Brand Identity & Cultural Aesthetics

Combining modern international supermarket standards with authentic Tamil Nadu cultural heritage:

- **Deep Forest Green** (`#145A38`): Heritage, farm-freshness, nature
- **Warm Cream** (`#F4E8CC`): Traditional grains, pulses, hospitality
- **Antique Gold** (`#B68A42`): Temple kuthuvilakku, brass vessels, festivities
- **Terracotta** (`#9A422C`): Tamil Nadu earthenware, Pongal pots, earth
- **Pure White** (`#FFFFFF`): Cleanliness, modern supermarket aesthetics

### Tamil Nadu Cultural Design Touches
- **Subtle SVG Kolam Patterns**: Tasteful geometric motifs framing borders and banners.
- **Bilingual Typography**: English alongside authentic Tamil headers (`தமிழ் தலைப்புகள்`).
- **Banana Leaf Badges & Accents**: Distinctive South Indian organic quality seals.
- **Dedicated Festival Experiences**: Pongal, Tamil New Year, Deepavali, and Ayudha Pooja.

---

## 🌟 2. Key Features

### 🛒 Customer Storefront
1. **Interactive Homepage**:
   - Multi-slide hero banner with smooth autoplay and manual controls
   - Shop by Category (All 26 departmental categories A to Z)
   - Best Sellers with live weight variant selectors and instant add-to-cart
   - Daily Kitchen Essentials & Fresh Produce
   - Traditional Tamil Nadu Collection (Aged Ponni Rice, Chekku Gingelly Oil, Salem Turmeric)
   - Customer Testimonials from Chennai, Madurai, Coimbatore, and Trichy
2. **Category-Specific Themes**:
   - **Grocery**: Warm cream & earthy green with traditional grains imagery
   - **Oils & Ghee**: Golden oil accents, bottle photography, rich warm backgrounds
   - **Snacks**: Vibrant orange & warm yellow accents for murukku and chips
   - **Personal Care**: Soft pastel & clean herbal layouts
   - **Cleaning**: Fresh aquatic blue & green motifs
   - **Sports**: Dynamic dark green & energetic sports imagery
   - **Festival Specials**: Deep maroon, antique gold, and festive kolam motifs
3. **Comprehensive Product Detail View**:
   - Multi-angle high-resolution image gallery with thumbnail carousel
   - Dynamic variant switcher (e.g. 500g, 1kg, 5kg) updating prices, savings %, and stock live
   - Real-time stock status badge (In Stock / Low Stock warning)
   - PIN code delivery checker (serviceable Tamil Nadu PIN verification)
   - Product specifications, ingredients, shelf life, and manufacturing details
   - Customer ratings breakdown and verified review submission form
4. **Shopping Cart & Checkout**:
   - Slide-in cart drawer with quantity counters
   - Free Delivery progress bar (`Free delivery on orders above ₹499`)
   - Coupon system (`VANAKKAM10`, `PONGAL15`, `FREESHIP`)
   - Multi-step checkout with all 38 Tamil Nadu districts
   - Cash on Delivery (COD) and UPI instant payment options
   - Unique order ID generator (`LS1001`, `LS1002`, ...)
   - Stock deduction within a safe atomic transaction

### 📱 3. WhatsApp Business Cloud API Integration
- Automatic notification dispatched to the store owner's WhatsApp number on every confirmed order.
- Message format:
  ```text
  🌾 *LAKSHMI STORE – NEW ORDER*

  📋 *Order ID:* LS1001
  👤 *Customer Name:* Suresh Kumar
  📱 *Mobile:* +91 98401 23456
  📍 *Delivery Address:* 14/2, Anna Nagar 3rd Street, Madurai, Tamil Nadu - 625020

  🛒 *Products:*
  • Udhayam Premium Toor Dal (1 kg Pack) - Qty: 2 - ₹370.00
  • Idhayam Pure Gingelly Oil (1 Litre Bottle) - Qty: 1 - ₹380.00
  • GRB Pure Cow Ghee (500 ml Jar) - Qty: 1 - ₹395.00

  💵 *Subtotal:* ₹1,145.00
  🚚 *Delivery Charges:* FREE Delivery
  💳 *Grand Total:* ₹1,145.00
  🏷️ *Payment Method:* Cash on Delivery (COD)
  🕒 *Order Date:* 21 Nov 2026, 09:55 PM

  ✨ *Action:* Please log in to your LAKSHMI STORE Admin Dashboard to process this order.
  ```
- Resilient logging: If WhatsApp API credentials are not yet configured in `.env`, the system safely runs in **Simulation / Ready Mode**, records the notification in the `notifications` audit log, and confirms the customer's order without failure.

### 👑 4. Dedicated Admin Portal (`/admin`)
- **Secure Authentication**: Protected server-side PBKDF2 password hashing; no public admin registration.
- **KPI Metrics Overview**: Total Sales (₹), Total Orders, New Orders, Pending Orders, Delivered Orders, and Low Stock Alerts.
- **Order Processing**:
  - Search orders by customer name, mobile, or order ID
  - Filter by status: `New` → `Accepted` → `Packed` → `Out for Delivery` → `Delivered` (or `Cancelled`)
  - **Print Retail Tax Invoice**: Formatted printable invoice with store details, FSSAI license number, itemized breakdown, and GST details.
- **Product Management**: Add, edit, or deactivate products, variants, image URLs, and prices.
- **Inventory & Stock Alerts**: Monitor stock levels and execute quick restock actions (+25, +50 units).
- **Store Settings**: Configure store helpline, WhatsApp recipient number, delivery thresholds, and store address.

---

## 🗄️ 5. Database Schema (All 19 Tables)

The database schema is fully defined in `backend/schema.sql` (SQLite) and `supabase/migrations/001_initial_schema.sql` (PostgreSQL / Supabase with Row Level Security):

1. `profiles`
2. `user_roles`
3. `sessions`
4. `categories` (All 26 categories A to Z)
5. `subcategories`
6. `products`
7. `product_images`
8. `product_variants`
9. `inventory`
10. `carts`
11. `cart_items`
12. `addresses`
13. `orders`
14. `order_items`
15. `payments`
16. `coupons`
17. `reviews`
18. `festivals`
19. `festival_products`
20. `notifications` (Audit log for WhatsApp Cloud API)
21. `store_settings`
22. `wishlists`

---

## 🚀 6. Installation & Quick Start

### Prerequisites
- Python 3.10+ (Standard library only; zero pip dependencies required!)

### Running the Application
```bash
# 1. Navigate to the project directory
cd "C:\Users\LAKSHMI\.gemini\antigravity\scratch\lakshmi-store"

# 2. Run the application
python run.py
```

Open your browser:
- **Customer Storefront**: `http://localhost:8000/`
- **Admin Dashboard**: `http://localhost:8000/admin`

### Default Admin Credentials
- **Email**: `admin@lakshmistore.in`
- **Password**: `LakshmiAdmin@2026`

---

## 🧪 7. Automated Test Suite

A comprehensive test suite is included in `tests/test_store.py`:
```bash
python -m unittest tests.test_store
```
Tests cover:
- All 26 categories A to Z verification
- Product variants and inventory relationships
- Customer registration and session issuance
- Admin role isolation and security checks
- WhatsApp Business Cloud API notification formatting and resilient logging
- Atomic stock decrement upon order confirmation

---

## 📦 8. Project Structure

```
lakshmi-store/
├── backend/
│   ├── config.py              # Environment configuration loader
│   ├── database.py            # SQLite ACID connection & query helpers
│   ├── schema.sql             # Full 19+ table relational schema
│   ├── auth.py                # Cryptographic PBKDF2 hashing & session tokens
│   ├── seed_data.py           # Authentic Tamil Nadu catalog across 26 categories
│   ├── whatsapp.py            # WhatsApp Business Cloud API integration
│   └── server.py              # Multi-threaded HTTP server & REST API
├── frontend/
│   ├── index.html             # Customer Storefront
│   ├── admin.html             # Admin Control Portal
│   ├── css/
│   │   ├── main.css           # Global master design system
│   │   ├── kolam.css          # Tamil Nadu cultural motifs & SVG kolam
│   │   └── category-themes.css# Unique visual themes per category
│   └── js/
│       ├── api.js             # Client API service
│       ├── components.js      # DOM renderers (Cards, Modals, Toasts)
│       ├── app.js             # Customer SPA controller & routing
│       └── admin.js           # Full Admin Dashboard controller
├── supabase/
│   └── migrations/
│       └── 001_initial_schema.sql  # Supabase PostgreSQL schema with RLS
├── tests/
│   └── test_store.py          # Automated backend test suite
├── .env.example               # Environment variables template
├── README.md                  # Comprehensive documentation
└── run.py                     # One-click application launcher
```
