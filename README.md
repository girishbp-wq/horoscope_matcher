# Matrimonial Horoscope Matching Platform

A comprehensive full-stack matrimonial matching service with Vedic astrology integration, Guna Milan calculations, and Dosha analysis.

## 🎯 Features

### Data Processing
- ✅ **WhatsApp Export Parser** - Extract profiles from WhatsApp chat exports
- ✅ **OCR Text Extraction** - Convert profile images to structured data
- ✅ **PDF Horoscope Parsing** - Extract astrological details from PDF documents
- ✅ **Intelligent Profile Mapping** - Normalize and structure extracted data

### Horoscope Matching
- ✅ **Guna Milan Calculator** (36-point system)
  - Varna Guna (1 point)
  - Vasya Guna (2 points)
  - Tara Guna (3 points)
  - Yoni Guna (4 points)
  - Graha Maitri (5 points)
  - Gana Guna (6 points)
  - Bhakut Guna (7 points)
  - Nadi Guna (8 points)

- ✅ **Dosha Analysis**
  - Manglik Dosha detection
  - Nadi Dosha assessment
  - Bhakut Dosha check
  - Severity levels and remedies

- ✅ **Compatibility Scoring**
  - Overall compatibility percentage
  - Detailed guna breakdowns
  - Interpretation guidance

### User Interface
- ✅ **Profile Browser** - Browse all registered profiles with filters
- ✅ **Horoscope Matcher** - Calculate compatibility between two profiles
- ✅ **Match Finder** - Find compatible matches for a selected profile
- ✅ **Statistics Dashboard** - View database metrics

## 📋 Project Structure

```
├── matrimony_extractor.py      # WhatsApp export parser & OCR
├── matrimony_db_builder.py     # Database builder & schema
├── app.py                       # Flask backend API server
├── matrimony_ui.html           # Frontend web interface
├── matrimonial_database.json   # Extracted profiles (JSON)
├── matrimonial_schema.sql      # Database schema
├── matrimonial.db              # SQLite database
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Extract Profiles from WhatsApp Export

Place your WhatsApp export files (ZIP with images and chat text) in the source directory:

```bash
python matrimony_extractor.py
# Generates: extracted_profiles.json
```

### 3. Build Database

```bash
python matrimony_db_builder.py
# Generates: matrimonial_database.json, matrimonial_schema.sql
```

### 4. Start Backend API

```bash
python app.py
# Server runs on http://localhost:5000
```

### 5. Open Web Interface

Open `matrimony_ui.html` in a web browser or serve it via HTTP:

```bash
# Using Python's built-in server
python -m http.server 8000

# Then visit: http://localhost:8000/matrimony_ui.html
```

## 📊 API Endpoints

### Health Check
```
GET /api/health
```
Response: `{ "status": "healthy", "timestamp": "2026-08-24T..." }`

### List Profiles
```
GET /api/profiles?gender=Male&min_income=10&location=Hyderabad
```
Query Parameters:
- `gender` - Filter by Male/Female
- `min_income` - Minimum annual income in LPA
- `location` - City/location filter

Response:
```json
{
  "total": 15,
  "profiles": [
    {
      "id": 1,
      "name": "Kotha Bhaskara Rao",
      "gender": "Male",
      "dob": "04-01-1992",
      "height": "5 feet 7 inches",
      "income_lpa": 10.0,
      "rashi": "Sagittarius",
      "nakshatra": "Purva Ashadha",
      "manglik": "No",
      ...
    }
  ]
}
```

### Get Single Profile
```
GET /api/profiles/<profile_id>
```

### Calculate Horoscope Match
```
GET /api/match/<bride_id>/<groom_id>
```

Response:
```json
{
  "bride": { "id": 1, "name": "...", "rashi": "Sagittarius", ... },
  "groom": { "id": 2, "name": "...", "rashi": "Taurus", ... },
  "guna_milan": {
    "guna_scores": {
      "varna": 1,
      "vasya": 2,
      "tara": 3,
      "yoni": 4,
      "graha_maitri": 5,
      "gana": 6,
      "bhakut": 7,
      "nadi": 8
    },
    "total_points": 36,
    "max_points": 36,
    "percentage": 100.0,
    "interpretation": "Excellent Match 🌟"
  },
  "doshas": {
    "manglik": {
      "present": false,
      "compatible": true,
      "severity": "None",
      "remedy": "No remedy needed"
    }
  },
  "overall_compatibility": "HIGH"
}
```

### Find Compatible Matches
```
GET /api/matches/<profile_id>
```

Response:
```json
{
  "profile": { "id": 1, "name": "...", ... },
  "total_matches": 5,
  "matches": [
    {
      "candidate": { "id": 2, "name": "...", ... },
      "compatibility_score": 92.5,
      "total_points": 33,
      "interpretation": "Excellent Match 🌟"
    }
  ]
}
```

### Database Statistics
```
GET /api/stats
```

Response:
```json
{
  "total_profiles": 30,
  "male_count": 15,
  "female_count": 15,
  "average_income_lpa": 12.5,
  "database_ready": true
}
```

## 📊 Extracted Profile Fields

Each profile captures the following details:

**Personal Information**
- Name
- Gender (Male/Female)
- Date of Birth
- Place of Birth
- Time of Birth

**Physical Attributes**
- Height
- Complexion
- Marital Status

**Astrological Data**
- Rashi (Zodiac Sign)
- Nakshatra (Birth Star)
- Gotra
- Manglik Status
- Caste & Sub-Caste
- Religion & Mother Tongue

**Professional Details**
- Education
- College/University
- Occupation
- Organization
- Annual Income (LPA)

**Family Information**
- Father's Name & Occupation
- Mother's Name
- Contact Number
- Address & Pin Code

## 🔄 Data Flow

```
WhatsApp Export (ZIP)
    ↓
[Image OCR + PDF Extraction]
    ↓
matrimony_extractor.py
    ↓
extracted_profiles.json
    ↓
matrimony_db_builder.py
    ↓
matrimonial_database.json
    ↓
SQLite Database (matrimonial.db)
    ↓
Flask API (app.py)
    ↓
Web UI (matrimony_ui.html)
    ↓
User Browser
```

## 🎓 Guna Milan Calculation Details

### 1. Varna Guna (1 point)
- Bride's varna should be equal to or lower than groom's
- Varna hierarchy: Brahmin → Kshatriya → Vaishya → Shudra

### 2. Vasya Guna (2 points)
- Measures emotional compatibility
- Same Yoni = 2 points

### 3. Tara Guna (3 points)
- Birth star vitality compatibility
- Based on Nakshatra birth numbers

### 4. Yoni Guna (4 points)
- Sexual and physical compatibility
- Same Yoni animal = 4 points

### 5. Graha Maitri (5 points)
- Planet friendship based on Moon lords
- Different Rashis = 5 points

### 6. Gana Guna (6 points)
- Temperament compatibility (Deva/Manushya/Rakshasa)
- Deva-Manushya compatibility = 6 points

### 7. Bhakut Guna (7 points)
- Wealth and prosperity compatibility
- Complex calculation based on Nakshatra positions

### 8. Nadi Guna (8 points)
- Health and metabolic compatibility
- Most critical for long-term marital happiness

**Total Maximum: 36 Points**

**Interpretation Scale:**
- 30-36 points: Excellent Match (Very Auspicious)
- 24-29 points: Very Good Match (Auspicious)
- 18-23 points: Good Match (Moderately Compatible)
- 12-17 points: Fair Match (Acceptable with caution)
- Below 12: Poor Match (Not Recommended)

## 🛡️ Dosha Analysis

### Manglik Dosha
- Detected when Mars is in specific houses (1, 4, 7, 8, 12)
- Cancels if both bride and groom have it
- Severity depends on Mars placement
- Remedies: Mangal Puja, Gayatri Japa, specific gemstones

### Nadi Dosha
- Indicates metabolic incompatibility
- Three types: Adi Nadi, Madhya Nadi, Antya Nadi
- Very important for biological compatibility

### Bhakut Dosha
- Related to wealth and prosperity
- Can be remedied with proper rituals

## 🔧 Configuration

### Database Setup
Edit `matrimonial_schema.sql` to customize table structure:

```sql
-- Add custom fields:
ALTER TABLE profiles ADD COLUMN preferred_location TEXT;
ALTER TABLE preferences ADD COLUMN preferred_manglik TEXT;
```

### API Configuration
In `app.py`:
```python
DATABASE = 'matrimonial.db'  # Change database path
app.run(debug=True, host='0.0.0.0', port=5000)  # Change port
```

### UI Customization
Edit `matrimony_ui.html`:
```html
:root {
    --primary: #d946a6;      /* Brand color */
    --secondary: #ec4899;
    --accent: #fbbf24;
}
```

## 📈 Performance Tips

1. **Index Frequently Searched Columns:**
   ```sql
   CREATE INDEX idx_gender ON profiles(gender);
   CREATE INDEX idx_rashi ON profiles(rashi);
   CREATE INDEX idx_income ON profiles(income_lpa);
   ```

2. **Cache Profile Lists:**
   - Enable CORS caching headers
   - Use browser-side caching for profile lists

3. **Batch OCR Processing:**
   ```python
   # Process images in parallel
   from multiprocessing import Pool
   with Pool(4) as p:
       results = p.map(extract_from_image, image_files)
   ```

## 🔒 Security Considerations

1. **Sensitive Data:**
   - Store contact numbers encrypted
   - Don't expose personal details in list view
   - Add authentication for admin functions

2. **CORS:**
   - Currently allows all origins (dev mode)
   - Configure for production:
   ```python
   CORS(app, resources={r"/api/*": {"origins": "yourdomain.com"}})
   ```

3. **Input Validation:**
   - Add validators for profile data
   - Sanitize OCR-extracted text

## 📱 Deployment

### Local Deployment
```bash
# Terminal 1: Start backend
python app.py

# Terminal 2: Serve frontend
python -m http.server 8000
```

### Docker Deployment
Create `Dockerfile`:
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "app.py"]
```

```bash
docker build -t matrimony-api .
docker run -p 5000:5000 matrimony-api
```

### Production Deployment (Heroku/Railway)
```bash
# requirements.txt already prepared
git push heroku main
```

## 📝 Example Workflow

### Step 1: Import WhatsApp Data
```bash
# Copy WhatsApp export ZIP to current directory
python matrimony_extractor.py
# Output: extracted_profiles.json (30 profiles found)
```

### Step 2: Build Database
```bash
python matrimony_db_builder.py
# Output: matrimonial_database.json, matrimonial_schema.sql
```

### Step 3: Launch API
```bash
python app.py
# API running at http://localhost:5000
```

### Step 4: Open Web Interface
```bash
# Open matrimony_ui.html in browser
# Features: Profile browser, horoscope matcher, match finder
```

### Step 5: Calculate Compatibility
1. Go to "Horoscope Match" tab
2. Select bride (Profile #1: Harshini)
3. Select groom (Profile #2: Kotha Bhaskara Rao)
4. View detailed Guna Milan, Doshas, and compatibility report

## 🐛 Troubleshooting

### OCR Quality Issues
- Ensure images are clear and well-lit
- Install Tesseract: `apt-get install tesseract-ocr`
- Use image preprocessing for better results

### CORS Errors
- Ensure backend runs on `http://localhost:5000`
- Check browser console for specific errors
- Update CORS settings in `app.py`

### Database Errors
- Delete `matrimonial.db` to reset
- Ensure SQLite is installed
- Check file permissions

### Missing Data
- Some profiles may have incomplete OCR
- Use "Browse Profiles" to verify data
- Manually edit JSON for corrections

## 📞 Support & Customization

For custom implementations:
- Add age calculation from DOB
- Implement preference matching
- Add photo upload functionality
- Build admin dashboard
- Integrate payment gateway

## 📜 License

This project is provided as-is for matrimonial matching use cases.

## 🙏 Credits

- Guna Milan methodology based on Vedic astrology principles
- Frontend styled with responsive design
- Backend powered by Flask and SQLite
- OCR powered by Tesseract

---

**Version:** 1.0.0  
**Last Updated:** August 24, 2026

For questions or contributions, please reach out!
