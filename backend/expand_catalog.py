import uuid
from backend.database import execute, query_one, query_all

def expand_catalog():
    """
    Expands Lakshmi Store catalog with rich, dedicated:
    - Fresh Vegetables (separate category)
    - Fresh Fruits (separate category)
    - Complete Sports & Fitness line
    - Authentic Tamil Nadu Festival products (Pongal, Deepavali, Ayudha Pooja)
    """
    print("[EXPAND] Expanding Lakshmi Store catalog with Vegetables, Fruits, Sports & Festival specials...")

    # 1. Categories: Add / Update cat-vegetables and cat-fruits
    categories = [
        {
            "id": "cat-vegetables",
            "slug": "fresh-vegetables",
            "name": "Fresh Farm Vegetables",
            "tamil_name": "பச்சை காய்கறிகள்",
            "description": "Daily harvest farm vegetables, Sambar small onions, Ooty carrots, native tomatoes, drumsticks, and fresh keerai bunches.",
            "image_url": "https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&w=600&q=80",
            "icon": "leaf",
            "theme_color": "#2E7D32",
            "accent_color": "#E8F5E9",
            "banner_url": "https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&w=1200&q=80",
            "display_order": 14
        },
        {
            "id": "cat-fruits",
            "slug": "fresh-fruits",
            "name": "Fresh Fruits",
            "tamil_name": "புதிய பழங்கள்",
            "description": "Native Sevvazhai bananas, Poovan bananas, Pollachi tender coconuts, Shimla apples, and sweet seasonal fruits.",
            "image_url": "https://images.unsplash.com/photo-1619566636858-adf3ef46400b?auto=format&fit=crop&w=600&q=80",
            "icon": "apple",
            "theme_color": "#D35400",
            "accent_color": "#FBE9E7",
            "banner_url": "https://images.unsplash.com/photo-1619566636858-adf3ef46400b?auto=format&fit=crop&w=1200&q=80",
            "display_order": 15
        }
    ]

    for cat in categories:
        existing = query_one("SELECT id FROM categories WHERE id = ?", (cat['id'],))
        if existing:
            execute(
                """UPDATE categories SET slug = ?, name = ?, tamil_name = ?, description = ?,
                                        image_url = ?, icon = ?, theme_color = ?, accent_color = ?,
                                        banner_url = ?, display_order = ?
                   WHERE id = ?""",
                (cat['slug'], cat['name'], cat['tamil_name'], cat['description'],
                 cat['image_url'], cat['icon'], cat['theme_color'], cat['accent_color'],
                 cat['banner_url'], cat['display_order'], cat['id'])
            )
        else:
            execute(
                """INSERT INTO categories (id, slug, name, tamil_name, description, image_url, icon,
                                          theme_color, accent_color, banner_url, display_order)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (cat['id'], cat['slug'], cat['name'], cat['tamil_name'], cat['description'],
                 cat['image_url'], cat['icon'], cat['theme_color'], cat['accent_color'],
                 cat['banner_url'], cat['display_order'])
            )

    # 2. Detailed Products Catalog Expansion
    expanded_products = [
        # =========================================================================
        # VEGETABLES (பச்சை காய்கறிகள்)
        # =========================================================================
        {
            "id": "veg-sambar-onion",
            "category_id": "cat-vegetables",
            "name": "Native Sambar Small Onion (சின்ன வெங்காயம்)",
            "tamil_name": "நாட்டு சாம்பார் சின்ன வெங்காயம்",
            "brand": "Farm Fresh Direct",
            "description": "Authentic Tamil Nadu shallots directly sourced from Dindigul and Perambalur farms. Essential for rich, aromatic traditional Sambar and Vatha Kuzhambu.",
            "specifications": "Origin: Dindigul, Tamil Nadu | Cleaned & Skin Dried | 100% Farm Harvest",
            "ingredients": "Fresh Red Shallots (Small Onion)",
            "manufacturing_info": "Packed fresh daily at Lakshmi Store Produce Hub, Koyambedu",
            "expiry_info": "Consume within 10-15 days. Store in a dry ventilated basket.",
            "is_featured": 1, "is_daily_essential": 1, "is_bestseller": 1, "is_new_arrival": 0, "rating": 4.9, "review_count": 184,
            "images": ["https://images.unsplash.com/photo-1618512496248-a07fe83aa8cb?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "500 g Pack", "weight": "500 g", "sku": "VEG-SM-ONION-500G", "original": 50.0, "selling": 42.0, "discount": 16, "default": 0, "stock": 90},
                {"name": "1 kg Fresh Bag", "weight": "1 kg", "sku": "VEG-SM-ONION-1KG", "original": 95.0, "selling": 79.0, "discount": 17, "default": 1, "stock": 140},
                {"name": "2 kg Value Pack", "weight": "2 kg", "sku": "VEG-SM-ONION-2KG", "original": 180.0, "selling": 149.0, "discount": 17, "default": 0, "stock": 60}
            ]
        },
        {
            "id": "veg-country-tomato",
            "category_id": "cat-vegetables",
            "name": "Fresh Country Tomato (நாட்டு தக்காளி)",
            "tamil_name": "பசும் நாட்டு தக்காளி பழம்",
            "brand": "Farm Fresh Direct",
            "description": "Juicy, naturally sour country tomatoes harvested from Krishnagiri farms. Delivers the perfect tanginess for authentic Rasam, Thokku, and Chutney.",
            "specifications": "Type: Nattu Thakkali | Naturally ripened | Rich in Lycopene & Vitamin C",
            "ingredients": "Fresh Country Tomatoes",
            "manufacturing_info": "Direct Krishnagiri & Hosur Farm Harvest",
            "expiry_info": "Best within 5-7 days of delivery",
            "is_featured": 1, "is_daily_essential": 1, "is_bestseller": 1, "is_new_arrival": 0, "rating": 4.8, "review_count": 210,
            "images": ["https://images.unsplash.com/photo-1592924357228-91a4daadcfea?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "1 kg Pack", "weight": "1 kg", "sku": "VEG-TOMATO-1KG", "original": 45.0, "selling": 36.0, "discount": 20, "default": 1, "stock": 160},
                {"name": "2 kg Family Bag", "weight": "2 kg", "sku": "VEG-TOMATO-2KG", "original": 90.0, "selling": 68.0, "discount": 24, "default": 0, "stock": 80}
            ]
        },
        {
            "id": "veg-ooty-carrot",
            "category_id": "cat-vegetables",
            "name": "Ooty Tender English Carrot (ஊட்டி கேரட்)",
            "tamil_name": "ஊட்டி இனிப்பு கேரட்",
            "brand": "Nilgiris Fresh",
            "description": "Crisp, sweet, vibrant orange carrots harvested from the cool hills of Ooty, Nilgiris. Superb for fresh salads, poriyal, and carrot halwa.",
            "specifications": "Origin: Ooty, Nilgiris, Tamil Nadu | Clean washed | High Dietary Fiber",
            "ingredients": "100% Fresh Ooty Carrots",
            "manufacturing_info": "Nilgiris Hill Farmers Cooperative",
            "expiry_info": "Keep refrigerated; best within 10 days",
            "is_featured": 1, "is_daily_essential": 1, "is_bestseller": 0, "is_new_arrival": 0, "rating": 4.9, "review_count": 145,
            "images": ["https://images.unsplash.com/photo-1598170845058-32b9d6a5da37?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "500 g Pack", "weight": "500 g", "sku": "VEG-CARROT-500G", "original": 40.0, "selling": 32.0, "discount": 20, "default": 1, "stock": 100},
                {"name": "1 kg Pack", "weight": "1 kg", "sku": "VEG-CARROT-1KG", "original": 75.0, "selling": 59.0, "discount": 21, "default": 0, "stock": 120}
            ]
        },
        {
            "id": "veg-madurai-drumstick",
            "category_id": "cat-vegetables",
            "name": "Madurai Fresh Tender Drumstick (முருங்கைக்காய்)",
            "tamil_name": "மதுரை நாட்டு முருங்கைக்காய்",
            "brand": "Farm Fresh Direct",
            "description": "Tender, fleshy drumsticks renowned for rich marrow and heavenly aroma when simmered in Sambar or cooked with mutton/fish curry.",
            "specifications": "Length: 45-55cm | Tender Pulp | Iron and Calcium Rich",
            "ingredients": "Fresh Green Drumsticks",
            "manufacturing_info": "Madurai & Theni District Harvest",
            "expiry_info": "Best within 4-5 days",
            "is_featured": 1, "is_daily_essential": 1, "is_bestseller": 1, "is_new_arrival": 0, "rating": 4.9, "review_count": 162,
            "images": ["https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "Bundle of 3 Pieces", "weight": "3 Pieces", "sku": "VEG-DRUM-3PC", "original": 40.0, "selling": 30.0, "discount": 25, "default": 1, "stock": 90},
                {"name": "Bundle of 5 Pieces", "weight": "5 Pieces", "sku": "VEG-DRUM-5PC", "original": 65.0, "selling": 48.0, "discount": 26, "default": 0, "stock": 60}
            ]
        },
        {
            "id": "veg-fresh-vendakkai",
            "category_id": "cat-vegetables",
            "name": "Fresh Tender Ladies Finger / Okra (வெண்டைக்காய்)",
            "tamil_name": "பசும் பிஞ்சு வெண்டைக்காய்",
            "brand": "Farm Fresh Direct",
            "description": "Tender tip-snap green okra. Non-fibrous and tender, perfect for Mor Kuzhambu, Vendakkai Mandi, and crispy fry.",
            "specifications": "Snap-tested tender pods | Low calorie | High dietary fiber",
            "ingredients": "Fresh Ladies Finger (Okra)",
            "manufacturing_info": "Direct Farm Harvest, Tamil Nadu",
            "expiry_info": "Consume within 4 days",
            "is_featured": 0, "is_daily_essential": 1, "is_bestseller": 0, "is_new_arrival": 0, "rating": 4.7, "review_count": 98,
            "images": ["https://images.unsplash.com/photo-1425543103986-22abb7d7e8d2?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "500 g Pack", "weight": "500 g", "sku": "VEG-OKRA-500G", "original": 35.0, "selling": 28.0, "discount": 20, "default": 1, "stock": 80},
                {"name": "1 kg Pack", "weight": "1 kg", "sku": "VEG-OKRA-1KG", "original": 65.0, "selling": 52.0, "discount": 20, "default": 0, "stock": 100}
            ]
        },
        {
            "id": "veg-herb-combo",
            "category_id": "cat-vegetables",
            "name": "Fresh Curry Leaves, Coriander & Mint Bunch Combo",
            "tamil_name": "கறிவேப்பிலை, கொத்தமல்லி & புதினா கட்டு தொகுப்பு",
            "brand": "Farm Fresh Direct",
            "description": "Aromatic Tamil Nadu seasoning trio! Dark green Karuveppilai, aromatic Kothamalli, and fresh Pudina harvested early morning.",
            "specifications": "Combo: 1 Bunch Curry Leaves + 1 Big Bunch Coriander + 1 Bunch Mint",
            "ingredients": "Fresh Culinary Herbs (Karuveppilai, Kothamalli, Pudina)",
            "manufacturing_info": "Koyambedu Fresh Morning Arrival",
            "expiry_info": "Keep wrapped in paper towel in refrigerator for 5 days",
            "is_featured": 1, "is_daily_essential": 1, "is_bestseller": 1, "is_new_arrival": 0, "rating": 5.0, "review_count": 310,
            "images": ["https://images.unsplash.com/photo-1509358271058-acd22cc93898?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "Complete 3-Herb Bunch Combo", "weight": "3 Bunches", "sku": "VEG-HERB-3SET", "original": 40.0, "selling": 28.0, "discount": 30, "default": 1, "stock": 150}
            ]
        },

        # =========================================================================
        # FRUITS (புதிய பழங்கள்)
        # =========================================================================
        {
            "id": "fruit-sevvazhai-banana",
            "category_id": "cat-fruits",
            "name": "Traditional Red Banana / Sevvazhai (செவ்வாழை பழம்)",
            "tamil_name": "பாரம்பரிய மருத்துவ குணம் கொண்ட செவ்வாழை",
            "brand": "Kaveri Delta Fruits",
            "description": "Sweet, creamy red bananas from the banks of the Cauvery river. Packed with beta-carotene, Vitamin C, and natural potassium for stamina.",
            "specifications": "Type: Traditional Sevvazhai | Naturally farm ripened (Zero Calcium Carbide)",
            "ingredients": "100% Naturally Ripened Red Bananas",
            "manufacturing_info": "Cauvery Delta Organic Groves, Trichy, Tamil Nadu",
            "expiry_info": "Consume fresh within 3-4 days",
            "is_featured": 1, "is_daily_essential": 1, "is_bestseller": 1, "is_new_arrival": 0, "rating": 4.9, "review_count": 195,
            "images": ["https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "500 g (Approx 3-4 Fruits)", "weight": "500 g", "sku": "FRT-SEV-500G", "original": 60.0, "selling": 49.0, "discount": 18, "default": 0, "stock": 70},
                {"name": "1 kg Fresh Bunch", "weight": "1 kg", "sku": "FRT-SEV-1KG", "original": 110.0, "selling": 89.0, "discount": 19, "default": 1, "stock": 110}
            ]
        },
        {
            "id": "fruit-shimla-apple",
            "category_id": "cat-fruits",
            "name": "Crisp Royal Gala Apples (சிம்லா ஆப்பிள்)",
            "tamil_name": "சுவையான சிம்லா சிவப்பு ஆப்பிள்",
            "brand": "Mountain Orchards",
            "description": "Sweet, crunchy, aromatic high-altitude apples. Hand-picked and packed with pure natural goodness and dietary pectin.",
            "specifications": "Grade: Royal Gala Premium | Wax-Free | High Antioxidants",
            "ingredients": "Fresh Natural Apples",
            "manufacturing_info": "Selected Himalayan Orchards",
            "expiry_info": "Best within 10-14 days",
            "is_featured": 1, "is_daily_essential": 0, "is_bestseller": 1, "is_new_arrival": 0, "rating": 4.8, "review_count": 142,
            "images": ["https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "4 Pieces Pack", "weight": "4 Pieces (600g)", "sku": "FRT-APP-4PC", "original": 140.0, "selling": 119.0, "discount": 15, "default": 1, "stock": 80},
                {"name": "1 kg Value Pack", "weight": "1 kg", "sku": "FRT-APP-1KG", "original": 220.0, "selling": 185.0, "discount": 16, "default": 0, "stock": 90}
            ]
        },

        # =========================================================================
        # SPORTS & FITNESS (விளையாட்டு & உடற்பயிற்சி)
        # =========================================================================
        {
            "id": "sport-cosco-tennis-balls",
            "category_id": "cat-sports",
            "name": "Cosco Light Heavy-Duty Cricket Tennis Balls (Pack of 6)",
            "tamil_name": "காஸ்கோ கிரிக்கெட் டென்னிஸ் பந்துகள் (6 பந்துகள்)",
            "brand": "Cosco",
            "description": "The golden standard for gully and tournament tennis ball cricket in Tamil Nadu. High durability rubber core with superior felt cover and consistent bounce.",
            "specifications": "Core: Natural Rubber | Weight: Approx 75g per ball | Pack Size: 6 Balls Tube",
            "ingredients": "Natural Rubber Compound & Synthetic Felt",
            "manufacturing_info": "Cosco India Limited",
            "expiry_info": "Long-life sports gear",
            "is_featured": 1, "is_daily_essential": 0, "is_bestseller": 1, "is_new_arrival": 0, "rating": 4.9, "review_count": 284,
            "images": ["https://images.unsplash.com/photo-1531415074968-036ba1b575da?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "Pack of 3 Balls", "weight": "3 Balls", "sku": "COS-BALL-3PC", "original": 270.0, "selling": 225.0, "discount": 17, "default": 0, "stock": 60},
                {"name": "Pack of 6 Balls (Box)", "weight": "6 Balls", "sku": "COS-BALL-6PC", "original": 510.0, "selling": 425.0, "discount": 17, "default": 1, "stock": 95}
            ]
        },
        {
            "id": "sport-badminton-set",
            "category_id": "cat-sports",
            "name": "Cosco CB-88 Badminton Rackets Set with Full Cover",
            "tamil_name": "காஸ்கோ ஜோடி பேட்மிண்டன் மட்டைகள்",
            "brand": "Cosco",
            "description": "Lightweight aluminum frame with tempered steel shaft and high-tension nylon strings. Includes a padded dual racket carry bag for fitness and leisure.",
            "specifications": "Material: Lightweight Aluminum Alloy | String Tension: 20-22 lbs | Set: 2 Rackets + Cover",
            "ingredients": "Aluminum & Tempered Steel",
            "manufacturing_info": "Cosco Sports Equipment Ltd",
            "expiry_info": "Durable Sports Equipment",
            "is_featured": 1, "is_daily_essential": 0, "is_bestseller": 1, "is_new_arrival": 0, "rating": 4.8, "review_count": 178,
            "images": ["https://images.unsplash.com/photo-1626224583764-f87db24ac4ea?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "Twin Pack (2 Rackets + Cover)", "weight": "2 Rackets", "sku": "COS-BAD-2SET", "original": 1150.0, "selling": 899.0, "discount": 22, "default": 1, "stock": 45}
            ]
        },
        {
            "id": "sport-yonex-mavis350",
            "category_id": "cat-sports",
            "name": "Yonex Mavis 350 Fast Recovery Nylon Shuttlecocks (Tube of 6)",
            "tamil_name": "யோனெக்ஸ் மேவிஸ் 350 ஷட்டில்காக் (6 துண்டுகள்)",
            "brand": "Yonex",
            "description": "The world's most trusted training nylon shuttlecock. Designed with precision flight trajectory resembling feather shuttles and ultra-durable skirt.",
            "specifications": "Base: Natural Cork | Skirt: Precision Nylon | Speed: Green Cap (Slow/Medium)",
            "ingredients": "Natural Portuguese Cork & Precision Synthetic Nylon",
            "manufacturing_info": "Yonex Co. Ltd, Japan (Imported)",
            "expiry_info": "High endurance sports equipment",
            "is_featured": 1, "is_daily_essential": 0, "is_bestseller": 1, "is_new_arrival": 0, "rating": 5.0, "review_count": 340,
            "images": ["https://images.unsplash.com/photo-1613918108466-292b78a8ef95?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "Tube of 6 Shuttles", "weight": "Tube of 6", "sku": "YONEX-M350-6S", "original": 890.0, "selling": 745.0, "discount": 16, "default": 1, "stock": 75}
            ]
        },
        {
            "id": "sport-carrom-board",
            "category_id": "cat-sports",
            "name": "Professional 32x32 Inch Champion Carrom Board with Coins & Striker",
            "tamil_name": "சாம்பியன் பிரீமியம் கேரம் போர்டு மற்றும் காயின்கள்",
            "brand": "Chennai Sports Craft",
            "description": "Tournament quality Indian plywood carrom board with solid wooden borders, deep woven corner pockets, and ultra-smooth matte playing surface.",
            "specifications": "Frame Size: 32 x 32 Inch | Border: 2.5 Inch Hardwood | Accessories: 24 Wooden Coins + Acrylic Striker + Boric Powder",
            "ingredients": "Assam Plywood & Hardwood Frame",
            "manufacturing_info": "Handcrafted by Sports Craftsmen, Madurai",
            "expiry_info": "Lifetime family board game",
            "is_featured": 1, "is_daily_essential": 0, "is_bestseller": 1, "is_new_arrival": 1, "rating": 4.9, "review_count": 215,
            "images": ["https://images.unsplash.com/photo-1517649763962-0c623266ddc0?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "Full Tournament Set (Board + Coins + Striker)", "weight": "Full 32-inch Set", "sku": "CARROM-32IN", "original": 2400.0, "selling": 1849.0, "discount": 23, "default": 1, "stock": 30}
            ]
        },
        {
            "id": "sport-yoga-mat",
            "category_id": "cat-sports",
            "name": "6mm Premium Anti-Skid Eco-Friendly Yoga & Fitness Mat",
            "tamil_name": "6 மிமீ பிரீமியம் யோகா மேட்",
            "brand": "BodyFit",
            "description": "High-density cushioned exercise mat with textured non-slip dual grip. Protects knees and joints during Surya Namaskar, yoga, and home fitness workouts.",
            "specifications": "Thickness: 6mm | Dimension: 6ft x 2ft | Feature: Sweat-proof & Anti-skid | Carry Strap Included",
            "ingredients": "Eco-Friendly High Density EVA Compound",
            "manufacturing_info": "BodyFit Health Equipment Ltd",
            "expiry_info": "Durable Fitness Mat",
            "is_featured": 0, "is_daily_essential": 0, "is_bestseller": 0, "is_new_arrival": 1, "rating": 4.8, "review_count": 112,
            "images": ["https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "6mm Forest Green Mat + Strap", "weight": "6mm Thickness", "sku": "YOGA-MAT-6MM", "original": 850.0, "selling": 599.0, "discount": 30, "default": 1, "stock": 50}
            ]
        },
        {
            "id": "sport-hex-dumbbells",
            "category_id": "cat-sports",
            "name": "Rubber Encased Hex Dumbbells Pair (Anti-Roll)",
            "tamil_name": "ரப்பர் கோட்டிங் கொண்ட டம்பெல்ஸ் ஜோடி",
            "brand": "BodyFit",
            "description": "Solid cast iron hex dumbbells with non-slip chrome knurled handles and heavy rubber coating that prevents floor damage and rolling.",
            "specifications": "Design: Hexagonal Anti-Roll | Handle: Ergonomic Knurled Steel | Pair Included",
            "ingredients": "Cast Iron & High-Grade Natural Rubber",
            "manufacturing_info": "BodyFit Fitness Solutions",
            "expiry_info": "Indestructible gym weights",
            "is_featured": 0, "is_daily_essential": 0, "is_bestseller": 0, "is_new_arrival": 0, "rating": 4.9, "review_count": 89,
            "images": ["https://images.unsplash.com/photo-1583454110551-21f2fa2afe61?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "2.5 kg x 2 (5 kg Pair)", "weight": "5 kg Pair", "sku": "DUMB-2X2.5KG", "original": 1200.0, "selling": 899.0, "discount": 25, "default": 1, "stock": 35},
                {"name": "5 kg x 2 (10 kg Pair)", "weight": "10 kg Pair", "sku": "DUMB-2X5KG", "original": 2200.0, "selling": 1699.0, "discount": 23, "default": 0, "stock": 25}
            ]
        },

        # =========================================================================
        # FESTIVAL SPECIALS (பண்டிகை சிறப்பு பொருட்கள் & காம்போ)
        # =========================================================================
        {
            "id": "fest-pongal-pot-brass",
            "category_id": "cat-pooja",
            "name": "Traditional Salem Heavy Pure Brass Pongal Paanai (பித்தளை பொங்கல் பானை)",
            "tamil_name": "சேலம் பாரம்பரிய சுத்தமான பித்தளை பொங்கல் பானை",
            "brand": "Salem Heritage Metals",
            "description": "Hand-hammered pure heavy brass Pongal vessel crafted by Salem traditional metal artisans. The authentic vessel for Pongal boiling ceremony bringing prosperity and divine blessings.",
            "specifications": "Material: 100% Pure High-Gauge Brass (Pithalai) | Tin Linning (Eeyam poosiyadhu) for cooking | Capacity: 3 Litre / 5 Litre",
            "ingredients": "Pure Brass with Food-Grade Tin Coating",
            "manufacturing_info": "Salem Brass Craft Co-operative, Tamil Nadu",
            "expiry_info": "Generations heirloom vessel",
            "is_featured": 1, "is_daily_essential": 0, "is_bestseller": 1, "is_new_arrival": 1, "rating": 5.0, "review_count": 270,
            "images": ["https://images.unsplash.com/photo-1609803384069-1cac665b11eb?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "3 Litre Paanai (Approx 1.4 kg)", "weight": "3 Litre", "sku": "BRASS-POT-3L", "original": 2200.0, "selling": 1799.0, "discount": 18, "default": 1, "stock": 40},
                {"name": "5 Litre Paanai (Approx 2.2 kg)", "weight": "5 Litre", "sku": "BRASS-POT-5L", "original": 3400.0, "selling": 2799.0, "discount": 18, "default": 0, "stock": 25}
            ]
        },
        {
            "id": "fest-pongal-sugarcane-turmeric",
            "category_id": "cat-fresh",
            "name": "Auspicious Thai Pongal Fresh Sugarcane & Turmeric Plant Bunch Set",
            "tamil_name": "தைப்பொங்கல் செங்கரும்பு மற்றும் மஞ்சள் குலை தொகுப்பு",
            "brand": "Farm Fresh Direct",
            "description": "Essential Pongal symbols! Includes 2 full thick juicy sweet red sugarcanes (செங்கரும்பு) and fresh root turmeric & ginger plant ties (மஞ்சள் கொத்து) to tie around the Pongal pot.",
            "specifications": "Set: 2 Full Red Sugarcanes (Cut into 4ft transportable stalks) + 2 Fresh Root Turmeric Bunches with Leaves",
            "ingredients": "Fresh Farm Cut Sugarcane & Root Turmeric Plant",
            "manufacturing_info": "Harvested fresh from Cuddalore & Madurai sugarcane fields",
            "expiry_info": "Pongal festival fresh arrival",
            "is_featured": 1, "is_daily_essential": 0, "is_bestseller": 1, "is_new_arrival": 1, "rating": 5.0, "review_count": 312,
            "images": ["https://images.unsplash.com/photo-1610832958506-aa56368176cf?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "Sugarcane Pair + Turmeric Leaves Set", "weight": "Complete Set", "sku": "PONGAL-CANE-TURM", "original": 280.0, "selling": 199.0, "discount": 29, "default": 1, "stock": 100}
            ]
        },
        {
            "id": "fest-organic-mandavellam",
            "category_id": "cat-spices",
            "name": "Authentic Madurai Mandavellam / Country Jaggery Ball (மண்டை வெல்லம்)",
            "tamil_name": "மதுரை நாட்டு மண்டை வெல்லம் / அச்சு வெல்லம்",
            "brand": "Lakshmi Heritage",
            "description": "Chemical-free, dark golden native sugarcane jaggery balls. Naturally sweet, rich in organic iron, and gives Sakkarai Pongal its authentic deep golden caramel color and aroma.",
            "specifications": "Type: 100% Chemical-Free Solid Mandavellam | Zero Sodium Hydrosulphite | High Mineral Content",
            "ingredients": "Pure Concentrated Sugarcane Juice",
            "manufacturing_info": "Traditional Jaggery Crushers, Madurai, Tamil Nadu",
            "expiry_info": "12 months in airtight container",
            "is_featured": 1, "is_daily_essential": 0, "is_bestseller": 1, "is_new_arrival": 0, "rating": 5.0, "review_count": 290,
            "images": ["https://images.unsplash.com/photo-1596040033229-a9821ebd058d?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "1 kg Round Ball", "weight": "1 kg", "sku": "VELLAM-1KG", "original": 110.0, "selling": 85.0, "discount": 23, "default": 1, "stock": 150},
                {"name": "2 kg Value Pack", "weight": "2 kg", "sku": "VELLAM-2KG", "original": 210.0, "selling": 160.0, "discount": 24, "default": 0, "stock": 80}
            ]
        },
        {
            "id": "fest-deepavali-sweet-box",
            "category_id": "cat-snacks",
            "name": "Lakshmi Deepavali Special Royal Sweet & Mixture Gift Box (1 kg)",
            "tamil_name": "தீபாவளி சிறப்பு நெய் இனிப்பு & மிக்ஸர் பரிசு பெட்டி",
            "brand": "Grand Sweets & Snacks",
            "description": "Exquisite assortment of pure cow ghee Mysore Pak, Kaju Katli, Motichoor Laddu, and spicy Chennai Special Mixture packed in a royal festive golden box.",
            "specifications": "Weight: 1 kg (750g Sweets + 250g Mixture) | Ghee: 100% Pure Cow Ghee | Shelf Life: 21 Days",
            "ingredients": "Besan, Pure Ghee, Sugar, Cashews, Cardamom, Gram Flour, Groundnut Oil, Spices",
            "manufacturing_info": "Grand Sweets & Snacks Festival Kitchens, Chennai",
            "expiry_info": "Best consumed within 21 days",
            "is_featured": 1, "is_daily_essential": 0, "is_bestseller": 1, "is_new_arrival": 1, "rating": 5.0, "review_count": 410,
            "images": ["https://images.unsplash.com/photo-1599490659213-e2b9527bd087?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "500 g Festive Box", "weight": "500 g", "sku": "DIWALI-BOX-500G", "original": 420.0, "selling": 359.0, "discount": 15, "default": 0, "stock": 90},
                {"name": "1 kg Royal Gift Box", "weight": "1 kg", "sku": "DIWALI-BOX-1KG", "original": 790.0, "selling": 679.0, "discount": 14, "default": 1, "stock": 120}
            ]
        },
        {
            "id": "fest-ayudha-pooja-kit",
            "category_id": "cat-pooja",
            "name": "Complete Ayudha Pooja & Saraswathi Pooja Samagri Kit",
            "tamil_name": "முழுமையான ஆயுத பூஜை & சரஸ்வதி பூஜை சிறப்பு தொகுப்பு",
            "brand": "Lakshmi Heritage",
            "description": "All ritual essentials in one sacred kit! Includes Crisp Pori (500g), Roasted Gram (250g), Aval (250g), Mandavellam (250g), 5 Country Lemons, Sandal Tablet, Kumkum, and Camphor.",
            "specifications": "Complete 8-in-1 Pooja Kit for home and shop pooja",
            "ingredients": "Pori, Pottukadalai, Aval, Vellam, Lemons, Chandanam, Kumkum, Karpooram",
            "manufacturing_info": "Blessed and Packed at Lakshmi Store Pooja Wing, Mylapore",
            "expiry_info": "Festive fresh kit",
            "is_featured": 1, "is_daily_essential": 0, "is_bestseller": 1, "is_new_arrival": 1, "rating": 5.0, "review_count": 388,
            "images": ["https://images.unsplash.com/photo-1609803384069-1cac665b11eb?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "Complete Pooja Samagri Kit", "weight": "Standard Kit", "sku": "AYUDHA-KIT-STD", "original": 320.0, "selling": 249.0, "discount": 22, "default": 1, "stock": 130}
            ]
        },
        {
            "id": "fest-terracotta-diyas",
            "category_id": "cat-pooja",
            "name": "Handmade Terracotta Clay Agal Vilakku Diyas (Pack of 12)",
            "tamil_name": "பாரம்பரிய மண் அகல் விளக்குகள் (12 விளக்குகள்)",
            "brand": "Tamil Clay Crafts",
            "description": "Natural baked terracotta clay lamps molded by traditional potters of Vilacheri, Madurai. Perfect for Karthigai Deepam and Deepavali home illumination.",
            "specifications": "Material: 100% Baked Clay | Quantity: 12 Lamps | Oil Absorbency: Pre-treated leak-resistant",
            "ingredients": "Natural Red Clay (Sutta Mann)",
            "manufacturing_info": "Potters Artisan Guild, Vilacheri, Madurai",
            "expiry_info": "Durable traditional clayware",
            "is_featured": 1, "is_daily_essential": 0, "is_bestseller": 0, "is_new_arrival": 1, "rating": 4.9, "review_count": 174,
            "images": ["https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?auto=format&fit=crop&w=800&q=80"],
            "variants": [
                {"name": "Box of 12 Diyas", "weight": "12 Lamps", "sku": "DIYA-12PC", "original": 120.0, "selling": 89.0, "discount": 26, "default": 1, "stock": 110},
                {"name": "Box of 24 Diyas", "weight": "24 Lamps", "sku": "DIYA-24PC", "original": 220.0, "selling": 159.0, "discount": 28, "default": 0, "stock": 80}
            ]
        }
    ]

    for p in expanded_products:
        existing = query_one("SELECT id FROM products WHERE id = ?", (p['id'],))
        if existing:
            execute(
                """UPDATE products SET category_id = ?, name = ?, tamil_name = ?, brand = ?,
                                       description = ?, specifications = ?, ingredients = ?,
                                       manufacturing_info = ?, expiry_info = ?, is_featured = ?,
                                       is_daily_essential = ?, is_bestseller = ?, is_new_arrival = ?,
                                       rating = ?, review_count = ?, is_active = 1
                   WHERE id = ?""",
                (p['category_id'], p['name'], p['tamil_name'], p['brand'], p['description'],
                 p['specifications'], p['ingredients'], p['manufacturing_info'], p['expiry_info'],
                 p['is_featured'], p['is_daily_essential'], p['is_bestseller'], p['is_new_arrival'],
                 p['rating'], p['review_count'], p['id'])
            )
        else:
            execute(
                """INSERT INTO products (id, category_id, name, tamil_name, brand, description,
                                         specifications, ingredients, manufacturing_info, expiry_info,
                                         is_featured, is_daily_essential, is_bestseller, is_new_arrival,
                                         rating, review_count, is_active)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
                (p['id'], p['category_id'], p['name'], p['tamil_name'], p['brand'], p['description'],
                 p['specifications'], p['ingredients'], p['manufacturing_info'], p['expiry_info'],
                 p['is_featured'], p['is_daily_essential'], p['is_bestseller'], p['is_new_arrival'],
                 p['rating'], p['review_count'])
            )

        # Images
        for idx, img_url in enumerate(p['images']):
            img_id = f"{p['id']}-img-{idx+1}"
            img_exist = query_one("SELECT id FROM product_images WHERE id = ?", (img_id,))
            if img_exist:
                execute("UPDATE product_images SET image_url = ?, is_primary = ? WHERE id = ?", (img_url, 1 if idx == 0 else 0, img_id))
            else:
                execute(
                    "INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, display_order) VALUES (?, ?, ?, ?, ?, ?)",
                    (img_id, p['id'], img_url, p['name'], 1 if idx == 0 else 0, idx)
                )

        # Variants & Inventory
        for idx, v in enumerate(p['variants']):
            v_id = f"{p['id']}-var-{idx+1}"
            v_exist = query_one("SELECT id FROM product_variants WHERE id = ?", (v_id,))
            if v_exist:
                execute(
                    """UPDATE product_variants SET variant_name = ?, weight_or_size = ?, sku = ?,
                                                   original_price = ?, selling_price = ?,
                                                   discount_percent = ?, is_default = ?
                       WHERE id = ?""",
                    (v['name'], v['weight'], v['sku'], v['original'], v['selling'], v['discount'], v['default'], v_id)
                )
            else:
                execute(
                    """INSERT INTO product_variants (id, product_id, variant_name, weight_or_size, sku,
                                                    original_price, selling_price, discount_percent, is_default, is_active)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
                    (v_id, p['id'], v['name'], v['weight'], v['sku'], v['original'], v['selling'], v['discount'], v['default'])
                )
            
            # Inventory
            inv_id = f"inv-{v_id}"
            inv_exist = query_one("SELECT id FROM inventory WHERE variant_id = ?", (v_id,))
            if inv_exist:
                execute("UPDATE inventory SET stock_quantity = ? WHERE variant_id = ?", (v['stock'], v_id))
            else:
                execute(
                    "INSERT INTO inventory (id, product_id, variant_id, stock_quantity, low_stock_threshold) VALUES (?, ?, ?, ?, 10)",
                    (inv_id, p['id'], v_id, v['stock'])
                )

    # 3. Connect to Festivals Table
    fest_links = [
        ("fest-pongal", "fest-pongal-pot-brass", "Traditional Brass Paanai", 1),
        ("fest-pongal", "fest-pongal-sugarcane-turmeric", "Sugarcane & Turmeric Leaves", 2),
        ("fest-pongal", "fest-organic-mandavellam", "Pure Mandavellam for Sakkarai Pongal", 3),
        ("fest-deepavali", "fest-deepavali-sweet-box", "Royal Sweet & Savory Gift Hamper", 1),
        ("fest-deepavali", "fest-terracotta-diyas", "Traditional Baked Clay Diyas", 2),
        ("fest-deepavali", "prod-grb-ghee", "Ghee for Homemade Sweets", 3),
        ("fest-ayudha-pooja", "fest-ayudha-pooja-kit", "Complete 8-in-1 Pooja Samagri Kit", 1),
        ("fest-ayudha-pooja", "prod-cycle-pure-agarbathi", "Temple Heritage Agarbathi", 2)
    ]

    for fid, pid, tag, order in fest_links:
        # Check if link exists
        link_exist = query_one("SELECT id FROM festival_products WHERE festival_id = ? AND product_id = ?", (fid, pid))
        if not link_exist:
            execute(
                "INSERT INTO festival_products (id, festival_id, product_id, custom_tag, display_order) VALUES (?, ?, ?, ?, ?)",
                (str(uuid.uuid4()), fid, pid, tag, order)
            )

    print("[EXPAND] Successfully expanded categories, vegetables, fruits, sports equipment, and festival collections!")

if __name__ == '__main__':
    expand_catalog()
