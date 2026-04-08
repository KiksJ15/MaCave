import sqlite3
import os
import threading
import time

_persistent_dir = '/data'
if os.path.isdir(_persistent_dir) and os.access(_persistent_dir, os.W_OK):
    _data_dir = _persistent_dir
else:
    _data_dir = os.path.join(os.path.dirname(__file__), 'data')
os.makedirs(_data_dir, exist_ok=True)
DB_PATH = os.path.join(_data_dir, 'macave.db')

_R2_DB_KEY = 'macave/db_backup/macave.db'
_db_dirty = False
_backup_lock = threading.Lock()


def _r2_available():
    try:
        from cloud_storage import is_cloud_enabled
        return is_cloud_enabled()
    except Exception:
        return False


def restore_db_from_r2():
    if not _r2_available():
        return False
    if os.path.exists(DB_PATH):
        return False
    try:
        from cloud_storage import _get_client, R2_BUCKET_NAME
        client = _get_client()
        if not client:
            return False
        response = client.get_object(Bucket=R2_BUCKET_NAME, Key=_R2_DB_KEY)
        db_bytes = response['Body'].read()
        if len(db_bytes) > 0:
            with open(DB_PATH, 'wb') as f:
                f.write(db_bytes)
            print(f"[DB] Restored from R2 ({len(db_bytes)} bytes)")
            return True
    except Exception as e:
        print(f"[DB] No R2 backup found: {e}")
    return False


def backup_db_to_r2():
    if not _r2_available():
        return False
    try:
        from cloud_storage import _get_client, R2_BUCKET_NAME
        client = _get_client()
        if not client:
            return False
        with open(DB_PATH, 'rb') as f:
            db_bytes = f.read()
        client.put_object(
            Bucket=R2_BUCKET_NAME, Key=_R2_DB_KEY,
            Body=db_bytes, ContentType='application/octet-stream'
        )
        print(f"[DB] Backed up to R2 ({len(db_bytes)} bytes)")
        return True
    except Exception as e:
        print(f"[DB] R2 backup error: {e}")
        return False


def mark_db_dirty():
    global _db_dirty
    _db_dirty = True


def _backup_worker():
    global _db_dirty
    while True:
        time.sleep(30)
        if _db_dirty:
            with _backup_lock:
                _db_dirty = False
                backup_db_to_r2()


def start_backup_thread():
    if _r2_available():
        t = threading.Thread(target=_backup_worker, daemon=True)
        t.start()
        print("[DB] R2 backup thread started (every 30s when modified)")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS wines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            producer TEXT,
            vintage INTEGER,
            color TEXT NOT NULL DEFAULT 'rouge',
            wine_type TEXT,
            appellation TEXT,
            region TEXT,
            sub_region TEXT,
            country TEXT DEFAULT 'France',
            grape_varieties TEXT,
            vivino_id TEXT,
            vivino_url TEXT,
            vivino_rating REAL,
            vivino_ratings_count INTEGER,
            vivino_price REAL,
            vivino_data TEXT,
            drink_from INTEGER,
            drink_until INTEGER,
            quantity INTEGER NOT NULL DEFAULT 1,
            cellar_location TEXT,
            purchase_price REAL,
            purchase_date DATE,
            purchase_place TEXT,
            photo_key TEXT,
            label_photo_key TEXT,
            food_pairings TEXT,
            personal_notes TEXT,
            personal_rating REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS wine_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            wine_id INTEGER NOT NULL REFERENCES wines(id) ON DELETE CASCADE,
            action TEXT NOT NULL,
            quantity_change INTEGER NOT NULL,
            tasting_notes TEXT,
            occasion TEXT,
            logged_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS regions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            display_name TEXT,
            country TEXT NOT NULL DEFAULT 'France',
            parent_region TEXT,
            latitude REAL,
            longitude REAL,
            zoom_level INTEGER DEFAULT 8,
            UNIQUE(name, country)
        );

        CREATE TABLE IF NOT EXISTS config (
            key TEXT PRIMARY KEY,
            value TEXT
        );

        CREATE TABLE IF NOT EXISTS rack_zones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            zone_type TEXT NOT NULL DEFAULT 'casier',
            rows INTEGER NOT NULL DEFAULT 6,
            cols INTEGER NOT NULL DEFAULT 10,
            sort_order INTEGER NOT NULL DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS rack_positions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            zone_id INTEGER NOT NULL REFERENCES rack_zones(id) ON DELETE CASCADE,
            wine_id INTEGER NOT NULL REFERENCES wines(id) ON DELETE CASCADE,
            row INTEGER NOT NULL,
            col INTEGER NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(zone_id, row, col)
        );

        CREATE INDEX IF NOT EXISTS idx_wines_color ON wines(color);
        CREATE INDEX IF NOT EXISTS idx_wines_region ON wines(region);
        CREATE INDEX IF NOT EXISTS idx_wines_country ON wines(country);
        CREATE INDEX IF NOT EXISTS idx_wines_appellation ON wines(appellation);
        CREATE INDEX IF NOT EXISTS idx_wines_vintage ON wines(vintage);
        CREATE INDEX IF NOT EXISTS idx_wines_drink_until ON wines(drink_until);
        CREATE INDEX IF NOT EXISTS idx_wine_log_wine ON wine_log(wine_id);
        CREATE INDEX IF NOT EXISTS idx_wine_log_action ON wine_log(action);
        CREATE INDEX IF NOT EXISTS idx_regions_country ON regions(country);
        CREATE INDEX IF NOT EXISTS idx_rack_pos ON rack_positions(zone_id, row, col);
    ''')
    conn.commit()
    conn.close()


def migrate_to_zones():
    """Migrate old single-grid rack_positions to multi-zone schema."""
    conn = get_db()
    columns = [row[1] for row in conn.execute("PRAGMA table_info(rack_positions)").fetchall()]
    if 'zone_id' in columns:
        conn.close()
        return

    print("[DB] Migrating rack_positions to multi-zone schema...")

    # Ensure rack_zones table exists
    conn.execute('''CREATE TABLE IF NOT EXISTS rack_zones (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        zone_type TEXT NOT NULL DEFAULT 'casier',
        rows INTEGER NOT NULL DEFAULT 6,
        cols INTEGER NOT NULL DEFAULT 10,
        sort_order INTEGER NOT NULL DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')

    # Read old dimensions from config
    rack_rows_row = conn.execute("SELECT value FROM config WHERE key='rack_rows'").fetchone()
    rack_cols_row = conn.execute("SELECT value FROM config WHERE key='rack_cols'").fetchone()
    old_rows = int(rack_rows_row['value']) if rack_rows_row and rack_rows_row['value'] else 6
    old_cols = int(rack_cols_row['value']) if rack_cols_row and rack_cols_row['value'] else 10

    # Create default zone
    conn.execute(
        "INSERT INTO rack_zones (name, zone_type, rows, cols, sort_order) VALUES (?,?,?,?,?)",
        ('Casier principal', 'casier', old_rows, old_cols, 0)
    )
    default_zone_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

    # Recreate rack_positions with zone_id
    conn.execute("PRAGMA foreign_keys = OFF")
    conn.execute(f'''CREATE TABLE rack_positions_new (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        zone_id INTEGER NOT NULL DEFAULT {default_zone_id} REFERENCES rack_zones(id) ON DELETE CASCADE,
        wine_id INTEGER NOT NULL REFERENCES wines(id) ON DELETE CASCADE,
        row INTEGER NOT NULL,
        col INTEGER NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(zone_id, row, col)
    )''')
    conn.execute(f'''INSERT INTO rack_positions_new (id, zone_id, wine_id, row, col, created_at)
        SELECT id, {default_zone_id}, wine_id, row, col, created_at FROM rack_positions''')
    conn.execute("DROP TABLE rack_positions")
    conn.execute("ALTER TABLE rack_positions_new RENAME TO rack_positions")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_rack_pos ON rack_positions(zone_id, row, col)")
    conn.execute("PRAGMA foreign_keys = ON")

    # Remove old config keys
    conn.execute("DELETE FROM config WHERE key IN ('rack_rows', 'rack_cols')")

    conn.commit()
    conn.close()
    print(f"[DB] Migration done. Default zone created (id={default_zone_id}, {old_rows}x{old_cols})")


def seed_regions():
    from wine_regions import ALL_REGIONS
    conn = get_db()
    existing = conn.execute("SELECT COUNT(*) FROM regions").fetchone()[0]
    if existing > 0:
        conn.close()
        return
    for r in ALL_REGIONS:
        conn.execute(
            "INSERT OR IGNORE INTO regions (name, display_name, country, parent_region, latitude, longitude, zoom_level) VALUES (?,?,?,?,?,?,?)",
            (r['name'], r.get('display_name', r['name']), r['country'],
             r.get('parent'), r['lat'], r['lng'], r.get('zoom', 8))
        )
    conn.commit()
    conn.close()
    print(f"[DB] Seeded {len(ALL_REGIONS)} wine regions")


if __name__ == '__main__':
    init_db()
    migrate_to_zones()
    seed_regions()
    print("Database initialized and seeded.")
