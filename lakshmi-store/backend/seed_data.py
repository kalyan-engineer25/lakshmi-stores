import uuid
import json
from datetime import datetime
from backend.database import query_one, execute, transaction, execute_many
from backend.auth import ensure_admin_exists

def seed_database():
    """Seed comprehensive initial data for LAKSHMI STORE."""
    # First ensure admin exists
    ensure_admin_exists()

    # Check if categories already seeded
    existing_cat = query_one("SELECT COUNT(*) as cnt FROM categories")
    if existing_cat and existing_cat['cnt'] > 0:
        print("[SEED] Database already populated with catalog data.")
        return

    print("[SEED] Seeding LAKSHMI STORE catalog across 26 categories (A to Z)...")

    # Categories list (A to Z) with cultural and product-specific themes
    categories_data = [
        {
            "id": "cat-pulses",
            "slug": "pulses-and-dals",
            "name": "Pulses and Dals",
            "tamil_name": "பருப்பு வகைகள்",
            "description": "Premium quality South Indian farm-fresh pulses, unpolished toor dal, urad dal, and legumes.",
            "image_url": "https://images.unsplash.com/photo-1585994489330-5823ec831871?auto=format&fit=crop&w=600&q=80",
            "icon": "leaf",
            "theme_color": "#2E7D32",
            "accent_color": "#C8E6C9",
            "banner_url": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=1200&q=80",
            "display_order": 1
        },
        {
            "id": "cat-oils",
            "slug": "oils-and-ghee",
            "name": "Oils and Ghee",
            "tamil_name": "எண்ணெய் மற்றும் நெய்",
            "description": "Cold-pressed Chekku Gingelly oil, pure groundnut oil, virgin coconut oil, and aromatic Tamil Nadu cow ghee.",
            "image_url": "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?auto=format&fit=crop&w=600&q=80",
            "icon": "droplet",
            "theme_color": "#B68A42",
            "accent_color": "#FFF8E1",
            "banner_url": "https://images.unsplash.com/photo-1620706857370-e1b9770e8bb1?auto=format&fit=crop&w=1200&q=80",
            "display_order": 2
        },
        {
            "id": "cat-spices",
            "slug": "spices-and-masala",
            "name": "Spices and Masala",
            "tamil_name": "மசாலா மற்றும் மளிகைப் பொருட்கள்",
            "description": "Traditional Chettinad spices, Salem turmeric, Guntur red chilli powder, and authentic biryani masalas.",
            "image_url": "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?auto=format&fit=crop&w=600&q=80",
            "icon": "flame",
            "theme_color": "#9A422C",
            "accent_color": "#FFECB3",
            "banner_url": "https://images.unsplash.com/photo-1532336414038-cf19250c5757?auto=format&fit=crop&w=1200&q=80",
            "display_order": 3
        },
        {
            "id": "cat-flour",
            "slug": "flour-and-powders",
            "name": "Flour and Powders",
            "tamil_name": "மாவு மற்றும் பொடி வகைகள்",
            "description": "Stone-ground MP Sharbati wheat atta, traditional Idiyappam flour, Puttu podi, and healthy millet flours.",
            "image_url": "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=600&q=80",
            "icon": "wheat",
            "theme_color": "#D4AC0D",
            "accent_color": "#FEF9E7",
            "banner_url": "https://images.unsplash.com/photo-1586444248902-2f64eddc13df?auto=format&fit=crop&w=1200&q=80",
            "display_order": 4
        },
        {
            "id": "cat-rice",
            "slug": "rice-and-grains",
            "name": "Rice and Grains",
            "tamil_name": "அரிசி மற்றும் பாரம்பரிய தானியங்கள்",
            "description": "Aged Thanjavur Deluxe Ponni, Salem Idli Rice, fragrant Royal Basmati, and native millets (Thinai, Samai, Kuthiraivali).",
            "image_url": "https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=600&q=80",
            "icon": "disc",
            "theme_color": "#145A38",
            "accent_color": "#F4E8CC",
            "banner_url": "https://images.unsplash.com/photo-1536304929831-ee1ca9d44906?auto=format&fit=crop&w=1200&q=80",
            "display_order": 5
        },
        {
            "id": "cat-snacks",
            "slug": "snacks-and-bakery",
            "name": "Snacks and Bakery",
            "tamil_name": "தின்பண்டங்கள் மற்றும் பேக்கரி",
            "description": "Authentic Manapparai Murukku, spicy Madras mixture, fresh hot chips, baked cookies, and South Indian sweets.",
            "image_url": "https://images.unsplash.com/photo-1599490659213-e2b9527bd087?auto=format&fit=crop&w=600&q=80",
            "icon": "cookie",
            "theme_color": "#E67E22",
            "accent_color": "#FDEBD0",
            "banner_url": "https://images.unsplash.com/photo-1563729784474-d77dbb933a9e?auto=format&fit=crop&w=1200&q=80",
            "display_order": 6
        },
        {
            "id": "cat-health",
            "slug": "health-mixes-and-nutrition",
            "name": "Health Mixes and Nutrition",
            "tamil_name": "சத்து மாவு மற்றும் நட்ஸ்",
            "description": "Traditional Grandmothers Sathu Maavu, Ragi Malt, premium California almonds, cashews, and wild forest honey.",
            "image_url": "https://images.unsplash.com/photo-1505252585461-04db1eb84625?auto=format&fit=crop&w=600&q=80",
            "icon": "heart",
            "theme_color": "#27AE60",
            "accent_color": "#E8F8F5",
            "banner_url": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=1200&q=80",
            "display_order": 7
        },
        {
            "id": "cat-personal",
            "slug": "personal-care-and-beauty",
            "name": "Personal Care and Beauty",
            "tamil_name": "சுய பராமரிப்பு மற்றும் அழகு",
            "description": "Authentic herbal soaps, Shikakai, Ayurvedic shampoos, pure coconut oils, sandalwood powders, and skin care.",
            "image_url": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=600&q=80",
            "icon": "sparkles",
            "theme_color": "#8E44AD",
            "accent_color": "#F4ECF7",
            "banner_url": "https://images.unsplash.com/photo-1570172619644-dfd03ed5d881?auto=format&fit=crop&w=1200&q=80",
            "display_order": 8
        },
        {
            "id": "cat-cleaning",
            "slug": "cleaning-and-household-care",
            "name": "Cleaning and Household Care",
            "tamil_name": "துப்புரவு மற்றும் பராமரிப்பு",
            "description": "Top detergent powders, eco-friendly dishwash liquids, herbal floor disinfectants, and fresh room fragrances.",
            "image_url": "https://images.unsplash.com/photo-1583947215259-38e31be8751f?auto=format&fit=crop&w=600&q=80",
            "icon": "shield-check",
            "theme_color": "#2980B9",
            "accent_color": "#EBF5FB",
            "banner_url": "https://images.unsplash.com/photo-1563453392212-326f5e854473?auto=format&fit=crop&w=1200&q=80",
            "display_order": 9
        },
        {
            "id": "cat-plastic",
            "slug": "household-and-plastic-items",
            "name": "Household and Plastic Items",
            "tamil_name": "வீட்டு உபயோக பிளாஸ்டிக் பொருட்கள்",
            "description": "Durable Vaali (buckets), bathroom mugs, water storage drums, cloth drying stands, and mop sets.",
            "image_url": "https://images.unsplash.com/photo-1584992236310-6edddc08acff?auto=format&fit=crop&w=600&q=80",
            "icon": "package",
            "theme_color": "#16A085",
            "accent_color": "#E8F8F5",
            "banner_url": "https://images.unsplash.com/photo-1513694203232-719a280e022f?auto=format&fit=crop&w=1200&q=80",
            "display_order": 10
        },
        {
            "id": "cat-kitchen",
            "slug": "kitchenware",
            "name": "Kitchenware",
            "tamil_name": "பாரம்பரிய சமையலறை பாத்திரங்கள்",
            "description": "Salem heavy stainless steel plates, brass filter coffee dabarah sets, non-stick dosa tawas, and heavy kadai.",
            "image_url": "https://images.unsplash.com/photo-1556911220-e15b29be8c8f?auto=format&fit=crop&w=600&q=80",
            "icon": "coffee",
            "theme_color": "#795548",
            "accent_color": "#EFEBE9",
            "banner_url": "https://images.unsplash.com/photo-1544233726-9f1d2b27be8b?auto=format&fit=crop&w=1200&q=80",
            "display_order": 11
        },
        {
            "id": "cat-sports",
            "slug": "sports-and-fitness",
            "name": "Sports and Fitness",
            "tamil_name": "விளையாட்டு மற்றும் உடற்பயிற்சி",
            "description": "Kashmir willow cricket bats, Cosco shuttlecocks, tournament carrom boards, yoga mats, and dumbbells.",
            "image_url": "https://images.unsplash.com/photo-1517649763962-0c623266ddc0?auto=format&fit=crop&w=600&q=80",
            "icon": "activity",
            "theme_color": "#D35400",
            "accent_color": "#FBEEE6",
            "banner_url": "https://images.unsplash.com/photo-1461896836934-ffe607ba8211?auto=format&fit=crop&w=1200&q=80",
            "display_order": 12
        },
        {
            "id": "cat-stationery",
            "slug": "stationery-and-school-products",
            "name": "Stationery and School Products",
            "tamil_name": "நோட்டு புத்தகம் மற்றும் ஸ்டேஷனரி",
            "description": "Classmate long notebooks, premium ball pens, geometry instrument boxes, and school art essentials.",
            "image_url": "https://images.unsplash.com/photo-1583485088034-697b5bc54ccd?auto=format&fit=crop&w=600&q=80",
            "icon": "book-open",
            "theme_color": "#34495E",
            "accent_color": "#EAEDED",
            "banner_url": "https://images.unsplash.com/photo-1456735190827-d1262f71b8a3?auto=format&fit=crop&w=1200&q=80",
            "display_order": 13
        },
        {
            "id": "cat-dairy",
            "slug": "dairy-and-refrigerated-products",
            "name": "Dairy and Refrigerated Products",
            "tamil_name": "பால் மற்றும் பால் பொருட்கள்",
            "description": "Fresh cow milk, thick curd, farm eggs, soft malai paneer, butter, and spiced buttermilk.",
            "image_url": "https://images.unsplash.com/photo-1628088062854-d1870b4553da?auto=format&fit=crop&w=600&q=80",
            "icon": "cup-soda",
            "theme_color": "#2980B9",
            "accent_color": "#EAF2F8",
            "banner_url": "https://images.unsplash.com/photo-1528750997573-59b89d56f4f7?auto=format&fit=crop&w=1200&q=80",
            "display_order": 14
        },
        {
            "id": "cat-fresh",
            "slug": "fruits-and-vegetables",
            "name": "Fruits and Vegetables",
            "tamil_name": "பச்சை காய்கறிகள் மற்றும் பழங்கள்",
            "description": "Ooty carrots, country tomatoes, small sambar onions, Pollachi tender coconuts, and fresh bananas.",
            "image_url": "https://images.unsplash.com/photo-1610832958506-aa56368176cf?auto=format&fit=crop&w=600&q=80",
            "icon": "apple",
            "theme_color": "#27AE60",
            "accent_color": "#E9F7EF",
            "banner_url": "https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=1200&q=80",
            "display_order": 15
        },
        {
            "id": "cat-pooja",
            "slug": "pooja-and-religious-items",
            "name": "Pooja and Religious Items",
            "tamil_name": "பூஜை மற்றும் மங்கள பொருட்கள்",
            "description": "Pure Karpooram (camphor), fragrant Sambrani, Kuthuvilakku brass lamps, Pooja oil, and kumkum.",
            "image_url": "https://images.unsplash.com/photo-1609803384069-1cac665b11eb?auto=format&fit=crop&w=600&q=80",
            "icon": "sun",
            "theme_color": "#B7950B",
            "accent_color": "#FCF3CF",
            "banner_url": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?auto=format&fit=crop&w=1200&q=80",
            "display_order": 16
        },
        {
            "id": "cat-electrical",
            "slug": "electrical-and-utility",
            "name": "Electrical and Utility",
            "tamil_name": "மின்சார மற்றும் உபயோக பொருட்கள்",
            "description": "Energy-efficient LED bulbs, heavy-duty extension spike guards, emergency torches, and multi-plugs.",
            "image_url": "https://images.unsplash.com/photo-1550009158-9ebf69173e03?auto=format&fit=crop&w=600&q=80",
            "icon": "zap",
            "theme_color": "#F39C12",
            "accent_color": "#FEF5E7",
            "banner_url": "https://images.unsplash.com/photo-1508873696983-2df5293cb32b?auto=format&fit=crop&w=1200&q=80",
            "display_order": 17
        },
        {
            "id": "cat-baby",
            "slug": "baby-care",
            "name": "Baby Care",
            "tamil_name": "குழந்தைகள் பராமரிப்பு",
            "description": "Gentle baby bath soaps, pant-style diapers, non-fragrant baby wet wipes, and feeding accessories.",
            "image_url": "https://images.unsplash.com/photo-1515488042361-ee00e0ddd4e4?auto=format&fit=crop&w=600&q=80",
            "icon": "smile",
            "theme_color": "#E91E63",
            "accent_color": "#FCE4EC",
            "banner_url": "https://images.unsplash.com/photo-1522771739844-6a9f6d5f14af?auto=format&fit=crop&w=1200&q=80",
            "display_order": 18
        },
        {
            "id": "cat-pet",
            "slug": "pet-care",
            "name": "Pet Care",
            "tamil_name": "செல்லப்பிராணிகள் உணவு & பராமரிப்பு",
            "description": "Nutritious Pedigree dog food, Whiskas cat food, tick control pet shampoos, and chew bones.",
            "image_url": "https://images.unsplash.com/photo-1583511655857-d19b40a7a54e?auto=format&fit=crop&w=600&q=80",
            "icon": "award",
            "theme_color": "#795548",
            "accent_color": "#EFEBE9",
            "banner_url": "https://images.unsplash.com/photo-1548767797-d8c844163c4c?auto=format&fit=crop&w=1200&q=80",
            "display_order": 19
        },
        {
            "id": "cat-beverages",
            "slug": "beverages",
            "name": "Beverages",
            "tamil_name": "காபி, டீ மற்றும் பானங்கள்",
            "description": "Authentic Kumbakonam degree filter coffee chicory blend, Nilgiri dust tea, and fresh fruit cordials.",
            "image_url": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?auto=format&fit=crop&w=600&q=80",
            "icon": "coffee",
            "theme_color": "#6E2C00",
            "accent_color": "#EDBB99",
            "banner_url": "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?auto=format&fit=crop&w=1200&q=80",
            "display_order": 20
        },
        {
            "id": "cat-disposable",
            "slug": "disposable-products",
            "name": "Disposable Products",
            "tamil_name": "டிஸ்போசபிள் & பேப்பர் பொருட்கள்",
            "description": "Eco-friendly areca palm leaf plates, unbleached tissue napkins, food grade aluminium wrap, and paper cups.",
            "image_url": "https://images.unsplash.com/photo-1530587191325-3db32d826c18?auto=format&fit=crop&w=600&q=80",
            "icon": "file-text",
            "theme_color": "#5D6D7E",
            "accent_color": "#EAECEE",
            "banner_url": "https://images.unsplash.com/photo-1584992236310-6edddc08acff?auto=format&fit=crop&w=1200&q=80",
            "display_order": 21
        },
        {
            "id": "cat-decor",
            "slug": "home-decor-and-gifts",
            "name": "Home Decor and Gifts",
            "tamil_name": "வீட்டு அலங்காரம் மற்றும் பரிசுகள்",
            "description": "Traditional Tanjore painting photo frames, wall clocks, decorative brass bells, and festival gift packs.",
            "image_url": "https://images.unsplash.com/photo-1513519245088-0e12902e5a38?auto=format&fit=crop&w=600&q=80",
            "icon": "gift",
            "theme_color": "#9B59B6",
            "accent_color": "#F5EEF8",
            "banner_url": "https://images.unsplash.com/photo-1513519245088-0e12902e5a38?auto=format&fit=crop&w=1200&q=80",
            "display_order": 22
        },
        {
            "id": "cat-clothing",
            "slug": "clothing-essentials",
            "name": "Clothing Essentials",
            "tamil_name": "ஆடை அத்தியாவசியங்கள்",
            "description": "Erode cotton bath towels (thorthu), pure white dhotis with zari border, soft handkerchiefs, and socks.",
            "image_url": "https://images.unsplash.com/photo-1523381210434-271e8be1f52b?auto=format&fit=crop&w=600&q=80",
            "icon": "tag",
            "theme_color": "#117864",
            "accent_color": "#D1F2EB",
            "banner_url": "https://images.unsplash.com/photo-1489987707025-afc232f7ea0f?auto=format&fit=crop&w=1200&q=80",
            "display_order": 23
        },
        {
            "id": "cat-gardening",
            "slug": "gardening",
            "name": "Gardening",
            "tamil_name": "வீட்டுத் தோட்டம் & செடிகள்",
            "description": "Organic vermicompost, terracotta flower pots, native vegetable seeds, and spray watering cans.",
            "image_url": "https://images.unsplash.com/photo-1416879595882-3373a0480b5b?auto=format&fit=crop&w=600&q=80",
            "icon": "flower",
            "theme_color": "#229954",
            "accent_color": "#D5F5E3",
            "banner_url": "https://images.unsplash.com/photo-1416879595882-3373a0480b5b?auto=format&fit=crop&w=1200&q=80",
            "display_order": 24
        },
        {
            "id": "cat-hardware",
            "slug": "hardware-and-tools",
            "name": "Hardware and Tools",
            "tamil_name": "ஹார்டுவேர் மற்றும் கருவிகள்",
            "description": "Home tool kit with hammer, screwdriver sets, measuring tape, steel pliers, and high-bond adhesives.",
            "image_url": "https://images.unsplash.com/photo-1581783342308-f792dbdd27c5?auto=format&fit=crop&w=600&q=80",
            "icon": "tool",
            "theme_color": "#2C3E50",
            "accent_color": "#EAECEE",
            "banner_url": "https://images.unsplash.com/photo-1581783342308-f792dbdd27c5?auto=format&fit=crop&w=1200&q=80",
            "display_order": 25
        },
        {
            "id": "cat-travel",
            "slug": "travel-and-automobile-accessories",
            "name": "Travel and Automobile Accessories",
            "tamil_name": "பயணம் மற்றும் வாகன பொருட்கள்",
            "description": "Heavy-duty windproof rain umbrellas, microfiber car wash cloths, brass luggage padlocks, and car perfumes.",
            "image_url": "https://images.unsplash.com/photo-1507035895480-2b3156c31fc8?auto=format&fit=crop&w=600&q=80",
            "icon": "compass",
            "theme_color": "#1F618D",
            "accent_color": "#D4E6F1",
            "banner_url": "https://images.unsplash.com/photo-1507035895480-2b3156c31fc8?auto=format&fit=crop&w=1200&q=80",
            "display_order": 26
        }
    ]

    for cat in categories_data:
        execute(
            """INSERT INTO categories (id, slug, name, tamil_name, description, image_url, icon, theme_color, accent_color, banner_url, display_order)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (cat['id'], cat['slug'], cat['name'], cat['tamil_name'], cat['description'],
             cat['image_url'], cat['icon'], cat['theme_color'], cat['accent_color'], cat['banner_url'], cat['display_order'])
        )

    # Products with realistic Tamil Nadu brands, details, images, and variants
    products_seed = [
        # 1. Pulses & Dals
        {
            "id": "prod-udhayam-toor",
            "category_id": "cat-pulses",
            "name": "Udhayam Premium Toor Dal",
            "tamil_name": "உதயம் முதல் தர துவரம் பருப்பு",
            "brand": "Udhayam",
            "description": "Authentic South Indian unpolished toor dal directly sourced from select farms. High in protein, perfectly cooks soft and creamy for traditional Tamil Nadu Sambar and Rasam.",
            "specifications": "Dietary Preference: Vegetarian | Storage: Store in a cool dry airtight container | Shelf Life: 6 Months",
            "ingredients": "100% Pure Unpolished Yellow Pigeon Peas (Toor Dal)",
            "manufacturing_info": "Packed & Marketed by: Shri Ram Food Products, Madurai, Tamil Nadu. FSSAI Lic. No: 12415008000214",
            "expiry_info": "Best before 6 months from packaging date",
            "is_featured": 1,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.9,
            "review_count": 348,
            "images": [
                {"url": "https://images.unsplash.com/photo-1585994489330-5823ec831871?auto=format&fit=crop&w=800&q=80", "is_primary": 1},
                {"url": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=800&q=80", "is_primary": 0}
            ],
            "variants": [
                {"name": "500 g Pack", "weight": "500 g", "sku": "UDH-TOOR-500G", "original": 110.0, "selling": 98.0, "discount": 11, "default": 0, "stock": 85},
                {"name": "1 kg Economy Pack", "weight": "1 kg", "sku": "UDH-TOOR-1KG", "original": 210.0, "selling": 185.0, "discount": 12, "default": 1, "stock": 140},
                {"name": "5 kg Value Bag", "weight": "5 kg", "sku": "UDH-TOOR-5KG", "original": 1050.0, "selling": 890.0, "discount": 15, "default": 0, "stock": 45}
            ]
        },
        {
            "id": "prod-udhayam-urad",
            "category_id": "cat-pulses",
            "name": "Udhayam Whole White Urad Dal",
            "tamil_name": "உதயம் முழு உளுந்தம் பருப்பு (இட்லி உளுந்து)",
            "brand": "Udhayam",
            "description": "Cleaned, fat-grain whole white urad dal. Specially sorted to yield fluffy, soft idlis and crisp golden medu vadas with superior batter rise.",
            "specifications": "Grade: Premium Whole Cleaned | Batter Yield: 1:4 Ratio | FSSAI Approved",
            "ingredients": "100% Pure Skinned Whole Black Gram",
            "manufacturing_info": "Shri Ram Food Products, Tamil Nadu",
            "expiry_info": "Best before 6 months",
            "is_featured": 1,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.8,
            "review_count": 215,
            "images": [
                {"url": "https://images.unsplash.com/photo-1515543237350-b3eea1ec8082?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "1 kg Pack", "weight": "1 kg", "sku": "UDH-URAD-1KG", "original": 175.0, "selling": 155.0, "discount": 11, "default": 1, "stock": 120},
                {"name": "2 kg Pack", "weight": "2 kg", "sku": "UDH-URAD-2KG", "original": 350.0, "selling": 299.0, "discount": 15, "default": 0, "stock": 50}
            ]
        },

        # 2. Oils & Ghee
        {
            "id": "prod-idhayam-gingelly",
            "category_id": "cat-oils",
            "name": "Idhayam Pure Gingelly (Sesame) Oil",
            "tamil_name": "இதயம் சுத்தமான நல்லெண்ணெய்",
            "brand": "Idhayam",
            "description": "The pride of Tamil Nadu households since 1986. Made from carefully selected white sesame seeds and natural palm jaggery. Indispensable for Idli Podi, Fish Curry, and Vatha Kuzhambu.",
            "specifications": "Processing: Cold-pressed / Traditional Chekku | Trans Fat: 0g | Cholesterol: 0mg",
            "ingredients": "Pure Sesame Seed Oil, Natural Jaggery",
            "manufacturing_info": "V.V.V & Sons Edible Oils Limited, Virudhunagar, Tamil Nadu - 626001",
            "expiry_info": "12 months from date of packing",
            "is_featured": 1,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 5.0,
            "review_count": 512,
            "images": [
                {"url": "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?auto=format&fit=crop&w=800&q=80", "is_primary": 1},
                {"url": "https://images.unsplash.com/photo-1620706857370-e1b9770e8bb1?auto=format&fit=crop&w=800&q=80", "is_primary": 0}
            ],
            "variants": [
                {"name": "500 ml Pouch", "weight": "500 ml", "sku": "IDH-SES-500ML", "original": 210.0, "selling": 195.0, "discount": 7, "default": 0, "stock": 90},
                {"name": "1 Litre Bottle", "weight": "1 L", "sku": "IDH-SES-1L", "original": 420.0, "selling": 380.0, "discount": 10, "default": 1, "stock": 130},
                {"name": "5 Litre Can", "weight": "5 L", "sku": "IDH-SES-5L", "original": 2050.0, "selling": 1840.0, "discount": 10, "default": 0, "stock": 25}
            ]
        },
        {
            "id": "prod-grb-ghee",
            "category_id": "cat-oils",
            "name": "GRB Pure Cow Ghee (மணமணக்கும் நெய்)",
            "tamil_name": "ஜி.ஆர்.பி தூய பசு நெய்",
            "brand": "GRB",
            "description": "Rich golden aroma and traditional granulate (மணல் மணலான) texture made using traditional churning. Elevates sweet pongal, hot rice, and festival sweets.",
            "specifications": "Source: 100% Pure Cow Milk Fat | Aroma: Traditional Roasted | Agmark Certified",
            "ingredients": "Pure Clarified Butterfat (Milk Fat)",
            "manufacturing_info": "GRB Dairy Foods Pvt Ltd, Hosur, Tamil Nadu",
            "expiry_info": "9 months from packaging",
            "is_featured": 1,
            "is_daily_essential": 0,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.9,
            "review_count": 418,
            "images": [
                {"url": "https://images.unsplash.com/photo-1589927986089-35812388d1f4?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "200 ml Jar", "weight": "200 ml", "sku": "GRB-GHEE-200ML", "original": 180.0, "selling": 165.0, "discount": 8, "default": 0, "stock": 70},
                {"name": "500 ml Jar", "weight": "500 ml", "sku": "GRB-GHEE-500ML", "original": 430.0, "selling": 395.0, "discount": 8, "default": 1, "stock": 85},
                {"name": "1 Litre Tin", "weight": "1 L", "sku": "GRB-GHEE-1L", "original": 850.0, "selling": 775.0, "discount": 9, "default": 0, "stock": 35}
            ]
        },

        # 3. Spices & Masala
        {
            "id": "prod-aachi-kulambu-chilli",
            "category_id": "cat-spices",
            "name": "Aachi Kulambu Chilli Masala",
            "tamil_name": "ஆச்சி குழம்பு மிளகாய் தூள்",
            "brand": "Aachi",
            "description": "The secret blend of South Indian kitchens! Perfectly balanced sun-dried chillies, coriander, cumin, and fenugreek for authentic Kara Kuzhambu and Meen Kuzhambu.",
            "specifications": "Type: Complete Kulambu Blend | Added Preservatives: None | No Artificial Colors",
            "ingredients": "Chilli, Coriander, Pepper, Cumin, Fenugreek, Mustard, Curry Leaves, Turmeric",
            "manufacturing_info": "Aachi Spices & Foods Pvt Ltd, Chennai, Tamil Nadu",
            "expiry_info": "12 months from packing",
            "is_featured": 1,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.7,
            "review_count": 189,
            "images": [
                {"url": "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "200 g Pack", "weight": "200 g", "sku": "AAC-KUL-200G", "original": 75.0, "selling": 65.0, "discount": 13, "default": 0, "stock": 100},
                {"name": "500 g Pack", "weight": "500 g", "sku": "AAC-KUL-500G", "original": 175.0, "selling": 149.0, "discount": 15, "default": 1, "stock": 150}
            ]
        },
        {
            "id": "prod-sakthi-turmeric",
            "category_id": "cat-spices",
            "name": "Sakthi Pure Salem Turmeric Powder",
            "tamil_name": "சக்தி தூய சேலம் மஞ்சள் தூள்",
            "brand": "Sakthi",
            "description": "100% natural, high-curcumin turmeric powder ground from Salem gold turmeric fingers. Renowned for its vibrant yellow color and immune-boosting properties.",
            "specifications": "Curcumin Content: >3.5% | Purity: 100% Natural | Grade: Agmark",
            "ingredients": "Pure Salem Turmeric Fingers",
            "manufacturing_info": "Sakthi Masala Pvt Ltd, Erode, Tamil Nadu",
            "expiry_info": "12 months from packing",
            "is_featured": 0,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.8,
            "review_count": 164,
            "images": [
                {"url": "https://images.unsplash.com/photo-1615485290382-441e4d049cb5?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "200 g Pack", "weight": "200 g", "sku": "SAK-TUR-200G", "original": 65.0, "selling": 55.0, "discount": 15, "default": 1, "stock": 110},
                {"name": "500 g Pack", "weight": "500 g", "sku": "SAK-TUR-500G", "original": 150.0, "selling": 128.0, "discount": 15, "default": 0, "stock": 90}
            ]
        },

        # 4. Flour & Powders
        {
            "id": "prod-aashirvaad-atta",
            "category_id": "cat-flour",
            "name": "Aashirvaad Superior MP Sharbati Whole Wheat Atta",
            "tamil_name": "ஆசிர்வாத் கோதுமை மாவு",
            "brand": "Aashirvaad",
            "description": "Crafted from heavy, golden Sharbati grains nurtured in the fertile soils of Sehore, Madhya Pradesh. Delivers rotis that stay super soft for hours.",
            "specifications": "Dietary Fiber: 11.2g per 100g | Zero Maida | Traditional Chakki Ground",
            "ingredients": "100% Whole Wheat Grain",
            "manufacturing_info": "ITC Limited, Chennai Plant, Tamil Nadu",
            "expiry_info": "3 months from date of packaging",
            "is_featured": 1,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.9,
            "review_count": 680,
            "images": [
                {"url": "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=800&q=80", "is_primary": 1},
                {"url": "https://images.unsplash.com/photo-1586444248902-2f64eddc13df?auto=format&fit=crop&w=800&q=80", "is_primary": 0}
            ],
            "variants": [
                {"name": "1 kg Pack", "weight": "1 kg", "sku": "AASH-ATTA-1KG", "original": 68.0, "selling": 60.0, "discount": 12, "default": 0, "stock": 80},
                {"name": "5 kg Family Pack", "weight": "5 kg", "sku": "AASH-ATTA-5KG", "original": 320.0, "selling": 275.0, "discount": 14, "default": 1, "stock": 160},
                {"name": "10 kg Mega Pack", "weight": "10 kg", "sku": "AASH-ATTA-10KG", "original": 620.0, "selling": 529.0, "discount": 15, "default": 0, "stock": 90}
            ]
        },
        {
            "id": "prod-anil-idiyappam-flour",
            "category_id": "cat-flour",
            "name": "Anil Roasted Rice Idiyappam Flour",
            "tamil_name": "அனில் வறுத்த இடியாப்ப மாவு",
            "brand": "Anil",
            "description": "Pre-roasted fine rice flour formulated specifically for soft, non-sticky string hoppers (Idiyappam) and kozhukattai. Prepared in Dindigul, Tamil Nadu.",
            "specifications": "Processing: Steam roasted | Texture: Ultra fine | Gluten Free",
            "ingredients": "Select White Rice Grain",
            "manufacturing_info": "Top Anil Marketing Company, Dindigul, Tamil Nadu",
            "expiry_info": "6 months from packaging",
            "is_featured": 0,
            "is_daily_essential": 0,
            "is_bestseller": 0,
            "is_new_arrival": 1,
            "rating": 4.7,
            "review_count": 88,
            "images": [
                {"url": "https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "500 g Pack", "weight": "500 g", "sku": "ANIL-IDIY-500G", "original": 55.0, "selling": 48.0, "discount": 13, "default": 1, "stock": 70},
                {"name": "1 kg Pack", "weight": "1 kg", "sku": "ANIL-IDIY-1KG", "original": 105.0, "selling": 92.0, "discount": 12, "default": 0, "stock": 90}
            ]
        },

        # 5. Rice & Grains
        {
            "id": "prod-deluxe-ponni-rice",
            "category_id": "cat-rice",
            "name": "Thanjavur Aged Deluxe Ponni Boiled Rice",
            "tamil_name": "தஞ்சாவூர் 1 வருட பழைய டீலக்ஸ் பொன்னி அரிசி",
            "brand": "Lakshmi Heritage",
            "description": "Naturally aged for 12 months in Thanjavur granaries. Slender, aromatic, non-sticky grains that swell gently upon cooking. The ultimate staple for everyday South Indian meals.",
            "specifications": "Grain Length: Medium Slender | Aging: 1 Year Natural Cure | Moisture: <13%",
            "ingredients": "100% Parboiled Ponni Paddy Rice",
            "manufacturing_info": "Milled & Packed in Thanjavur Delta Mills, Tamil Nadu",
            "expiry_info": "12 months from packing date",
            "is_featured": 1,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 5.0,
            "review_count": 742,
            "images": [
                {"url": "https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=800&q=80", "is_primary": 1},
                {"url": "https://images.unsplash.com/photo-1536304929831-ee1ca9d44906?auto=format&fit=crop&w=800&q=80", "is_primary": 0}
            ],
            "variants": [
                {"name": "5 kg Bag", "weight": "5 kg", "sku": "LAK-PONNI-5KG", "original": 380.0, "selling": 335.0, "discount": 12, "default": 0, "stock": 110},
                {"name": "10 kg Bag", "weight": "10 kg", "sku": "LAK-PONNI-10KG", "original": 740.0, "selling": 649.0, "discount": 12, "default": 1, "stock": 180},
                {"name": "25 kg Master Sack", "weight": "25 kg", "sku": "LAK-PONNI-25KG", "original": 1750.0, "selling": 1499.0, "discount": 14, "default": 0, "stock": 60}
            ]
        },
        {
            "id": "prod-kavuni-black-rice",
            "category_id": "cat-rice",
            "name": "Chettinad Karuppu Kavuni (Black) Rice",
            "tamil_name": "செட்டிநாடு பாரம்பரிய கருப்பு கவுனி அரிசி",
            "brand": "Chettinad Organics",
            "description": "Ancient royal rice of Tamil Nadu packed with powerful anthocyanin antioxidants, low glycemic index, and earthy nutty flavor. Famous for sweet porridge and halwa.",
            "specifications": "GI: Low (<50) | Antioxidants: Rich in Anthocyanins | Organic Certified",
            "ingredients": "Whole Black Kavuni Rice",
            "manufacturing_info": "Chettinad Traditional Farmers Consortium, Karaikudi, Tamil Nadu",
            "expiry_info": "9 months",
            "is_featured": 1,
            "is_daily_essential": 0,
            "is_bestseller": 0,
            "is_new_arrival": 1,
            "rating": 4.9,
            "review_count": 94,
            "images": [
                {"url": "https://images.unsplash.com/photo-1536304929831-ee1ca9d44906?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "500 g Pack", "weight": "500 g", "sku": "KAVUNI-500G", "original": 140.0, "selling": 120.0, "discount": 14, "default": 0, "stock": 50},
                {"name": "1 kg Pack", "weight": "1 kg", "sku": "KAVUNI-1KG", "original": 260.0, "selling": 225.0, "discount": 13, "default": 1, "stock": 65}
            ]
        },

        # 6. Snacks & Bakery
        {
            "id": "prod-grand-sweets-kai-murukku",
            "category_id": "cat-snacks",
            "name": "Grand Sweets Handcrafted Kai Murukku",
            "tamil_name": "தி கிராண்ட் ஸ்வீட்ஸ் கை முறுக்கு",
            "brand": "Grand Sweets & Snacks",
            "description": "Master artisan hand-twisted crunchy murukku prepared in fresh pure groundnut oil and butter with cumin seeds and asafoetida. An authentic Chennai specialty.",
            "specifications": "Style: Traditional Hand Spun | Fresh Daily Batch | Zero Artificial Flavors",
            "ingredients": "Raw Rice Flour, Urad Dal Flour, Pure Butter, Cumin, Asafoetida, Salt, Groundnut Oil",
            "manufacturing_info": "The Grand Sweets and Snacks, Chennai, Tamil Nadu",
            "expiry_info": "45 days from packing",
            "is_featured": 1,
            "is_daily_essential": 0,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.9,
            "review_count": 312,
            "images": [
                {"url": "https://images.unsplash.com/photo-1599490659213-e2b9527bd087?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "250 g Box", "weight": "250 g", "sku": "GS-MURUKKU-250G", "original": 130.0, "selling": 115.0, "discount": 12, "default": 1, "stock": 80},
                {"name": "500 g Box", "weight": "500 g", "sku": "GS-MURUKKU-500G", "original": 250.0, "selling": 220.0, "discount": 12, "default": 0, "stock": 60}
            ]
        },

        # 7. Health Mixes & Nutrition
        {
            "id": "prod-manna-health-mix",
            "category_id": "cat-health",
            "name": "Manna 100% Natural Multigrain Health Mix (Sathu Maavu)",
            "tamil_name": "மன்னா மல்டிகிரைன் சத்து மாவு",
            "brand": "Manna",
            "description": "Wholesome blend of 14 natural grains, millets, pulses, and nuts. Free of added sugar, artificial flavors, and preservatives. Ideal morning porridge for all ages.",
            "specifications": "14 Natural Ingredients | No Added Sugar | Rich in Iron & Calcium",
            "ingredients": "Ragi, Bajra, Corn, Jowar, Barley, Green Gram, Fried Gram, Wheat, Soya, Sago, Groundnut, Cardamom, Cashew, Almond",
            "manufacturing_info": "Southern Health Foods Pvt Ltd, Chennai, Tamil Nadu",
            "expiry_info": "9 months",
            "is_featured": 1,
            "is_daily_essential": 0,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.8,
            "review_count": 275,
            "images": [
                {"url": "https://images.unsplash.com/photo-1505252585461-04db1eb84625?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "500 g Pack", "weight": "500 g", "sku": "MANNA-500G", "original": 170.0, "selling": 149.0, "discount": 12, "default": 1, "stock": 95},
                {"name": "1 kg Value Pack", "weight": "1 kg", "sku": "MANNA-1KG", "original": 320.0, "selling": 285.0, "discount": 11, "default": 0, "stock": 70}
            ]
        },

        # 8. Personal Care & Beauty
        {
            "id": "prod-hamam-neem-soap",
            "category_id": "cat-personal",
            "name": "Hamam 100% Pure Neem & Tulsi Herbal Bathing Soap",
            "tamil_name": "ஹமாம் தூய வேப்பிலை மூலிகை சோப்பு",
            "brand": "Hamam",
            "description": "Tamil Nadu's beloved heritage soap enriched with pure Neem oil, Tulsi extract, and Aloe Vera. Provides natural protection from sweat bacteria and heat rash.",
            "specifications": "TFM: Grade 1 Soap (76%) | Active Herbals: 100% Neem Oil Extract",
            "ingredients": "Sodium Palmate, Neem Seed Oil, Ocimum Sanctum (Tulsi) Leaf Extract, Aloe Barbadensis Leaf Juice",
            "manufacturing_info": "Hindustan Unilever Limited, Chennai Unit",
            "expiry_info": "24 months",
            "is_featured": 1,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.8,
            "review_count": 520,
            "images": [
                {"url": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "Pack of 3 (100g each)", "weight": "3 x 100g", "sku": "HAMAM-3X100", "original": 135.0, "selling": 118.0, "discount": 13, "default": 1, "stock": 130},
                {"name": "Family Pack of 5 (100g each)", "weight": "5 x 100g", "sku": "HAMAM-5X100", "original": 225.0, "selling": 189.0, "discount": 16, "default": 0, "stock": 95}
            ]
        },

        # 9. Cleaning & Household Care
        {
            "id": "prod-surf-excel-matic-liquid",
            "category_id": "cat-cleaning",
            "name": "Surf Excel Matic Front & Top Load Detergent Liquid",
            "tamil_name": "சர்ப் எக்செல் மேட்டிக் துணி துவைக்கும் லிக்விட்",
            "brand": "Surf Excel",
            "description": "Concentrated liquid detergent designed to dissolve completely in washing machines. Removes tough curry and mud stains in just 1 wash without leaving residue.",
            "specifications": "Form: Concentrated Blue Liquid | Machine Type: Top & Front Load Compatible",
            "ingredients": "Surfactants, Stain Enzymes, Optical Brighteners, Fresh Fragrance",
            "manufacturing_info": "Hindustan Unilever Ltd",
            "expiry_info": "24 months",
            "is_featured": 1,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.9,
            "review_count": 412,
            "images": [
                {"url": "https://images.unsplash.com/photo-1583947215259-38e31be8751f?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "1 Litre Bottle", "weight": "1 L", "sku": "SURF-LIQ-1L", "original": 230.0, "selling": 199.0, "discount": 13, "default": 1, "stock": 110},
                {"name": "2 Litre Refill Pouch", "weight": "2 L", "sku": "SURF-LIQ-2L", "original": 420.0, "selling": 359.0, "discount": 15, "default": 0, "stock": 80}
            ]
        },

        # 10. Household & Plastic
        {
            "id": "prod-milton-water-bucket-set",
            "category_id": "cat-plastic",
            "name": "Milton Premium Heavy Duty Bathroom Vaali (Bucket) & Mug Set",
            "tamil_name": "மில்டன் பிரீமியம் பிளாஸ்டிக் வாலி மற்றும் மக் செட்",
            "brand": "Milton",
            "description": "100% Virgin BPA-free polypropylene bucket with sturdy ergonomic handle and matching pour mug. Non-fade Tamil Nadu temple green color.",
            "specifications": "Capacity: 20 Litre Bucket + 1 Litre Mug | Material: 100% Virgin Food-Grade Polypropylene",
            "ingredients": "Virgin BPA-Free Polymer",
            "manufacturing_info": "Hamilton Housewares Pvt Ltd",
            "expiry_info": "Lifetime durable plastic",
            "is_featured": 0,
            "is_daily_essential": 0,
            "is_bestseller": 0,
            "is_new_arrival": 0,
            "rating": 4.7,
            "review_count": 86,
            "images": [
                {"url": "https://images.unsplash.com/photo-1584992236310-6edddc08acff?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "16L Bucket + Mug", "weight": "16 L", "sku": "MILTON-16L-SET", "original": 380.0, "selling": 319.0, "discount": 16, "default": 0, "stock": 40},
                {"name": "20L Heavy Bucket + Mug", "weight": "20 L", "sku": "MILTON-20L-SET", "original": 460.0, "selling": 389.0, "discount": 15, "default": 1, "stock": 60}
            ]
        },

        # 11. Kitchenware
        {
            "id": "prod-butterfly-stainless-cooker",
            "category_id": "cat-kitchen",
            "name": "Butterfly Blue Flame Stainless Steel Pressure Cooker",
            "tamil_name": "பட்டர்ஃபிளை ஸ்டெயின்லெஸ் ஸ்டீல் பிரஷர் குக்கர்",
            "brand": "Butterfly",
            "description": "Salem high-grade stainless steel with impact-bonded sandwich base for even heat distribution on gas stove and induction. Cooks dal, rice, and pongal faster.",
            "specifications": "Body: AISI 304 Food Grade Stainless Steel | Base: Induction & Gas Compatible | Warranty: 5 Years",
            "ingredients": "High Grade Stainless Steel & Bakelite Handles",
            "manufacturing_info": "Butterfly Gandhimathi Appliances Ltd, Kelambakkam, Tamil Nadu",
            "expiry_info": "5 Year Manufacturer Warranty",
            "is_featured": 1,
            "is_daily_essential": 0,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.9,
            "review_count": 310,
            "images": [
                {"url": "https://images.unsplash.com/photo-1556911220-e15b29be8c8f?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "3 Litre Cooker", "weight": "3 L", "sku": "BUTTER-CKR-3L", "original": 2100.0, "selling": 1699.0, "discount": 19, "default": 1, "stock": 40},
                {"name": "5 Litre Family Cooker", "weight": "5 L", "sku": "BUTTER-CKR-5L", "original": 2800.0, "selling": 2249.0, "discount": 20, "default": 0, "stock": 35}
            ]
        },

        # 12. Sports & Fitness
        {
            "id": "prod-sg-cricket-bat",
            "category_id": "cat-sports",
            "name": "SG Kashmir Willow Full Size Cricket Bat",
            "tamil_name": "எஸ்.ஜி காஷ்மீர் வில்லோ கிரிக்கெட் மட்டை",
            "brand": "SG Sports",
            "description": "Selected Kashmir willow handcrafted with thick edges and curved blade for powerful boundary hitting. Fitted with cane handle and chevron grip.",
            "specifications": "Handle: Singapore Cane 3-Way Insertion | Size: Full Size Short Handle | Weight: 1180-1220g",
            "ingredients": "Natural Kashmir Willow Wood & Natural Rubber Grip",
            "manufacturing_info": "Sanspareils Greenlands Pvt Ltd",
            "expiry_info": "Durable Sports Equipment",
            "is_featured": 1,
            "is_daily_essential": 0,
            "is_bestseller": 0,
            "is_new_arrival": 1,
            "rating": 4.8,
            "review_count": 142,
            "images": [
                {"url": "https://images.unsplash.com/photo-1531415074968-036ba1b575da?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "Size 6 (Youth)", "weight": "Size 6", "sku": "SG-BAT-S6", "original": 1499.0, "selling": 1249.0, "discount": 17, "default": 0, "stock": 25},
                {"name": "Full Size Short Handle", "weight": "Full Size SH", "sku": "SG-BAT-SH", "original": 1999.0, "selling": 1599.0, "discount": 20, "default": 1, "stock": 30}
            ]
        },

        # 13. Pooja & Religious
        {
            "id": "prod-cycle-pure-agarbathi",
            "category_id": "cat-pooja",
            "name": "Cycle Pure Yagna Heritage Natural Flora Agarbathi",
            "tamil_name": "சைக்கிள் பியூர் யாக பாரம்பரிய நறுமண ஊதுபத்தி",
            "brand": "Cycle Pure",
            "description": "Traditional temple aroma created using pure natural halmaddi, frankincense, sandalwood dust, and herbs. Creates a divine spiritual atmosphere in home pooja rooms.",
            "specifications": "Burn Time: Approx 45 Minutes per stick | Fragrance: Vedic Temple Sandal & Amber",
            "ingredients": "Natural Wood Powder, Essential Oils, Gums, Resins",
            "manufacturing_info": "NR Group, Cycle Pure Agarbathies, Mysore",
            "expiry_info": "Best before 2 years",
            "is_featured": 1,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.9,
            "review_count": 380,
            "images": [
                {"url": "https://images.unsplash.com/photo-1609803384069-1cac665b11eb?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "Pack of 2 (80 Sticks)", "weight": "80 Sticks", "sku": "CYCLE-AGAR-80S", "original": 120.0, "selling": 105.0, "discount": 12, "default": 1, "stock": 140},
                {"name": "Jumbo Box (200 Sticks)", "weight": "200 Sticks", "sku": "CYCLE-AGAR-200S", "original": 280.0, "selling": 239.0, "discount": 15, "default": 0, "stock": 85}
            ]
        },

        # 14. Dairy
        {
            "id": "prod-aavin-toned-milk",
            "category_id": "cat-dairy",
            "name": "Aavin Fresh Toned Milk (Blue Pouch)",
            "tamil_name": "ஆவின் சமன்படுத்தப்பட்ட பால்",
            "brand": "Aavin",
            "description": "Tamil Nadu Cooperative Milk Producers Federation fresh pasteurized toned milk. Wholesome, pure, and rich in natural milk nutrients for daily coffee and tea.",
            "specifications": "Fat: 3.0% Minimum | SNF: 8.5% Minimum | Pasteurized Homogenized",
            "ingredients": "Fresh Cow Milk & Standardized Milk Solids",
            "manufacturing_info": "The Tamil Nadu Co-operative Milk Producers' Federation Ltd (TCMPF), Chennai",
            "expiry_info": "Use within 48 hours of packaging. Keep refrigerated.",
            "is_featured": 0,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.8,
            "review_count": 610,
            "images": [
                {"url": "https://images.unsplash.com/photo-1528750997573-59b89d56f4f7?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "500 ml Pouch", "weight": "500 ml", "sku": "AAVIN-MILK-500ML", "original": 25.0, "selling": 25.0, "discount": 0, "default": 0, "stock": 120},
                {"name": "1 Litre (2 x 500ml)", "weight": "1 L", "sku": "AAVIN-MILK-1L", "original": 50.0, "selling": 50.0, "discount": 0, "default": 1, "stock": 150}
            ]
        },

        # 15. Fresh Fruits & Vegetables
        {
            "id": "prod-pollachi-tender-coconut",
            "category_id": "cat-fresh",
            "name": "Fresh Pollachi Green Tender Coconut (இளநீர்)",
            "tamil_name": "பொள்ளாச்சி பசும் இளநீர்",
            "brand": "Pollachi Direct",
            "description": "Harvested fresh from certified coconut groves of Pollachi. Loaded with natural electrolytes, refreshing sweet coconut water, and tender malai.",
            "specifications": "Water Volume: 350-450ml approx | 100% Raw & Natural | Zero Additives",
            "ingredients": "Fresh Farm Cut Tender Coconut",
            "manufacturing_info": "Direct Farm Harvest, Pollachi, Coimbatore District, Tamil Nadu",
            "expiry_info": "Consume fresh within 3 days",
            "is_featured": 1,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 5.0,
            "review_count": 482,
            "images": [
                {"url": "https://images.unsplash.com/photo-1589182373726-e4f658ab50f0?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "1 Nut (Fresh Cut)", "weight": "1 Piece", "sku": "COCONUT-1PC", "original": 60.0, "selling": 50.0, "discount": 17, "default": 1, "stock": 120},
                {"name": "Pack of 4 Nuts", "weight": "4 Pieces", "sku": "COCONUT-4PC", "original": 240.0, "selling": 190.0, "discount": 21, "default": 0, "stock": 35}
            ]
        },

        # 16. Beverages
        {
            "id": "prod-narasus-filter-coffee",
            "category_id": "cat-beverages",
            "name": "Narasu's Udhayam Traditional Filter Coffee (80:20 Blend)",
            "tamil_name": "நரசுஸ் உதயம் பாரம்பரிய பில்டர் காபி தூள்",
            "brand": "Narasu's",
            "description": "The quintessential Salem filter coffee blend since 1926. 80% Plantation Arabica and Robusta coffee roasted dark and blended with 20% fine chicory for that thick golden decoction.",
            "specifications": "Roast Level: Dark Southern Roast | Blend: 80% Coffee, 20% Chicory",
            "ingredients": "Plantation Arabica and Robusta Coffee (80%), Chicory (20%)",
            "manufacturing_info": "Narasu's Coffee Company, Salem, Tamil Nadu",
            "expiry_info": "9 months",
            "is_featured": 1,
            "is_daily_essential": 1,
            "is_bestseller": 1,
            "is_new_arrival": 0,
            "rating": 4.9,
            "review_count": 420,
            "images": [
                {"url": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?auto=format&fit=crop&w=800&q=80", "is_primary": 1}
            ],
            "variants": [
                {"name": "200 g Aroma Pack", "weight": "200 g", "sku": "NAR-COF-200G", "original": 140.0, "selling": 125.0, "discount": 11, "default": 0, "stock": 90},
                {"name": "500 g Value Pack", "weight": "500 g", "sku": "NAR-COF-500G", "original": 340.0, "selling": 298.0, "discount": 12, "default": 1, "stock": 140}
            ]
        }
    ]

    for p in products_seed:
        execute(
            """INSERT INTO products (id, category_id, name, tamil_name, brand, description, specifications,
                                     ingredients, manufacturing_info, expiry_info, is_featured, is_daily_essential,
                                     is_bestseller, is_new_arrival, rating, review_count)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (p['id'], p['category_id'], p['name'], p['tamil_name'], p['brand'], p['description'],
             p['specifications'], p['ingredients'], p['manufacturing_info'], p['expiry_info'],
             p['is_featured'], p['is_daily_essential'], p['is_bestseller'], p['is_new_arrival'],
             p['rating'], p['review_count'])
        )

        # Images
        for idx, img in enumerate(p['images']):
            img_id = f"{p['id']}-img-{idx+1}"
            execute(
                """INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, display_order)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (img_id, p['id'], img['url'], p['name'], img['is_primary'], idx)
            )

        # Variants & Inventory
        for idx, v in enumerate(p['variants']):
            v_id = f"{p['id']}-var-{idx+1}"
            execute(
                """INSERT INTO product_variants (id, product_id, variant_name, weight_or_size, sku,
                                                original_price, selling_price, discount_percent, is_default)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (v_id, p['id'], v['name'], v['weight'], v['sku'], v['original'], v['selling'], v['discount'], v['default'])
            )
            # Inventory
            inv_id = f"inv-{v_id}"
            execute(
                """INSERT INTO inventory (id, product_id, variant_id, stock_quantity, low_stock_threshold)
                   VALUES (?, ?, ?, ?, ?)""",
                (inv_id, p['id'], v_id, v['stock'], 10)
            )

    # Initial Customer Reviews
    sample_reviews = [
        ("prod-udhayam-toor", "Sundaramurthy R.", 5, "Best quality toor dal in Chennai. Cooks very soft in pressure cooker within 3 whistles. Authentic sambar smell!"),
        ("prod-udhayam-toor", "Meenakshi Ramasamy", 5, "Unpolished, zero stones, and clean packaging. Delivered on time in Mylapore."),
        ("prod-idhayam-gingelly", "Kavitha Balaji", 5, "There is no match for Idhayam gingelly oil for making idli podi. Very genuine taste and aroma."),
        ("prod-deluxe-ponni-rice", "Dr. Senthil Nathan", 5, "Excellent 1-year old Ponni rice grains. Separates nicely without breaking. Our family loves it!"),
        ("prod-aashirvaad-atta", "Padma Venkat", 5, "Very soft chapatis. Best price in town compared to other stores."),
        ("prod-grb-ghee", "Ganesh Kumar", 5, "Pure granulate texture. Made Mysore Pak for festival with this, came out fabulous.")
    ]
    for p_id, uname, rating, comment in sample_reviews:
        execute(
            """INSERT INTO reviews (id, product_id, user_name, rating, comment, is_verified_purchase, status)
               VALUES (?, ?, ?, ?, ?, 1, 'approved')""",
            (str(uuid.uuid4()), p_id, uname, rating, comment)
        )

    # Festivals Data
    festivals_data = [
        {
            "id": "fest-pongal",
            "slug": "pongal",
            "name": "Pongal Harvest Festival",
            "tamil_name": "பொங்கல் திருநாள் சிறப்பு தொகுப்பு",
            "description": "Celebrate Thai Pongal with fresh harvested Raw Rice, Jaggery (Vellam), Sugarcane, Clay & Brass Pots, and auspicious Pooja Essentials.",
            "banner_url": "https://images.unsplash.com/photo-1610832958506-aa56368176cf?auto=format&fit=crop&w=1200&q=80",
            "theme_colors": json.dumps({"primary": "#800020", "gold": "#B68A42", "accent": "#FF9933"}),
            "start_date": "2026-01-10",
            "end_date": "2026-01-20",
            "is_active": 1,
            "display_order": 1
        },
        {
            "id": "fest-tamil-new-year",
            "slug": "tamil-new-year",
            "name": "Tamil New Year (Puthandu)",
            "tamil_name": "தமிழ்ப் புத்தாண்டு சிறப்பு மங்களப் பொருட்கள்",
            "description": "Ring in Chithirai 1 with traditional Panchangam items, Raw Mango, Neem flowers, Jaggery, and fresh fruits for the auspicious Kani viewing.",
            "banner_url": "https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=1200&q=80",
            "theme_colors": json.dumps({"primary": "#145A38", "gold": "#B68A42", "accent": "#F4E8CC"}),
            "start_date": "2026-04-10",
            "end_date": "2026-04-16",
            "is_active": 1,
            "display_order": 2
        },
        {
            "id": "fest-deepavali",
            "slug": "deepavali",
            "name": "Deepavali Celebration",
            "tamil_name": "தீபாவளி பண்டிகை இனிப்பு & பலகார விழா",
            "brand": "Lakshmi Deepavali",
            "description": "Sparkle this Diwali with premium South Indian sweet boxes, handmade mixture, pure cow ghee, dry fruits, and clay diyas.",
            "banner_url": "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?auto=format&fit=crop&w=1200&q=80",
            "theme_colors": json.dumps({"primary": "#9A422C", "gold": "#B68A42", "accent": "#FFBF00"}),
            "start_date": "2026-10-25",
            "end_date": "2026-11-12",
            "is_active": 1,
            "display_order": 3
        },
        {
            "id": "fest-ayudha-pooja",
            "slug": "ayudha-pooja",
            "name": "Ayudha Pooja & Saraswathi Pooja",
            "tamil_name": "ஆயுத பூஜை & சரஸ்வதி பூஜை சிறப்பு பொருட்கள்",
            "description": "Complete ritual combo with Pori, Kadalai, Aval, Country Jaggery, Fresh Lemons, Ash Gourd (Poosanikkai), and Chandanam.",
            "banner_url": "https://images.unsplash.com/photo-1609803384069-1cac665b11eb?auto=format&fit=crop&w=1200&q=80",
            "theme_colors": json.dumps({"primary": "#D4AC0D", "gold": "#B68A42", "accent": "#9A422C"}),
            "start_date": "2026-10-15",
            "end_date": "2026-10-22",
            "is_active": 1,
            "display_order": 4
        }
    ]

    for f in festivals_data:
        execute(
            """INSERT INTO festivals (id, slug, name, tamil_name, description, banner_url, theme_colors, start_date, end_date, is_active, display_order)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (f['id'], f['slug'], f['name'], f['tamil_name'], f['description'], f['banner_url'], f['theme_colors'],
             f['start_date'], f['end_date'], f['is_active'], f['display_order'])
        )

    # Festival products map
    festival_links = [
        ("fest-pongal", "prod-deluxe-ponni-rice", "Pongal Essential Raw Rice", 1),
        ("fest-pongal", "prod-grb-ghee", "Ghee for Sweet Sakkarai Pongal", 2),
        ("fest-pongal", "prod-cycle-pure-agarbathi", "Auspicious Pooja Incense", 3),
        ("fest-deepavali", "prod-grb-ghee", "For Homemade Sweets", 1),
        ("fest-deepavali", "prod-grand-sweets-kai-murukku", "Festival Special Murukku", 2),
        ("fest-ayudha-pooja", "prod-cycle-pure-agarbathi", "Pooja Incense & Camphor", 1)
    ]
    for fid, pid, tag, order in festival_links:
        execute(
            """INSERT INTO festival_products (id, festival_id, product_id, custom_tag, display_order)
               VALUES (?, ?, ?, ?, ?)""",
            (str(uuid.uuid4()), fid, pid, tag, order)
        )

    # Coupons
    coupons = [
        ("VANAKKAM10", "10% Welcome Discount on your first grocery basket", "percentage", 10.0, 399.0, 100.0),
        ("PONGAL15", "Flat 15% Off Festival Essentials on orders above ₹999", "percentage", 15.0, 999.0, 250.0),
        ("FREESHIP", "Free Delivery on orders above ₹299", "fixed", 40.0, 299.0, 40.0),
        ("LAKSHMI50", "Flat ₹50 Instant Discount for regular family baskets", "fixed", 50.0, 499.0, 50.0)
    ]
    for code, desc, dtype, val, min_o, max_d in coupons:
        execute(
            """INSERT INTO coupons (id, code, description, discount_type, discount_value, min_order_amount, max_discount_amount)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (str(uuid.uuid4()), code, desc, dtype, val, min_o, max_d)
        )

    # Store Settings defaults
    settings = [
        ("store_name", "LAKSHMI STORE", "Official brand name"),
        ("tagline", "Everything Your Home Needs", "Main store slogan"),
        ("phone", "+91 44 2814 1008", "Customer support helpline"),
        ("email", "support@lakshmistore.in", "Official contact email"),
        ("address", "No. 42, South Mada Street, Mylapore, Chennai, Tamil Nadu - 600004", "Store physical location"),
        ("whatsapp_number", "+919840155667", "Store owner WhatsApp for instant order alerts"),
        ("free_delivery_threshold", "499", "Minimum order amount for zero delivery fee in Tamil Nadu"),
        ("delivery_fee", "40", "Standard delivery charge for orders below free delivery threshold"),
        ("serviceable_pincodes", "600001,600002,600003,600004,600018,600028,600085,625001,625020,641001,641012,620001,636001,627001", "Comma separated serviceable Tamil Nadu pincodes")
    ]
    for k, v, d in settings:
        execute(
            """INSERT OR REPLACE INTO store_settings (id, setting_key, setting_value, description)
               VALUES (?, ?, ?, ?)""",
            (str(uuid.uuid4()), k, v, d)
        )

    print("[SEED] Successfully seeded categories, products, variants, festivals, coupons, and store settings!")
