# 🌾 LAKSHMI STORE – Premium Tamil Nadu Departmental Store E-Commerce Platform

> **"Everything Your Home Needs"** • *Your Trusted Family Shopping Destination*  
> **"லட்சுமி ஸ்டோர் – உங்கள் இல்லத்திற்கு தேவையான அனைத்தும்"**

A complete, production-ready, enterprise-grade e-commerce platform built for **LAKSHMI STORE**, a premier departmental store located in Tamil Nadu, India.

---

## 🚀 1. Render Deployment Setup (Fix for `run.py: No such file or directory`)

If your Render deployment logs show:
```
python: can't open file '/opt/render/project/src/run.py': [Errno 2] No such file or directory
Exited with status 2
```

### ✅ Solution in Render Dashboard:
1. Open your Web Service in [Render.com](https://dashboard.render.com).
2. Go to **Settings** (left sidebar).
3. Check your **Root Directory**:
   - If your GitHub repository has a subfolder named `lakshmi-store`, set **Root Directory** to:
     ```text
     lakshmi-store
     ```
   - If your GitHub repository contains `run.py`, `backend/`, and `frontend/` directly at the repository root, leave **Root Directory** empty/blank.
4. Set **Build Command**:
   ```bash
   pip install -r requirements.txt
   ```
5. Set **Start Command**:
   ```bash
   python run.py
   ```
6. Click **Save Changes** (or **Update Fields** in the verification popup).
7. Go to **Manual Deploy** (top right) ➔ click **"Clear build cache & deploy"**.

---

## 🔑 2. Required Environment Variables on Render

In Render Web Service ➔ **Environment** tab ➔ **Add Environment Variable**, configure:

| Variable Name | Required | Description / Format | Example Value |
|---|---|---|---|
| `PORT` | Yes | HTTP server listen port (Render default is 10000) | `10000` |
| `HOST` | Yes | Bind interface | `0.0.0.0` |
| `ADMIN_EMAIL` | Yes | Primary Store Admin Email | `admin@lakshmistore.in` |
| `ADMIN_PASSWORD` | Yes | Initial Admin Password | `LakshmiAdmin@2026` |
| `WHATSAPP_TOKEN` | Yes | Meta Permanent System User Access Token | `EAAG...` |
| `PHONE_NUMBER_ID` | Yes | Meta WhatsApp Cloud API Phone Number ID | `518291048039210` |
| `ADMIN_WHATSAPP_NUMBER`| Yes | Store Owner WhatsApp number (**format: `91XXXXXXXXXX`**) | `919840155667` |
| `SUPABASE_URL` | Yes | Supabase Project URL | `https://xyzcompany.supabase.co` |
| `SUPABASE_ANON_KEY` | Yes | Supabase Public Anonymous Key | `eyJhbGciOi...` |
| `SUPABASE_SERVICE_ROLE_KEY`| Optional | Supabase Service Role Secret | `eyJhbGciOi...` |

---

## 🗄️ 3. Supabase Database & Storage Setup

### Step 1: Run SQL Migrations
1. Open your [Supabase Project Dashboard](https://supabase.com/dashboard).
2. Go to **SQL Editor** in the left sidebar.
3. Run `supabase/migrations/001_initial_schema.sql` to create all tables (categories, products, product_variants, product_images, inventory, orders, order_items, notifications).
4. Run `supabase/migrations/002_rls_and_storage_policies.sql` to configure Row Level Security (RLS) and storage permissions:
   - Grants public **SELECT** (read-only) on products and catalog.
   - Restricts **INSERT, UPDATE, DELETE** on products strictly to admins.
   - Creates the `product-images` storage bucket (public read, admin write/delete, max 2MB, JPG/PNG/WEBP).

### Step 2: Storage Bucket Verification
- In Supabase Dashboard ➔ **Storage** ➔ confirm bucket `product-images` exists and is marked **Public**.

---

## 📱 4. Meta WhatsApp Permanent System User Token Guide

Meta's default temporary access token expires every 24 hours. Follow these steps to generate a **permanent, never-expiring token**:

1. Go to [Meta Business Suite](https://business.facebook.com/settings).
2. Under **Users** in the left sidebar, click **System Users**.
3. Click **Add** ➔ Enter name (e.g. `Lakshmi Store Bot`) ➔ Select role: **Admin** ➔ Click **Create System User**.
4. In **Assigned Assets**, click **Assign Assets**:
   - Under **Apps**, select your WhatsApp Cloud App ➔ Toggle **Full Control / Manage App** ➔ Save.
5. Click **Generate New Token**:
   - Select your WhatsApp App.
   - Token expiration: Select **Never** (Permanent).
   - Check the following required permissions:
     - `whatsapp_business_messaging`
     - `whatsapp_business_management`
6. Click **Generate Token**, copy the token (`EAAG...`), and paste it as `WHATSAPP_TOKEN` in your Render Environment settings.

---

## 🛠️ 5. Testing Guide for All 4 Features

### Test 1: Product Update Persisting
1. Go to Admin Portal: `https://your-app.onrender.com/admin` (or `http://localhost:8000/admin`).
2. Log in with admin credentials (`admin@lakshmistore.in` / `LakshmiAdmin@2026`).
3. Click **Products** in sidebar ➔ Click **Edit** (✏️) on any product.
4. Change product name, price, stock, or category.
5. Click **Save Product**. Observe loading spinner ("Saving to Supabase...") and green success toast.
6. **Hard Refresh** the browser (`Ctrl + Shift + R`).
7. **Verification**: The updated values persist permanently from Supabase!

### Test 2: Product Image Upload From Device
1. In the Admin **Add / Edit Product** modal, locate the **Product Image** section.
2. Click **Browse / Choose File** and select an image from your computer (`.jpg`, `.png`, or `.webp`, up to 2MB).
3. Notice the immediate live preview thumbnail.
4. Click **Save Product**.
5. **Verification**: Image uploads directly to Supabase Storage (`product-images` bucket). The public CDN URL is attached to the product. When an existing image is replaced, the previous image file is cleaned up automatically.

### Test 3: WhatsApp Notification on Order & Admin Test Button
1. In Admin Portal ➔ click **Notifications** in the sidebar.
2. Click the green button **"📱 Send Test WhatsApp"**.
3. Enter your phone number (or default `919840155667`).
4. **Verification**:
   - With `WHATSAPP_TOKEN` set, Meta Cloud API delivers a test message directly to WhatsApp.
   - If in development without token, a formatted simulation receipt is logged in the Notifications table with full metadata.
5. To test order notification: Place a test order from the storefront; the backend immediately dispatches an order confirmation receipt to the admin WhatsApp number.

### Test 4: Admin Password Change & Route Protection
1. In Admin Portal ➔ click **Security** in the sidebar.
2. Enter Current Password, New Password (minimum 8 characters), and Confirm New Password.
3. Click **Update Password**.
4. Log out and log back in with the new password.
5. **Forgot Password Flow**: On the admin login screen, click **"Forgot Password?"** or **"🔑 Change Password (Direct Reset)"** to reset credentials.
6. **Route Protection**: If an unauthenticated user or normal customer navigates to `/admin`, they are redirected and blocked from viewing the dashboard.

---

## 🧪 6. Running Local Automated Tests

```bash
python -m unittest tests.test_store -v
```
All 12 test suites verify catalog integrity, authentication barriers, order transactions, stock deductions, and WhatsApp formatting.
