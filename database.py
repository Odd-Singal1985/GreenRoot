import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "greenroot.db"

SEED_PRODUCTS = [
    {
        "sku": "GR-P-001",
        "name": "Money Plant",
        "botanical_name": "Epipremnum aureum",
        "pot_size": "5-inch nursery pot",
        "stock": 18,
        "price": 249,
        "mrp": 320,
        "description": "Hardy trailing vine with green and yellow heart-shaped leaves.",
        "category": "Indoor Plants",
        "rating": 4.8,
        "care_tip": "Light: Bright indirect light. Watering: Twice a week when topsoil feels dry. Pet safety: Mildly toxic to cats and dogs if chewed.",
        "image": "money_plant.jpg",
    },
    {
        "sku": "GR-P-002",
        "name": "Snake Plant",
        "botanical_name": "Sansevieria trifasciata",
        "pot_size": "6-inch nursery pot",
        "stock": 12,
        "price": 399,
        "mrp": 499,
        "description": "Upright sword-like leaves that tolerate low light and missed waterings.",
        "category": "Indoor Plants",
        "rating": 4.9,
        "care_tip": "Light: Low to bright indirect light. Watering: Once every 10 to 14 days. Pet safety: Keep away from pets.",
        "image": "snake_plant.jpg",
    },
    {
        "sku": "GR-P-003",
        "name": "Aloe Vera",
        "botanical_name": "Aloe barbadensis miller",
        "pot_size": "5-inch nursery pot",
        "stock": 15,
        "price": 299,
        "mrp": 299,
        "description": "Thick, fleshy green leaves grown in well-draining sandy soil.",
        "category": "Indoor Plants",
        "rating": 4.7,
        "care_tip": "Light: Bright sunny windowsill. Watering: Once a week, let soil dry fully. Pet safety: Mildly toxic to pets if ingested.",
        "image": "aloe_vera.jpg",
    },
    {
        "sku": "GR-P-004",
        "name": "Peace Lily",
        "botanical_name": "Spathiphyllum wallisii",
        "pot_size": "6-inch nursery pot",
        "stock": 3,
        "price": 449,
        "mrp": 550,
        "description": "Glossy dark green leaves with white spathe blooms in shade.",
        "category": "Indoor Plants",
        "rating": 4.6,
        "care_tip": "Light: Medium to low indirect light. Watering: Keep soil lightly moist, about twice a week. Pet safety: Toxic to cats and dogs.",
        "image": "peace_lily.jpg",
    },
    {
        "sku": "GR-C-001",
        "name": "Ceramic Planter",
        "botanical_name": "",
        "pot_size": "7 x 7 inch (with drainage hole)",
        "stock": 10,
        "price": 599,
        "mrp": 750,
        "description": "Matte off-white stoneware pot with a matching bottom tray.",
        "category": "Pots",
        "rating": 4.7,
        "care_tip": "",
        "image": "ceramic_planter.jpg",
    },
    {
        "sku": "GR-C-002",
        "name": "Terracotta Pot",
        "botanical_name": "",
        "pot_size": "8 x 8 inch",
        "stock": 4,
        "price": 220,
        "mrp": 220,
        "description": "Breathable baked clay pot suited for succulents and balcony herbs.",
        "category": "Pots",
        "rating": 4.5,
        "care_tip": "",
        "image": "terracotta_pot.jpg",
    },
    {
        "sku": "GR-T-001",
        "name": "Garden Tool Set",
        "botanical_name": "",
        "pot_size": "3-piece (trowel, fork, cultivator)",
        "stock": 9,
        "price": 649,
        "mrp": 799,
        "description": "Powder-coated steel hand tools with smooth wooden handles.",
        "category": "Tools",
        "rating": 4.6,
        "care_tip": "",
        "image": "garden_tool_set.jpg",
    },
    {
        "sku": "GR-T-002",
        "name": "Watering Can",
        "botanical_name": "",
        "pot_size": "1.5 Litre capacity",
        "stock": 14,
        "price": 349,
        "mrp": 399,
        "description": "Long-spout metal watering can for gentle, even watering.",
        "category": "Tools",
        "rating": 4.8,
        "care_tip": "",
        "image": "watering_can.jpg",
    },
]


def get_connection(db_path=None):
    path = Path(db_path) if db_path else DEFAULT_DB_PATH
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path=None):
    conn = get_connection(db_path)
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            mobile TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            botanical_name TEXT,
            pot_size TEXT NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0,
            price INTEGER NOT NULL,
            mrp INTEGER NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            rating REAL NOT NULL,
            care_tip TEXT,
            image TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS cart_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            UNIQUE(user_id, product_id),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_number TEXT NOT NULL UNIQUE,
            user_id INTEGER NOT NULL,
            full_name TEXT NOT NULL,
            address TEXT NOT NULL,
            pincode TEXT NOT NULL,
            subtotal INTEGER NOT NULL,
            delivery_charge INTEGER NOT NULL,
            total INTEGER NOT NULL,
            payment_method TEXT NOT NULL DEFAULT 'Cash on Delivery',
            expected_delivery TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            price INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
        """
    )

    # Seed products if table is empty
    cur.execute("SELECT COUNT(*) FROM products")
    if cur.fetchone()[0] == 0:
        for p in SEED_PRODUCTS:
            cur.execute(
                """
                INSERT INTO products
                (sku, name, botanical_name, pot_size, stock, price, mrp, description, category, rating, care_tip, image)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    p["sku"],
                    p["name"],
                    p["botanical_name"],
                    p["pot_size"],
                    p["stock"],
                    p["price"],
                    p["mrp"],
                    p["description"],
                    p["category"],
                    p["rating"],
                    p["care_tip"],
                    p["image"],
                ),
            )

    # Seed a default demo user for easy testing
    cur.execute("SELECT COUNT(*) FROM users WHERE email = ?", ("anita@greenroot.in",))
    if cur.fetchone()[0] == 0:
        cur.execute(
            """
            INSERT INTO users (name, email, mobile, password_hash)
            VALUES (?, ?, ?, ?)
            """,
            (
                "Anita Kulkarni",
                "anita@greenroot.in",
                "9822012345",
                generate_password_hash("plant123"),
            ),
        )

    conn.commit()
    conn.close()
