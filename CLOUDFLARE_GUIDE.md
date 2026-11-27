# ⚡ LAKSHMI STORE – Cloudflare Pages 2-Minute Deployment Guide

> **Why Cloudflare Pages?**
> - ⚡ **Fastest Speed in Tamil Nadu**: Served directly from Cloudflare's Chennai and Mumbai data centers (0.5s load time).
> - 🟢 **Never Sleeps (24/7 Online)**: Zero spin-down, no 50-second cold starts like Render.
> - 🛡️ **Zero Data Loss**: Orders, products, and images are stored in Supabase PostgreSQL Cloud.
> - 💰 **100% Free**: Unlimited bandwidth, free custom domain, and automatic SSL certificate.

---

## 🚀 Step-by-Step Deployment on Cloudflare Pages

### Step 1: Push / Upload Code to GitHub
Ensure the latest project files (including `frontend/` and `functions/`) are committed and pushed to your GitHub repository `lakshmi-stores`.

---

### Step 2: Connect to Cloudflare Pages
1. Go to [Cloudflare Dashboard](https://dash.cloudflare.com) and log in (or create a free account).
2. In the left navigation menu, click **Workers & Pages**.
3. Click the blue button **Create Application**.
4. Select the **Pages** tab (not Workers).
5. Click **Connect to Git**.
6. Select your GitHub account and choose your repository: **`lakshmi-stores`**.
7. Click **Begin setup**.

---

### Step 3: Configure Build Settings
Fill in the deployment settings:

| Setting | Value |
|---|---|
| **Project name** | `lakshmi-store` *(Generates `https://lakshmi-store.pages.dev`)* |
| **Production branch** | `main` |
| **Framework preset** | `None` |
| **Build command** | *(Leave completely empty/blank)* |
| **Build output directory** | `frontend` |
| **Root directory** | `lakshmi-store` *(if nested in subfolder) or leave empty if files are at root* |

---

### Step 4: Add Environment Variables
Click **Environment variables (advanced)** ➔ **Add variable**:

| Variable Name | Example Value | Description |
|---|---|---|
| `SUPABASE_URL` | `https://xyz.supabase.co` | Supabase Project URL |
| `SUPABASE_ANON_KEY` | `eyJhbGciOi...` | Supabase Public Anon Key |
| `SUPABASE_SERVICE_ROLE_KEY`| `eyJhbGciOi...` | Supabase Service Role Secret |
| `WHATSAPP_TOKEN` | `EAAG...` | Meta WhatsApp System User Token |
| `PHONE_NUMBER_ID` | `518291048039210` | Meta WhatsApp Phone Number ID |
| `ADMIN_WHATSAPP_NUMBER`| `919840155667` | Recipient WhatsApp Number (`91XXXXXXXXXX`) |
| `ADMIN_EMAIL` | `admin@lakshmistore.in` | Store Admin Email ID |
| `ADMIN_PASSWORD` | `LakshmiAdmin@2026` | Store Admin Password |

---

### Step 5: Click "Save and Deploy"
- In just **20 to 30 seconds**, Cloudflare compiles the edge functions and deploys the storefront!
- Cloudflare will give you your permanent, live URL:
  👉 **`https://lakshmi-store.pages.dev`**
  👉 Admin Portal: **`https://lakshmi-store.pages.dev/admin`**
