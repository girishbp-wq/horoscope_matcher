"""
Matrimonial Horoscope Matching Platform - Enhanced v2
Backend API Server with Photo Support, Manual Profile Entry & File Upload
"""

from flask import Flask, request, jsonify, send_file, send_file
from flask_cors import CORS
from datetime import datetime
import json
import sqlite3
import os
import base64
from werkzeug.utils import secure_filename
import zipfile
import shutil
from pathlib import Path
import traceback

from guna_engine import GunaMatchingEngine
import wa_import
from wa_import import extract_profiles_from_zip as _wa_extract

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

DATABASE = 'matrimonial.db'
UPLOAD_FOLDER = 'profile_photos'
TEMP_UPLOAD_FOLDER = 'temp_uploads'
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif', 'webp', 'zip'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
if not os.path.exists(TEMP_UPLOAD_FOLDER):
    os.makedirs(TEMP_UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def resolve_photo(profile_id, photo_filename):
    """A cropped face (profile_NN_face.jpg) wins over the raw biodata image."""
    folder = app.config['UPLOAD_FOLDER']
    face = os.path.join(folder, 'profile_%02d_face.jpg' % profile_id)
    if os.path.exists(face):
        return face
    if photo_filename:
        p = os.path.join(folder, photo_filename)
        if os.path.exists(p):
            return p
    return None


def photo_url_for(profile_id):
    return request.host_url.rstrip('/') + '/api/photo/%d/img' % profile_id


def has_photo(profile_id, photo_filename):
    return resolve_photo(profile_id, photo_filename) is not None


def encode_image_to_base64(filepath):
    try:
        with open(filepath, 'rb') as img_file:
            return base64.b64encode(img_file.read()).decode('utf-8')
    except:
        return None

def save_uploaded_photo(file, profile_id):
    if file and allowed_file(file.filename):
        filename = secure_filename(f"profile_{profile_id}_{datetime.now().timestamp()}.jpg")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        return filename
    return None

def is_duplicate_profile(name, dob):
    if not name or not dob:
        return False
    db = get_db()
    existing = db.execute(
        'SELECT id FROM profiles WHERE LOWER(name) = LOWER(?) AND dob = ?',
        (name.strip(), dob.strip())
    ).fetchone()
    db.close()
    return existing is not None

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    if os.path.exists(DATABASE):
        return
    db = get_db()
    schema_sql = '''
    CREATE TABLE IF NOT EXISTS profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        gender TEXT,
        dob TEXT,
        pob TEXT,
        tob TEXT,
        height TEXT,
        complexion TEXT,
        education TEXT,
        college TEXT,
        occupation TEXT,
        organization TEXT,
        income_lpa REAL,
        manglik TEXT,
        rashi TEXT,
        nakshatra TEXT,
        caste TEXT,
        sub_caste TEXT,
        gotra TEXT,
        religion TEXT,
        mother_tongue TEXT,
        marital_status TEXT,
        contact_no TEXT,
        father_name TEXT,
        mother_name TEXT,
        address TEXT,
        pin_code TEXT,
        source TEXT,
        photo_filename TEXT,
        extracted_at TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS matching_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        bride_id INTEGER NOT NULL,
        groom_id INTEGER NOT NULL,
        varna_guna INTEGER,
        vasya_guna INTEGER,
        yoni_guna INTEGER,
        total_guna INTEGER,
        compatibility_percentage REAL,
        calculated_at TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (bride_id) REFERENCES profiles(id),
        FOREIGN KEY (groom_id) REFERENCES profiles(id)
    );

    CREATE TABLE IF NOT EXISTS preferences (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        profile_id INTEGER NOT NULL,
        min_age INTEGER,
        max_age INTEGER,
        preferred_height TEXT,
        preferred_location TEXT,
        min_income_lpa REAL,
        preferred_caste TEXT,
        preferred_religion TEXT,
        additional_notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (profile_id) REFERENCES profiles(id)
    );
    '''
    db.executescript(schema_sql)
    db.commit()
    db.close()

# Ashtakoota engine now lives in guna_engine.py (all 27 nakshatras,
# real Yoni/Gana/Nadi/Bhakut/Tara/Graha-Maitri tables).
engine = GunaMatchingEngine()

# ==================== FILE UPLOAD & IMPORT ====================

@app.route('/api/import/whatsapp', methods=['POST'])
def import_whatsapp_export():
    """Upload and import WhatsApp export file"""
    
    print(f"[{datetime.now()}] WhatsApp import request received")
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided in request'}), 400
    
    file = request.files['file']
    print(f"File received: {file.filename}, Size: {len(file.read())} bytes")
    file.seek(0)  # Reset file pointer
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': f'Only ZIP files allowed. You sent: {file.filename}'}), 400
    
    try:
        print(f"[{datetime.now()}] Processing file: {file.filename}")
        
        # Save temp file
        temp_filename = secure_filename(f"temp_{datetime.now().timestamp()}.zip")
        temp_path = os.path.join(TEMP_UPLOAD_FOLDER, temp_filename)
        file.save(temp_path)
        print(f"File saved to: {temp_path}")
        
        # Extract profiles from ZIP
        profiles_data = extract_profiles_from_zip(temp_path)
        print(f"Extracted {len(profiles_data)} profiles from ZIP")
        
        # Load into database with duplicate detection
        result = load_profiles_to_db(profiles_data)
        print(f"Load result: {result}")

        # Explain an empty import instead of reporting a silent success.
        diag = getattr(wa_import, 'LAST_RUN', {}) or {}
        result['diagnostics'] = diag
        if result.get('loaded', 0) == 0 and diag.get('images'):
            if not diag.get('ocr_available'):
                result['message'] = (
                    "Found %d images but read 0 profiles: Tesseract OCR is not "
                    "working, so no biodata text could be extracted. Install "
                    "Tesseract (with the Telugu and Kannada language packs) or "
                    "send the export to Claude to process."
                    % diag['images'])
            elif not diag.get('biodatas'):
                result['message'] = (
                    "Found %d images but OCR produced too little readable text on "
                    "every one (languages installed: %s). Telugu and Kannada "
                    "biodatas usually need the 'tel' and 'kan' language packs."
                    % (diag['images'], diag.get('ocr_langs', 'eng')))
            elif result.get('duplicates_skipped'):
                result['message'] = (
                    "All %d profiles in this export are already in the database."
                    % result['duplicates_skipped'])
        
        # Cleanup
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return jsonify(result), 200
    
    except Exception as e:
        print(f"ERROR: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': f'Upload error: {str(e)}'}), 400

def extract_profiles_from_zip(zip_path):
    """Real extraction: OCR + dual-layout parsing + photo saving."""
    return _wa_extract(zip_path, photos_dir=app.config['UPLOAD_FOLDER'])


DB_FIELDS = ['name', 'gender', 'dob', 'pob', 'tob', 'height', 'complexion',
             'education', 'college', 'occupation', 'organization', 'income_lpa',
             'manglik', 'rashi', 'nakshatra', 'caste', 'sub_caste', 'gotra',
             'religion', 'mother_tongue', 'marital_status', 'contact_no',
             'father_name', 'mother_name', 'address', 'pin_code']


def _ensure_columns():
    db = get_db()
    have = {r[1] for r in db.execute("PRAGMA table_info(profiles)")}
    for col, decl in [('photo_filename', 'TEXT'), ('siblings', 'TEXT'),
                      ('needs_review', 'INTEGER'), ('notes', 'TEXT')]:
        if col not in have:
            db.execute("ALTER TABLE profiles ADD COLUMN %s %s" % (col, decl))
    db.commit()
    db.close()


def load_profiles_to_db(profiles_data):
    """Insert parsed profiles, skipping duplicates, keeping photo links."""
    _ensure_columns()
    db = get_db()
    loaded = duplicates = errors = review = 0

    cols = DB_FIELDS + ['siblings', 'source', 'photo_filename', 'needs_review',
                        'extracted_at']
    sql = "INSERT INTO profiles (%s) VALUES (%s)" % (
        ",".join(cols), ",".join("?" * len(cols)))

    for p in profiles_data:
        try:
            name = (p.get('name') or '').strip()
            dob = (p.get('dob') or '').strip()
            if name and dob:
                dup = db.execute(
                    'SELECT id FROM profiles WHERE LOWER(name)=LOWER(?) AND dob=?',
                    (name, dob)).fetchone()
                if dup:
                    duplicates += 1
                    continue

            row = [p.get(f) for f in DB_FIELDS]
            row += [p.get('siblings'),
                    p.get('_raw', '')[:4000],
                    p.get('_photo_file'),
                    1 if p.get('_needs_review') else 0,
                    datetime.now().isoformat()]
            db.execute(sql, row)
            loaded += 1
            if p.get('_needs_review'):
                review += 1
        except Exception as e:
            errors += 1
            print("Error loading profile: %s" % e)

    db.commit()
    db.close()

    msg = "Imported %d profiles" % loaded
    if duplicates:
        msg += " | skipped %d duplicates" % duplicates
    if review:
        msg += " | %d need review" % review
    if errors:
        msg += " | %d errors" % errors

    return {
        'success': True,
        'loaded': loaded,
        'duplicates_skipped': duplicates,
        'needs_review': review,
        'errors': errors,
        'total': loaded + duplicates + errors,
        'message': msg,
    }


# ==================== API ENDPOINTS ====================

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

@app.route('/api/profiles', methods=['GET'])
def get_profiles():
    gender = request.args.get('gender')
    min_income = request.args.get('min_income')
    db = get_db()
    query = 'SELECT * FROM profiles WHERE 1=1'
    params = []
    if gender:
        query += ' AND gender = ?'
        params.append(gender)
    try:
        mi = float(min_income) if min_income not in (None, '') else 0
    except (TypeError, ValueError):
        mi = 0
    if mi > 0:
        # keep profiles whose income is unknown - otherwise they vanish
        # silently, because NULL >= n is false in SQL
        query += ' AND (income_lpa >= ? OR income_lpa IS NULL)'
        params.append(mi)
    query += ' ORDER BY name LIMIT 500'
    profiles = db.execute(query, params).fetchall()
    db.close()
    
    profiles_list = []
    for p in profiles:
        prof_dict = dict(p)
        if prof_dict.get('photo_filename'):
            prof_dict['photo_url'] = _photo_url(prof_dict['id'])
        profiles_list.append(prof_dict)
    
    return jsonify({
        'total': len(profiles_list),
        'profiles': profiles_list
    })

@app.route('/api/profiles/<int:profile_id>', methods=['GET'])
def get_profile(profile_id):
    db = get_db()
    profile = db.execute('SELECT * FROM profiles WHERE id = ?', (profile_id,)).fetchone()
    db.close()
    if not profile:
        return jsonify({'error': 'Profile not found'}), 404
    prof_dict = dict(profile)
    if prof_dict.get('photo_filename'):
        prof_dict['photo_url'] = _photo_url(profile_id)
    return jsonify(prof_dict)

@app.route('/api/profiles', methods=['POST'])
def create_profile():
    """Create new profile with photo"""
    data = request.form
    
    if not data.get('name') or not data.get('gender'):
        return jsonify({'error': 'Name and gender are required'}), 400
    
    if is_duplicate_profile(data.get('name'), data.get('dob')):
        return jsonify({'error': 'This profile already exists'}), 409
    
    photo_filename = None
    if 'photo' in request.files:
        file = request.files['photo']
        if file and allowed_file(file.filename):
            temp_filename = secure_filename(f"temp_{datetime.now().timestamp()}.jpg")
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], temp_filename)
            file.save(filepath)
            photo_filename = temp_filename
    
    db = get_db()
    try:
        cursor = db.execute('''
            INSERT INTO profiles (
                name, gender, dob, pob, tob, height, complexion,
                education, college, occupation, organization, income_lpa,
                manglik, rashi, nakshatra, caste, sub_caste, gotra,
                religion, mother_tongue, marital_status, contact_no,
                father_name, mother_name, address, pin_code, source, photo_filename
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('name'), data.get('gender'), data.get('dob'),
            data.get('pob'), data.get('tob'), data.get('height'),
            data.get('complexion'), data.get('education'),
            data.get('college'), data.get('occupation'),
            data.get('organization'), data.get('income_lpa'),
            data.get('manglik'), data.get('rashi'),
            data.get('nakshatra'), data.get('caste'),
            data.get('sub_caste'), data.get('gotra'),
            data.get('religion'), data.get('mother_tongue'),
            data.get('marital_status'), data.get('contact_no'),
            data.get('father_name'), data.get('mother_name'),
            data.get('address'), data.get('pin_code'),
            'manual_entry', photo_filename
        ))
        profile_id = cursor.lastrowid
        db.commit()
        
        if photo_filename:
            old_path = os.path.join(app.config['UPLOAD_FOLDER'], photo_filename)
            new_filename = f"profile_{profile_id}.jpg"
            new_path = os.path.join(app.config['UPLOAD_FOLDER'], new_filename)
            os.rename(old_path, new_path)
            db.execute('UPDATE profiles SET photo_filename = ? WHERE id = ?', (new_filename, profile_id))
            db.commit()
        
        db.close()
        return jsonify({'success': True, 'profile_id': profile_id}), 201
    except Exception as e:
        db.close()
        return jsonify({'error': str(e)}), 400

@app.route('/api/profiles/<int:profile_id>', methods=['DELETE'])
def delete_profile(profile_id):
    """Delete profile and its photo"""
    db = get_db()
    profile = db.execute('SELECT photo_filename FROM profiles WHERE id = ?', (profile_id,)).fetchone()
    
    if not profile:
        db.close()
        return jsonify({'error': 'Profile not found'}), 404
    
    if profile['photo_filename']:
        photo_path = os.path.join(app.config['UPLOAD_FOLDER'], profile['photo_filename'])
        if os.path.exists(photo_path):
            os.remove(photo_path)
    
    db.execute('DELETE FROM profiles WHERE id = ?', (profile_id,))
    db.commit()
    db.close()
    return jsonify({'success': True}), 200

def _photo_url(profile_id):
    """Absolute URL to the raw image. The UI is served from port 8000 while
    this API runs on 5000, so a relative path would hit the wrong server."""
    return request.host_url.rstrip('/') + '/api/photo/%d/img' % profile_id


@app.route('/api/photo/<int:profile_id>/img', methods=['GET'])
def get_photo_image(profile_id):
    """Serve real image bytes so <img src=...> works (the JSON route cannot)."""
    db = get_db()
    row = db.execute('SELECT photo_filename FROM profiles WHERE id = ?',
                     (profile_id,)).fetchone()
    db.close()
    path = resolve_photo(profile_id, row['photo_filename'] if row else None)
    if not path:
        return jsonify({'error': 'No photo for this profile'}), 404
    resp = send_file(path, mimetype='image/jpeg')
    resp.headers['Access-Control-Allow-Origin'] = '*'
    resp.headers['Cache-Control'] = 'public, max-age=3600'
    return resp


@app.route('/api/photo/<int:profile_id>')
def get_photo(profile_id):
    """Get profile photo as base64"""
    db = get_db()
    profile = db.execute('SELECT photo_filename FROM profiles WHERE id = ?', (profile_id,)).fetchone()
    db.close()
    
    if not profile:
        return jsonify({'error': 'Photo not found'}), 404
    
    photo_path = resolve_photo(profile_id, profile['photo_filename'])
    if not photo_path:
        return jsonify({'error': 'Photo file not found'}), 404
    
    photo_base64 = encode_image_to_base64(photo_path)
    if not photo_base64:
        return jsonify({'error': 'Could not read photo'}), 500
    
    return jsonify({'photo': photo_base64, 'format': 'base64'})

@app.route('/api/match/<int:bride_id>/<int:groom_id>', methods=['GET'])
def calculate_match(bride_id, groom_id):
    db = get_db()
    bride = db.execute('SELECT * FROM profiles WHERE id = ?', (bride_id,)).fetchone()
    groom = db.execute('SELECT * FROM profiles WHERE id = ?', (groom_id,)).fetchone()
    db.close()
    
    if not bride or not groom:
        return jsonify({'error': 'One or both profiles not found'}), 404
    
    bride_dict = dict(bride)
    groom_dict = dict(groom)
    
    if bride_dict.get('photo_filename'):
        bride_dict['photo_url'] = _photo_url(bride_id)
    if groom_dict.get('photo_filename'):
        groom_dict['photo_url'] = _photo_url(groom_id)
    
    guna_milan = engine.calculate_guna_milan(bride_dict, groom_dict)
    dosha_report = engine.check_doshas(bride_dict, groom_dict)
    
    db = get_db()
    db.execute('''
        INSERT INTO matching_results (
            bride_id, groom_id, total_guna, compatibility_percentage, calculated_at
        ) VALUES (?, ?, ?, ?, ?)
    ''', (bride_id, groom_id, guna_milan['total_points'], guna_milan['percentage'], datetime.now().isoformat()))
    db.commit()
    db.close()
    
    return jsonify({
        'bride': {
            'id': bride_dict['id'],
            'name': bride_dict.get('name'),
            'rashi': bride_dict.get('rashi'),
            'nakshatra': bride_dict.get('nakshatra'),
            'manglik': bride_dict.get('manglik'),
            'photo_url': bride_dict.get('photo_url')
        },
        'groom': {
            'id': groom_dict['id'],
            'name': groom_dict.get('name'),
            'rashi': groom_dict.get('rashi'),
            'nakshatra': groom_dict.get('nakshatra'),
            'manglik': groom_dict.get('manglik'),
            'photo_url': groom_dict.get('photo_url')
        },
        'guna_milan': guna_milan,
        'doshas': dosha_report,
        'overall_compatibility': 'HIGH' if guna_milan['total_points'] >= 26 else 'MEDIUM' if guna_milan['total_points'] >= 18 else 'LOW',
        'calculated_at': datetime.now().isoformat()
    })

@app.route('/api/matches/<int:profile_id>', methods=['GET'])
def find_matches(profile_id):
    db = get_db()
    profile = db.execute('SELECT * FROM profiles WHERE id = ?', (profile_id,)).fetchone()
    
    if not profile:
        db.close()
        return jsonify({'error': 'Profile not found'}), 404
    
    profile_dict = dict(profile)
    opposite_gender = 'Female' if profile_dict.get('gender') == 'Male' else 'Male'
    candidates = db.execute('SELECT * FROM profiles WHERE gender = ? LIMIT 50', (opposite_gender,)).fetchall()
    db.close()
    
    matches = []
    for candidate in candidates:
        candidate_dict = dict(candidate)
        guna_milan = engine.calculate_guna_milan(
            profile_dict if profile_dict.get('gender') == 'Female' else candidate_dict,
            candidate_dict if candidate_dict.get('gender') == 'Male' else profile_dict
        )
        if guna_milan['total_points'] >= 12:
            if candidate_dict.get('photo_filename'):
                candidate_dict['photo_url'] = _photo_url(candidate_dict['id'])
            matches.append({
                'candidate': candidate_dict,
                'compatibility_score': guna_milan['percentage'],
                'total_points': guna_milan['total_points'],
                'interpretation': guna_milan['interpretation']
            })
    
    matches.sort(key=lambda x: x['compatibility_score'], reverse=True)
    
    return jsonify({
        'profile': profile_dict,
        'total_matches': len(matches),
        'matches': matches[:20]
    })

@app.route('/api/stats', methods=['GET'])
def get_statistics():
    db = get_db()
    total = db.execute('SELECT COUNT(*) FROM profiles').fetchone()[0]
    male = db.execute('SELECT COUNT(*) FROM profiles WHERE gender = "Male"').fetchone()[0]
    female = db.execute('SELECT COUNT(*) FROM profiles WHERE gender = "Female"').fetchone()[0]
    avg_income = db.execute('SELECT AVG(income_lpa) FROM profiles WHERE income_lpa IS NOT NULL').fetchone()[0]
    db.close()
    
    return jsonify({
        'total_profiles': total,
        'male_count': male,
        'female_count': female,
        'average_income_lpa': round(avg_income, 2) if avg_income else 0,
        'database_ready': total > 0
    })

if __name__ == '__main__':
    init_db()
    
    print("""
    ╔═══════════════════════════════════════════════════╗
    ║     MATRIMONIAL HOROSCOPE MATCHING PLATFORM       ║
    ║              Backend API Server v3                 ║
    ╚═══════════════════════════════════════════════════╝

    🚀 Starting API server...
    📍 Base URL: http://localhost:5000
    📁 Upload Folder: {}
    💾 Database: {}

    Available Endpoints:
    ✓ POST /api/import/whatsapp      - Import WhatsApp file
    ✓ GET  /api/profiles             - List profiles
    ✓ POST /api/profiles             - Create profile
    """.format(os.path.abspath(UPLOAD_FOLDER), os.path.abspath(DATABASE)))
    
    app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False)