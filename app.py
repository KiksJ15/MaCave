import os
import io
import json
import base64
import uuid
from datetime import date
from flask import (Flask, render_template, request, redirect, url_for,
                   flash, jsonify, send_file)
from database import (get_db, init_db, seed_regions, migrate_to_zones,
                      restore_db_from_r2, start_backup_thread, mark_db_dirty)
from cloud_storage import upload_bytes, download_bytes, get_url, is_cloud_enabled, delete_file

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), 'wine_photos')
os.makedirs(UPLOAD_DIR, exist_ok=True)


def get_drinking_status(drink_from, drink_until, current_year=None):
    if current_year is None:
        current_year = date.today().year
    if not drink_from and not drink_until:
        return 'unknown'
    if drink_from and current_year < drink_from:
        if drink_from - current_year <= 1:
            return 'approaching'
        return 'too_young'
    if drink_until and current_year > drink_until:
        return 'past_peak'
    if drink_from and drink_until:
        window = drink_until - drink_from
        if window > 0:
            progress = (current_year - drink_from) / window
            if progress > 0.8:
                return 'declining'
            elif progress > 0.3:
                return 'peak'
        return 'ready'
    return 'ready'


DRINKING_STATUS_LABELS = {
    'unknown': ('?', 'secondary'),
    'too_young': ('Trop jeune', 'info'),
    'approaching': ('Bientot pret', 'primary'),
    'ready': ('A boire', 'success'),
    'peak': ('Apogee', 'warning'),
    'declining': ('En declin', 'warning'),
    'past_peak': ('Depasse', 'danger'),
}

app.jinja_env.globals['get_drinking_status'] = get_drinking_status
app.jinja_env.globals['DRINKING_STATUS_LABELS'] = DRINKING_STATUS_LABELS
app.jinja_env.globals['get_url'] = get_url


COLOR_LABELS = {
    'rouge': 'Rouge',
    'blanc': 'Blanc',
    'rose': 'Rose',
    'effervescent': 'Effervescent',
    'moelleux': 'Moelleux/Liquoreux',
}
app.jinja_env.globals['COLOR_LABELS'] = COLOR_LABELS


# ─── Dashboard ──────────────────────────────────────────────

@app.route('/')
def dashboard():
    conn = get_db()
    current_year = date.today().year

    total_bottles = conn.execute("SELECT COALESCE(SUM(quantity),0) FROM wines").fetchone()[0]
    total_wines = conn.execute("SELECT COUNT(*) FROM wines").fetchone()[0]
    avg_rating = conn.execute("SELECT COALESCE(AVG(vivino_rating),0) FROM wines WHERE vivino_rating>0").fetchone()[0]
    total_value = conn.execute("SELECT COALESCE(SUM(purchase_price * quantity),0) FROM wines").fetchone()[0]

    color_stats = conn.execute("""
        SELECT color, SUM(quantity) as count FROM wines
        GROUP BY color ORDER BY count DESC
    """).fetchall()

    region_stats = conn.execute("""
        SELECT region, SUM(quantity) as count FROM wines
        WHERE region IS NOT NULL AND region != ''
        GROUP BY region ORDER BY count DESC LIMIT 10
    """).fetchall()

    ready_wines = conn.execute("""
        SELECT * FROM wines
        WHERE quantity > 0
          AND drink_from IS NOT NULL AND drink_from <= ?
          AND (drink_until IS NULL OR drink_until >= ?)
        ORDER BY drink_until ASC LIMIT 10
    """, (current_year, current_year)).fetchall()

    past_peak = conn.execute("""
        SELECT * FROM wines
        WHERE quantity > 0 AND drink_until IS NOT NULL AND drink_until < ?
        ORDER BY drink_until ASC LIMIT 5
    """, (current_year,)).fetchall()

    recent = conn.execute("SELECT * FROM wines ORDER BY created_at DESC LIMIT 5").fetchall()

    conn.close()
    return render_template('dashboard.html',
        total_bottles=total_bottles, total_wines=total_wines,
        avg_rating=round(avg_rating, 1), total_value=round(total_value, 2),
        color_stats=color_stats, region_stats=region_stats,
        ready_wines=ready_wines, past_peak=past_peak, recent=recent,
        current_year=current_year)


# ─── Add Wine ───────────────────────────────────────────────

@app.route('/add', methods=['GET', 'POST'])
def add_wine():
    if request.method == 'POST':
        conn = get_db()
        data = {
            'name': request.form.get('name', '').strip(),
            'producer': request.form.get('producer', '').strip(),
            'vintage': request.form.get('vintage', type=int),
            'color': request.form.get('color', 'rouge'),
            'wine_type': request.form.get('wine_type', '').strip(),
            'appellation': request.form.get('appellation', '').strip(),
            'region': request.form.get('region', '').strip(),
            'sub_region': request.form.get('sub_region', '').strip(),
            'country': request.form.get('country', 'France').strip(),
            'grape_varieties': json.dumps([g for g in request.form.getlist('grapes') if g.strip()]),
            'vivino_id': request.form.get('vivino_id', '').strip(),
            'vivino_url': request.form.get('vivino_url', '').strip(),
            'vivino_rating': request.form.get('vivino_rating', type=float),
            'vivino_ratings_count': request.form.get('vivino_ratings_count', type=int),
            'vivino_price': request.form.get('vivino_price', type=float),
            'vivino_data': request.form.get('vivino_data', ''),
            'drink_from': request.form.get('drink_from', type=int),
            'drink_until': request.form.get('drink_until', type=int),
            'quantity': request.form.get('quantity', 1, type=int),
            'cellar_location': request.form.get('cellar_location', '').strip(),
            'purchase_price': request.form.get('purchase_price', type=float),
            'purchase_date': request.form.get('purchase_date', '').strip(),
            'purchase_place': request.form.get('purchase_place', '').strip(),
            'food_pairings': json.dumps([p for p in request.form.getlist('pairings') if p.strip()]),
            'personal_notes': request.form.get('personal_notes', '').strip(),
            'personal_rating': request.form.get('personal_rating', type=float),
        }

        # Handle photo
        photo_b64 = request.form.get('photo_data', '')
        if photo_b64:
            if ',' in photo_b64:
                photo_b64 = photo_b64.split(',', 1)[1]
            photo_bytes = base64.b64decode(photo_b64)
            key = f'macave/photos/{uuid.uuid4().hex}.jpg'
            data['photo_key'] = upload_bytes(photo_bytes, key, 'image/jpeg')

        label_b64 = request.form.get('label_photo_data', '')
        if label_b64:
            if ',' in label_b64:
                label_b64 = label_b64.split(',', 1)[1]
            label_bytes = base64.b64decode(label_b64)
            key = f'macave/labels/{uuid.uuid4().hex}.jpg'
            data['label_photo_key'] = upload_bytes(label_bytes, key, 'image/jpeg')

        # Also handle file upload
        photo_file = request.files.get('photo_file')
        if photo_file and photo_file.filename:
            photo_bytes = photo_file.read()
            key = f'macave/photos/{uuid.uuid4().hex}.jpg'
            data['photo_key'] = upload_bytes(photo_bytes, key, 'image/jpeg')

        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        conn.execute(f"INSERT INTO wines ({columns}) VALUES ({placeholders})",
                     list(data.values()))
        wine_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.execute("INSERT INTO wine_log (wine_id, action, quantity_change) VALUES (?, 'added', ?)",
                     (wine_id, data['quantity']))
        conn.commit()
        conn.close()
        mark_db_dirty()
        flash(f"'{data['name']}' ajoute a la cave !", "success")
        return redirect(url_for('wine_detail', wine_id=wine_id))

    from wine_regions import get_all_regions
    return render_template('add_wine.html', regions=get_all_regions())


# ─── Cellar ─────────────────────────────────────────────────

@app.route('/cellar')
def cellar():
    conn = get_db()
    color = request.args.get('color', '')
    region = request.args.get('region', '')
    appellation = request.args.get('appellation', '')
    vintage_from = request.args.get('vintage_from', type=int)
    vintage_to = request.args.get('vintage_to', type=int)
    search_q = request.args.get('q', '')
    sort = request.args.get('sort', 'name')
    only_in_stock = request.args.get('in_stock', '1')
    status_filter = request.args.get('status', '')

    query = "SELECT * FROM wines WHERE 1=1"
    params = []

    if only_in_stock == '1':
        query += " AND quantity > 0"
    if color:
        query += " AND color = ?"
        params.append(color)
    if region:
        query += " AND (region = ? OR sub_region = ?)"
        params.extend([region, region])
    if appellation:
        query += " AND appellation LIKE ?"
        params.append(f'%{appellation}%')
    if vintage_from:
        query += " AND vintage >= ?"
        params.append(vintage_from)
    if vintage_to:
        query += " AND vintage <= ?"
        params.append(vintage_to)
    if search_q:
        query += " AND (name LIKE ? OR producer LIKE ? OR appellation LIKE ?)"
        params.extend([f'%{search_q}%'] * 3)

    sort_map = {
        'name': 'name ASC',
        'vintage': 'vintage DESC',
        'rating': 'vivino_rating DESC',
        'drink_until': 'drink_until ASC',
        'recent': 'created_at DESC',
        'price': 'purchase_price DESC',
    }
    query += f" ORDER BY {sort_map.get(sort, 'name ASC')}"

    wines = conn.execute(query, params).fetchall()

    # Filter by drinking status client-side info
    current_year = date.today().year

    colors = conn.execute("SELECT DISTINCT color FROM wines ORDER BY color").fetchall()
    regions = conn.execute("SELECT DISTINCT region FROM wines WHERE region IS NOT NULL AND region != '' ORDER BY region").fetchall()

    conn.close()
    return render_template('cellar.html', wines=wines, colors=colors, regions=regions,
                           current_year=current_year,
                           filters={'color': color, 'region': region, 'appellation': appellation,
                                    'vintage_from': vintage_from, 'vintage_to': vintage_to,
                                    'q': search_q, 'sort': sort, 'in_stock': only_in_stock,
                                    'status': status_filter})


# ─── Wine Detail ────────────────────────────────────────────

@app.route('/wine/<int:wine_id>')
def wine_detail(wine_id):
    conn = get_db()
    wine = conn.execute("SELECT * FROM wines WHERE id = ?", (wine_id,)).fetchone()
    if not wine:
        flash("Vin non trouve.", "danger")
        conn.close()
        return redirect(url_for('cellar'))
    logs = conn.execute("SELECT * FROM wine_log WHERE wine_id = ? ORDER BY logged_at DESC", (wine_id,)).fetchall()

    same_producer = []
    if wine['producer'] and wine['producer'].strip():
        same_producer = conn.execute("""
            SELECT id, name, vintage, color, quantity, vivino_rating, photo_key, appellation
            FROM wines WHERE producer = ? AND id != ? AND quantity > 0
            ORDER BY vintage DESC
        """, (wine['producer'], wine_id)).fetchall()

    conn.close()
    current_year = date.today().year
    return render_template('wine_detail.html', wine=wine, logs=logs,
                           same_producer=same_producer, current_year=current_year)


# ─── Edit Wine ──────────────────────────────────────────────

@app.route('/wine/<int:wine_id>/edit', methods=['POST'])
def edit_wine(wine_id):
    conn = get_db()
    wine = conn.execute("SELECT * FROM wines WHERE id = ?", (wine_id,)).fetchone()
    if not wine:
        conn.close()
        flash("Vin non trouve.", "danger")
        return redirect(url_for('cellar'))

    fields = ['name', 'producer', 'color', 'wine_type', 'appellation', 'region',
              'sub_region', 'country', 'cellar_location', 'purchase_place', 'personal_notes',
              'vivino_url']
    int_fields = ['vintage', 'drink_from', 'drink_until', 'quantity', 'vivino_ratings_count']
    float_fields = ['vivino_rating', 'purchase_price', 'personal_rating', 'vivino_price']

    updates = []
    params = []
    for f in fields:
        val = request.form.get(f)
        if val is not None:
            updates.append(f"{f} = ?")
            params.append(val.strip())
    for f in int_fields:
        val = request.form.get(f)
        if val is not None and val.strip():
            updates.append(f"{f} = ?")
            params.append(int(val))
    for f in float_fields:
        val = request.form.get(f)
        if val is not None and val.strip():
            updates.append(f"{f} = ?")
            params.append(float(val))

    purchase_date = request.form.get('purchase_date')
    if purchase_date is not None:
        updates.append("purchase_date = ?")
        params.append(purchase_date.strip())

    grapes = request.form.getlist('grapes')
    if grapes:
        updates.append("grape_varieties = ?")
        params.append(json.dumps([g for g in grapes if g.strip()]))

    pairings = request.form.getlist('pairings')
    if pairings:
        updates.append("food_pairings = ?")
        params.append(json.dumps([p for p in pairings if p.strip()]))

    # Handle new photo
    photo_b64 = request.form.get('photo_data', '')
    if photo_b64:
        if ',' in photo_b64:
            photo_b64 = photo_b64.split(',', 1)[1]
        photo_bytes = base64.b64decode(photo_b64)
        key = f'macave/photos/{uuid.uuid4().hex}.jpg'
        photo_key = upload_bytes(photo_bytes, key, 'image/jpeg')
        updates.append("photo_key = ?")
        params.append(photo_key)
        if wine['photo_key']:
            delete_file(wine['photo_key'])

    photo_file = request.files.get('photo_file')
    if photo_file and photo_file.filename:
        photo_bytes = photo_file.read()
        key = f'macave/photos/{uuid.uuid4().hex}.jpg'
        photo_key = upload_bytes(photo_bytes, key, 'image/jpeg')
        updates.append("photo_key = ?")
        params.append(photo_key)
        if wine['photo_key']:
            delete_file(wine['photo_key'])

    if updates:
        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.append(wine_id)
        conn.execute(f"UPDATE wines SET {', '.join(updates)} WHERE id = ?", params)
        conn.commit()
        mark_db_dirty()
        flash("Vin mis a jour.", "success")

    conn.close()
    return redirect(url_for('wine_detail', wine_id=wine_id))


# ─── Delete Wine ────────────────────────────────────────────

@app.route('/wine/<int:wine_id>/delete', methods=['POST'])
def delete_wine(wine_id):
    conn = get_db()
    wine = conn.execute("SELECT * FROM wines WHERE id = ?", (wine_id,)).fetchone()
    if wine:
        if wine['photo_key']:
            delete_file(wine['photo_key'])
        if wine['label_photo_key']:
            delete_file(wine['label_photo_key'])
        conn.execute("DELETE FROM wines WHERE id = ?", (wine_id,))
        conn.commit()
        mark_db_dirty()
        flash("Vin supprime.", "success")
    conn.close()
    return redirect(url_for('cellar'))


# ─── Quantity Adjust ────────────────────────────────────────

@app.route('/api/wine/<int:wine_id>/quantity', methods=['POST'])
def api_adjust_quantity(wine_id):
    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({'error': 'No data'}), 400
    change = data.get('change', 0)
    action = data.get('action', 'consumed')
    notes = data.get('notes', '')
    occasion = data.get('occasion', '')

    conn = get_db()
    wine = conn.execute("SELECT quantity FROM wines WHERE id=?", (wine_id,)).fetchone()
    if not wine:
        conn.close()
        return jsonify({'error': 'Not found'}), 404

    new_qty = max(0, wine['quantity'] + change)
    conn.execute("UPDATE wines SET quantity=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                 (new_qty, wine_id))
    conn.execute("INSERT INTO wine_log (wine_id, action, quantity_change, tasting_notes, occasion) VALUES (?,?,?,?,?)",
                 (wine_id, action, change, notes, occasion))

    # Remove excess rack positions if quantity decreased
    placed = conn.execute("SELECT COUNT(*) as c FROM rack_positions WHERE wine_id=?", (wine_id,)).fetchone()['c']
    if placed > new_qty:
        excess = conn.execute(
            "SELECT id FROM rack_positions WHERE wine_id=? ORDER BY created_at DESC LIMIT ?",
            (wine_id, placed - new_qty)
        ).fetchall()
        for e in excess:
            conn.execute("DELETE FROM rack_positions WHERE id=?", (e['id'],))

    conn.commit()
    conn.close()
    mark_db_dirty()
    return jsonify({'quantity': new_qty})


# ─── Rack (Casier visuel multi-zones) ─────────────────────

ZONE_ICONS = {
    'casier': 'bi-grid-3x3',
    'frigo': 'bi-thermometer-snow',
    'etagere': 'bi-bookshelf',
    'autre': 'bi-box',
}
app.jinja_env.globals['ZONE_ICONS'] = ZONE_ICONS

ZONE_TYPE_LABELS = {
    'casier': 'Casier',
    'frigo': 'Frigo',
    'etagere': 'Etagere',
    'autre': 'Autre',
}
app.jinja_env.globals['ZONE_TYPE_LABELS'] = ZONE_TYPE_LABELS


@app.route('/rack')
def rack():
    conn = get_db()

    zones = conn.execute("SELECT * FROM rack_zones ORDER BY sort_order, id").fetchall()
    if not zones:
        conn.execute(
            "INSERT INTO rack_zones (name, zone_type, rows, cols, sort_order) VALUES (?,?,?,?,?)",
            ('Casier principal', 'casier', 6, 10, 0))
        conn.commit()
        zones = conn.execute("SELECT * FROM rack_zones ORDER BY sort_order, id").fetchall()

    positions = conn.execute("""
        SELECT rp.zone_id, rp.row, rp.col, rp.wine_id,
               w.name, w.color, w.vintage, w.producer, w.vivino_rating, w.quantity
        FROM rack_positions rp
        JOIN wines w ON rp.wine_id = w.id
    """).fetchall()

    unplaced = conn.execute("""
        SELECT w.id, w.name, w.color, w.vintage, w.producer, w.quantity,
               COALESCE(rp.placed, 0) as placed
        FROM wines w
        LEFT JOIN (SELECT wine_id, COUNT(*) as placed FROM rack_positions GROUP BY wine_id) rp
            ON w.id = rp.wine_id
        WHERE w.quantity > 0 AND (rp.placed IS NULL OR rp.placed < w.quantity)
        ORDER BY w.color, w.name
    """).fetchall()

    conn.close()

    zone_grids = {}
    for z in zones:
        zone_grids[z['id']] = {}
    for p in positions:
        zid = p['zone_id']
        if zid in zone_grids:
            zone_grids[zid][f"{p['row']},{p['col']}"] = {
                'wine_id': p['wine_id'], 'name': p['name'], 'color': p['color'],
                'vintage': p['vintage'], 'producer': p['producer'],
                'vivino_rating': p['vivino_rating'], 'quantity': p['quantity'],
            }

    return render_template('rack.html', zones=zones, zone_grids=zone_grids,
                           unplaced=unplaced)


# ─── Zone CRUD ─────────────────────────────────────────────

@app.route('/api/zones', methods=['POST'])
def api_zone_create():
    data = request.get_json(force=True)
    name = data.get('name', 'Nouvelle zone').strip()
    zone_type = data.get('zone_type', 'casier')
    rows = max(1, min(20, data.get('rows', 6)))
    cols = max(1, min(20, data.get('cols', 10)))
    conn = get_db()
    max_order = conn.execute("SELECT COALESCE(MAX(sort_order),0) FROM rack_zones").fetchone()[0]
    conn.execute(
        "INSERT INTO rack_zones (name, zone_type, rows, cols, sort_order) VALUES (?,?,?,?,?)",
        (name, zone_type, rows, cols, max_order + 1))
    zone_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.commit()
    conn.close()
    mark_db_dirty()
    return jsonify({'ok': True, 'id': zone_id})


@app.route('/api/zones/<int:zone_id>', methods=['PUT'])
def api_zone_update(zone_id):
    data = request.get_json(force=True)
    conn = get_db()
    zone = conn.execute("SELECT * FROM rack_zones WHERE id=?", (zone_id,)).fetchone()
    if not zone:
        conn.close()
        return jsonify({'error': 'Zone non trouvee'}), 404
    name = data.get('name', zone['name']).strip()
    zone_type = data.get('zone_type', zone['zone_type'])
    rows = max(1, min(20, data.get('rows', zone['rows'])))
    cols = max(1, min(20, data.get('cols', zone['cols'])))
    conn.execute("UPDATE rack_zones SET name=?, zone_type=?, rows=?, cols=? WHERE id=?",
                 (name, zone_type, rows, cols, zone_id))
    # Remove positions out of new bounds
    conn.execute("DELETE FROM rack_positions WHERE zone_id=? AND (row>=? OR col>=?)",
                 (zone_id, rows, cols))
    conn.commit()
    conn.close()
    mark_db_dirty()
    return jsonify({'ok': True})


@app.route('/api/zones/<int:zone_id>', methods=['DELETE'])
def api_zone_delete(zone_id):
    conn = get_db()
    conn.execute("DELETE FROM rack_zones WHERE id=?", (zone_id,))
    conn.commit()
    conn.close()
    mark_db_dirty()
    return jsonify({'ok': True})


# ─── Rack API (with zone_id) ──────────────────────────────

@app.route('/api/rack/place', methods=['POST'])
def api_rack_place():
    data = request.get_json(force=True)
    wine_id = data.get('wine_id')
    zone_id = data.get('zone_id')
    row = data.get('row')
    col = data.get('col')
    conn = get_db()
    existing = conn.execute(
        "SELECT id FROM rack_positions WHERE zone_id=? AND row=? AND col=?",
        (zone_id, row, col)).fetchone()
    if existing:
        conn.close()
        return jsonify({'error': 'Slot occupe'}), 409
    wine = conn.execute("SELECT quantity FROM wines WHERE id=?", (wine_id,)).fetchone()
    if not wine:
        conn.close()
        return jsonify({'error': 'Vin non trouve'}), 404
    placed = conn.execute("SELECT COUNT(*) as c FROM rack_positions WHERE wine_id=?", (wine_id,)).fetchone()['c']
    if placed >= wine['quantity']:
        conn.close()
        return jsonify({'error': 'Toutes les bouteilles sont deja placees'}), 400
    conn.execute("INSERT INTO rack_positions (zone_id, wine_id, row, col) VALUES (?,?,?,?)",
                 (zone_id, wine_id, row, col))
    conn.commit()
    conn.close()
    mark_db_dirty()
    return jsonify({'ok': True})


@app.route('/api/rack/remove', methods=['POST'])
def api_rack_remove():
    data = request.get_json(force=True)
    zone_id = data.get('zone_id')
    row, col = data.get('row'), data.get('col')
    conn = get_db()
    conn.execute("DELETE FROM rack_positions WHERE zone_id=? AND row=? AND col=?",
                 (zone_id, row, col))
    conn.commit()
    conn.close()
    mark_db_dirty()
    return jsonify({'ok': True})


@app.route('/api/rack/move', methods=['POST'])
def api_rack_move():
    data = request.get_json(force=True)
    zone_id = data.get('zone_id')
    from_row, from_col = data['from_row'], data['from_col']
    to_row, to_col = data['to_row'], data['to_col']
    conn = get_db()
    if conn.execute("SELECT id FROM rack_positions WHERE zone_id=? AND row=? AND col=?",
                    (zone_id, to_row, to_col)).fetchone():
        conn.close()
        return jsonify({'error': 'Destination occupee'}), 409
    conn.execute("UPDATE rack_positions SET row=?, col=? WHERE zone_id=? AND row=? AND col=?",
                 (to_row, to_col, zone_id, from_row, from_col))
    conn.commit()
    conn.close()
    mark_db_dirty()
    return jsonify({'ok': True})


@app.route('/api/rack/unplaced')
def api_rack_unplaced():
    conn = get_db()
    wines = conn.execute("""
        SELECT w.id, w.name, w.color, w.vintage, w.producer, w.quantity,
               COALESCE(rp.placed, 0) as placed
        FROM wines w
        LEFT JOIN (SELECT wine_id, COUNT(*) as placed FROM rack_positions GROUP BY wine_id) rp
            ON w.id = rp.wine_id
        WHERE w.quantity > 0 AND (rp.placed IS NULL OR rp.placed < w.quantity)
        ORDER BY w.color, w.name
    """).fetchall()
    conn.close()
    return jsonify([dict(w) for w in wines])


# ─── Map ────────────────────────────────────────────────────

@app.route('/map')
def wine_map():
    conn = get_db()
    region_wines = conn.execute("""
        SELECT region, country, SUM(quantity) as bottle_count,
               COUNT(*) as wine_count,
               AVG(vivino_rating) as avg_rating
        FROM wines
        WHERE region IS NOT NULL AND region != '' AND quantity > 0
        GROUP BY region, country
    """).fetchall()
    conn.close()

    from wine_regions import find_region
    markers = []
    for rw in region_wines:
        region_data = find_region(rw['region'], rw['country'])
        if region_data:
            markers.append({
                'name': rw['region'],
                'country': rw['country'],
                'lat': region_data['lat'],
                'lng': region_data['lng'],
                'bottles': rw['bottle_count'],
                'wines': rw['wine_count'],
                'avg_rating': round(rw['avg_rating'], 1) if rw['avg_rating'] else None,
            })

    return render_template('map.html', markers=json.dumps(markers))


# ─── Timeline ───────────────────────────────────────────────

@app.route('/timeline')
def timeline():
    conn = get_db()
    current_year = date.today().year
    rows = conn.execute("""
        SELECT id, name, vintage, color, region, drink_from, drink_until, quantity, vivino_rating
        FROM wines
        WHERE quantity > 0 AND (drink_from IS NOT NULL OR drink_until IS NOT NULL)
        ORDER BY drink_until ASC, drink_from ASC
    """).fetchall()
    conn.close()
    wines = [dict(r) for r in rows]
    return render_template('timeline.html', wines=wines, current_year=current_year)


# ─── Settings ───────────────────────────────────────────────

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    conn = get_db()
    if request.method == 'POST':
        for key in ['cellar_name', 'owner_name', 'default_country']:
            val = request.form.get(key, '')
            conn.execute("INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)", (key, val))
        conn.commit()
        mark_db_dirty()
        flash("Parametres sauvegardes.", "success")

    config = {row['key']: row['value'] for row in conn.execute("SELECT * FROM config").fetchall()}
    conn.close()
    from database import DB_PATH
    return render_template('settings.html', config=config, db_path=DB_PATH,
                           is_cloud=is_cloud_enabled())


# ─── API: OCR ───────────────────────────────────────────────

@app.route('/api/ocr', methods=['POST'])
def api_ocr():
    data = request.get_json(force=True, silent=True)
    if not data or 'image' not in data:
        return jsonify({'error': 'No image provided'}), 400
    img_b64 = data['image']
    if ',' in img_b64:
        img_b64 = img_b64.split(',', 1)[1]
    image_bytes = base64.b64decode(img_b64)

    try:
        from ocr_engine import extract_text_from_image, extract_wine_info
        text = extract_text_from_image(image_bytes)
        info = extract_wine_info(text)
        return jsonify({'raw_text': text, 'info': info})
    except Exception as e:
        return jsonify({'error': str(e), 'raw_text': '', 'info': {}}), 500


# ─── API: Vivino Search ────────────────────────────────────

@app.route('/api/vivino/search')
def api_vivino_search():
    query = request.args.get('q', '')
    if not query or len(query) < 2:
        return jsonify({'results': []})
    try:
        from vivino_client import search_wines
        results = search_wines(query)
        return jsonify({'results': results})
    except Exception as e:
        return jsonify({'results': [], 'error': str(e)})


@app.route('/api/vivino/details/<vivino_id>')
def api_vivino_details(vivino_id):
    try:
        from vivino_client import get_wine_details
        details = get_wine_details(vivino_id)
        if not details:
            return jsonify({'error': 'Wine not found'}), 404
        return jsonify(details)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ─── API: Regions Autocomplete ──────────────────────────────

@app.route('/api/regions')
def api_regions():
    q = request.args.get('q', '')
    from wine_regions import get_region_suggestions
    results = get_region_suggestions(q) if len(q) >= 2 else []
    return jsonify({'regions': results})


# ─── API: Export ────────────────────────────────────────────

@app.route('/api/export')
def api_export():
    conn = get_db()
    wines = conn.execute("SELECT * FROM wines").fetchall()
    conn.close()
    data = [dict(w) for w in wines]
    return jsonify(data)


# ─── Serve Wine Images ──────────────────────────────────────

@app.route('/wine_image/<path:key>')
def wine_image(key):
    data = download_bytes(f'r2://{key}')
    if data:
        return send_file(io.BytesIO(data), mimetype='image/jpeg')
    data = download_bytes(key)
    if data:
        return send_file(io.BytesIO(data), mimetype='image/jpeg')
    return '', 404


# ─── Error Handlers ─────────────────────────────────────────

@app.errorhandler(413)
def too_large(e):
    flash("Fichier trop volumineux (max 50 Mo).", "danger")
    return redirect(request.referrer or url_for('dashboard'))


# ─── Startup ────────────────────────────────────────────────

if __name__ == '__main__':
    restore_db_from_r2()
    init_db()
    migrate_to_zones()
    seed_regions()
    start_backup_thread()
    port = int(os.environ.get('PORT', 5000))

    if is_cloud_enabled():
        print(" * Stockage cloud R2 actif (macave/)")
    else:
        print(" * Stockage local (R2 non configure)")

    is_hf = os.environ.get('SPACE_ID') or os.environ.get('HF_SPACE')
    if is_hf:
        print(" * Mode HF Spaces detecte")
        app.run(debug=False, host='0.0.0.0', port=port)
    else:
        app.run(debug=True, host='0.0.0.0', port=port)
