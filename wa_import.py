"""
WhatsApp export -> profiles.

Replaces the old stub that used image filenames as person names and threw the
extracted images away. This version:
  * saves every image into profile_photos/ and keeps the link
  * handles BOTH biodata layouts (inline "Label Value" and two-column, where
    OCR emits all labels first and all values afterwards)
  * pairs portrait photos with the biodata sent alongside them, using the
    message order in the chat transcript
  * infers gender from explicit markers, Telugu/Kannada kinship words, S/o/D/o,
    and a name lexicon
  * flags anything it is not confident about instead of writing garbage
"""

import os
import re
import shutil
import zipfile
from datetime import datetime

try:
    from guna_engine import normalize_nakshatra, normalize_rashi
except Exception:                                    # engine optional
    def normalize_nakshatra(v):
        return v

    def normalize_rashi(v):
        return v

# ---------------------------------------------------------------- OCR setup
_OCR_READY = None
_OCR_LANGS = "eng"

# filled in by extract_profiles_from_zip so app.py can explain an empty import
LAST_RUN = {}


def _init_ocr():
    """Locate tesseract and work out which Indic languages are installed."""
    global _OCR_READY, _OCR_LANGS
    if _OCR_READY is not None:
        return _OCR_READY
    try:
        import pytesseract
        here = os.path.dirname(os.path.abspath(__file__))
        for cand in [
            os.path.join(here, "Tesseract-OCR", "tesseract.exe"),
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        ]:
            if os.path.exists(cand):
                pytesseract.pytesseract.tesseract_cmd = cand
                break
        langs = set()
        try:
            langs = set(pytesseract.get_languages(config=""))
        except Exception:
            pass
        wanted = [l for l in ("eng", "tel", "kan") if l in langs] or ["eng"]
        _OCR_LANGS = "+".join(wanted)
        _OCR_READY = True
    except Exception as e:
        print("OCR unavailable (%s) - images will be stored without text extraction" % e)
        _OCR_READY = False
    return _OCR_READY


def ocr_image(path):
    if not _init_ocr():
        return ""
    try:
        import pytesseract
        from PIL import Image
        return pytesseract.image_to_string(Image.open(path), lang=_OCR_LANGS) or ""
    except Exception as e:
        print("  OCR failed on %s: %s" % (os.path.basename(path), e))
        return ""


# ------------------------------------------------------------ label mapping
FIELD_LABELS = {
    "name": ["name", "candidate name", "full name", "bride name", "groom name"],
    "gender": ["gender", "sex"],
    "dob": ["date of birth", "dob", "birth date", "d o b", "date and time of birth"],
    "tob": ["time of birth", "tob", "birth time", "time"],
    "pob": ["place of birth", "pob", "birth place", "birthplace", "native place"],
    "height": ["height"],
    "complexion": ["complexion", "colour", "color", "skin tone"],
    "education": ["highest education", "education", "qualification", "educational qualification",
                  "bachelors", "degree", "studies"],
    "college": ["college name", "college", "university", "institute"],
    "occupation": ["job occupation", "occupation", "job", "profession", "designation",
                   "employment", "working as", "work", "business"],
    "organization": ["organization name", "organization", "organisation", "company name",
                     "company", "employer", "working at"],
    "income_lpa": ["annual income", "income annual", "income", "salary", "package",
                   "annual salary", "ctc", "salary income"],
    "manglik": ["manglik", "mangalik", "mangal dosha", "chevvai dosham", "kuja dosha"],
    "rashi": ["rashi", "raasi", "rasi", "moon sign", "janma rasi", "birth sign",
              "birth rashi", "janma rashi"],
    "nakshatra": ["nakshatra", "nakshatram", "natchathiram", "star", "birth star",
                  "janma nakshatra", "janma nakshatram"],
    "caste": ["caste", "community"],
    "sub_caste": ["sub caste", "subcaste"],
    "gotra": ["swagotram", "swagothram", "swaya gothram", "gotra", "gotram", "gothram",
              "own gotra"],
    "religion": ["religion"],
    "mother_tongue": ["mother tongue", "language"],
    "marital_status": ["marital status", "status"],
    "contact_no": ["contact numbers", "contact number", "contact no", "mobile", "mobile no",
                   "phone", "cell", "ph no", "contact"],
    "father_name": ["fathers name", "father name", "father"],
    "mother_name": ["mothers name", "mother name", "mother"],
    "address": ["current address", "address", "residence", "residential address",
                "correspondence address"],
    "pin_code": ["pin code", "pincode", "pin"],
    "siblings": ["siblings", "sibling", "brother", "sister", "brothers", "sisters",
                 "elder brother", "younger brother", "elder sister", "younger sister",
                 "brother younger", "brother elder", "sister younger", "sister elder"],
}

# labels we must RECOGNISE (to keep the two-column zip aligned) but do not store
EXTRA_LABELS = [
    "personal details", "family details", "contact details", "astrological details",
    "education career", "bio data", "biodata", "requirements", "partner preference",
    "expectations", "about", "fathers occupation", "mothers occupation",
    "father occupation", "mother occupation", "maternal gotram", "maternal gothram",
    "maternal goutra", "mathulam", "maternal gotra", "paternal grandfather",
    "maternal grandfather", "grandfather", "grandmother", "lagnam", "lagna",
    "dasha balance", "visa", "visa status", "current location", "work location",
    "blood group", "weight", "hobbies", "languages known", "age", "total sisters",
    "total brothers", "married sisters", "married brothers", "gana", "nadi", "pada",
    "padam", "charana", "uncle gothram", "maternal uncle", "email", "email id",
]


SECTION_HEADERS = {
    "personal details", "family details", "contact details", "astrological details",
    "education career", "education and career", "bio data", "biodata", "details",
    "requirements", "partner preference", "expectations", "personal information",
    "family information", "contact information", "business details",
    "groom requirements", "bride requirements", "about",
}


def _norm_label(s):
    s = str(s or "").lower()
    s = s.replace("'", "").replace("’", "")     # father's -> fathers
    s = re.sub(r"\(.*?\)", " ", s)
    s = re.sub(r"[^a-z\s]", " ", s)
    return " ".join(s.split())


def _is_section_header(line):
    return _norm_label(line) in SECTION_HEADERS


LABEL_TO_FIELD = {}
for _f, _names in FIELD_LABELS.items():
    for _n in _names:
        LABEL_TO_FIELD[_norm_label(_n)] = _f
ALL_LABELS = set(LABEL_TO_FIELD) | {_norm_label(x) for x in EXTRA_LABELS}
ALL_LABELS.discard("")

SEPARATORS = re.compile(r"\s*[:\-–—]\s*|\s{2,}")


def _is_label(line):
    """True when the line is ONLY a label (two-column layout)."""
    t = _norm_label(line)
    if not t or len(t) > 40:
        return False
    return t in ALL_LABELS


def _split_inline(line):
    """'Name  Kotha Bhaskara Rao' -> ('name', 'Kotha Bhaskara Rao')."""
    raw = line.strip()
    if not raw:
        return None
    # a line that is ITSELF a label (or a section header) has no inline value;
    # splitting it yields junk like ("time", "Of Birth")
    if _is_label(raw) or _is_section_header(raw):
        return None
    m = re.match(r"^([A-Za-z' /()\.]{2,40}?)\s*[:\-–—]\s*(.+)$", raw)
    if m and _norm_label(m.group(1)) in ALL_LABELS:
        return _norm_label(m.group(1)), m.group(2).strip()
    # no punctuation separator - try longest label prefix
    t = _norm_label(raw)
    for lab in sorted(ALL_LABELS, key=len, reverse=True):
        if t.startswith(lab + " "):
            words = len(lab.split())
            rest = " ".join(raw.split()[words:]).strip(" :-–—")
            if rest:
                return lab, rest
    return None


# ----------------------------------------------------------- value patterns
RE_DATE = re.compile(
    r"\b(\d{1,2})[-/\.\s](\d{1,2}|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec"
    r"|january|february|march|april|june|july|august|september|october|november|december)"
    r"[-/\.\s](\d{4})\b", re.I)
RE_TIME = re.compile(r"\b(\d{1,2})[:.](\d{2})\s*(am|pm|a\.m|p\.m)?\b", re.I)
RE_HEIGHT = re.compile(
    r"\b(\d)\s*(?:feet|foot|ft|')\s*(\d{1,2})?\s*(?:inches|inch|in|\")?", re.I)
RE_HEIGHT_DEC = re.compile(r"\b(\d)\.(\d{1,2})\s*(?:feet|foot|ft|')", re.I)
RE_INCOME = re.compile(
    r"(\d+(?:\.\d+)?)\s*(?:lakhs?|lacs?|lpa|l\.p\.a|lakh)", re.I)
RE_PHONE = re.compile(r"\b(?:\+?91[\s-]?)?[6-9]\d{9}\b")
RE_PIN = re.compile(r"\b(\d{6})\b")

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def _parse_date(text):
    m = RE_DATE.search(text or "")
    if not m:
        return None
    d, mo, y = m.groups()
    if not mo.isdigit():
        mo = MONTHS.get(mo[:3].lower())
        if not mo:
            return None
    d, mo, y = int(d), int(mo), int(y)
    if not (1 <= d <= 31 and 1 <= mo <= 12 and 1900 < y < 2100):
        return None
    return "%02d-%02d-%d" % (d, mo, y)


def _parse_height(text):
    m = RE_HEIGHT.search(text or "")
    if m:
        ft, inch = m.group(1), m.group(2) or "0"
        if 3 <= int(ft) <= 7 and 0 <= int(inch) <= 11:
            return "%s ft %s in" % (ft, int(inch))
    m = RE_HEIGHT_DEC.search(text or "")
    if m:
        ft, inch = int(m.group(1)), int(m.group(2))
        if 3 <= ft <= 7 and 0 <= inch <= 11:
            return "%d ft %d in" % (ft, inch)
    return None


def _parse_income(text):
    m = RE_INCOME.search(text or "")
    if m:
        try:
            v = float(m.group(1))
            if 0 < v < 1000:
                return v
        except ValueError:
            pass
    return None


# ------------------------------------------------------------------ gender
MALE_MARKERS = [
    "gender male", "sex male", "s/o", "son of", "bridegroom", "groom details",
    "groom:", "the groom", "putra", "kumara", "chi ra", "chi. ra",
    "\u0915\u0941\u092e\u093e\u0930",
    "\u0c15\u0c41\u0c2e\u0c3e\u0c30\u0c41\u0c21\u0c41",        # kumarudu (te)
    "\u0c05\u0c2c\u0c4d\u0c2c\u0c3e\u0c2f\u0c3f",              # abbayi (te)
    "\u0c35\u0c30\u0c41\u0c21\u0c41",                          # varudu (te)
    "\u0ca4\u0c82\u0ca6\u0cc6",                                # kannada
    "\u0cae\u0c97",                                            # maga (kn son)
    "\u0caa\u0cc1\u0ca4\u0ccd\u0cb0",                          # putra (kn)
]
FEMALE_MARKERS = [
    "gender female", "sex female", "d/o", "daughter of", "bride details", "bride:",
    "the bride", "putrika", "kumari", "kum.", "chi sou", "chi. sou", "chi kum",
    "\u0c2a\u0c41\u0c24\u0c4d\u0c30\u0c3f\u0c15",              # putrika (te)
    "\u0c05\u0c2e\u0c4d\u0c2e\u0c3e\u0c2f\u0c3f",              # ammayi (te)
    "\u0c35\u0c27\u0c41\u0c35\u0c41",                          # vadhuvu (te)
    "\u0c15\u0c41\u0c2e\u0c3e\u0c30\u0c4d\u0c24\u0c46",        # kumarte (te)
    "\u0cae\u0c97\u0cb3\u0cc1",                                # magalu (kn daughter)
    "\u0c95\u0ca8\u0ccd\u0caf\u0cbe" if False else "\u0c95",   # placeholder, unused
]
FEMALE_MARKERS = [m for m in FEMALE_MARKERS if len(m) > 1]

MALE_NAME_TOKENS = {
    "kumar", "raju", "rao", "reddy", "babu", "chandra", "murthy", "sastry", "sharma",
    "naidu", "varma", "prasad", "swamy", "gupta", "shetty", "krishna", "ram", "ramesh",
    "suresh", "mahesh", "rajesh", "ganesh", "vivek", "vijay", "arun", "anil", "sunil",
    "kiran", "praveen", "naveen", "sagar", "teja", "charan", "shreyas", "sujan",
    "eshwar", "shravan", "abhishikth", "ullas", "harsha", "harshith", "sriharshith",
    "gurudarshan", "athul", "sai", "vinay", "aditya", "akhil", "nikhil", "rohit",
    "rahul", "karthik", "manoj", "deepak", "ravi", "srinivas", "venkat", "balaji",
}
FEMALE_NAME_TOKENS = {
    "devi", "amma", "lakshmi", "kumari", "priya", "latha", "jyothi", "swathi", "deepthi",
    "sudha", "rani", "bai", "shree", "sri", "sowmya", "divya", "pooja", "kavya",
    "harshita", "harshitha", "shreya", "chandana", "swarnagowri", "manila", "amrutha",
    "mounica", "kaveri", "mokshitha", "harshini", "anitha", "sunitha", "geetha",
    "usha", "asha", "vani", "bharathi", "kalpana", "sridevi", "padmavathi", "meena",
    "nandini", "spoorthi", "ananya", "aishwarya", "sneha", "keerthi", "vidya",
}


def infer_gender(text, name=None):
    """Returns (gender, evidence). gender is 'Male' | 'Female' | None."""
    t = " " + re.sub(r"\s+", " ", (text or "").lower()) + " "
    for mk in FEMALE_MARKERS:
        if mk and mk in t:
            return "Female", "marker '%s'" % mk
    for mk in MALE_MARKERS:
        if mk and mk in t:
            return "Male", "marker '%s'" % mk
    if name:
        toks = re.findall(r"[a-z]+", name.lower())
        for tok in toks:
            if tok in FEMALE_NAME_TOKENS:
                return "Female", "name token '%s'" % tok
        for tok in toks:
            if tok in MALE_NAME_TOKENS:
                return "Male", "name token '%s'" % tok
        if toks:
            last = toks[-1]
            if last.endswith(("itha", "ika", "ina", "iya", "ani")):
                return "Female", "name ending '%s'" % last
    return None, "no gender indicator found"


# ------------------------------------------------------------------ parsing
LABELISH = {_norm_label(x) for x in ALL_LABELS}


def parse_biodata(text):
    """Parse one OCR blob into a field dict. Handles both layouts."""
    lines = [l.strip() for l in (text or "").splitlines()]
    lines = [l for l in lines if l and len(l) > 1]
    if not lines:
        return {}, ["empty text"]

    fields, warnings = {}, []

    # -- pass 1: inline "Label: Value" --------------------------------------
    inline_hits = 0
    leftovers = []
    for ln in lines:
        got = _split_inline(ln)
        if got:
            lab, val = got
            inline_hits += 1
            f = LABEL_TO_FIELD.get(lab)
            if f and f not in fields and not _is_label(val):
                fields[f] = val
        else:
            leftovers.append(ln)

    # -- pass 2: two-column, if the doc is mostly bare labels ---------------
    bare = [l for l in lines if _is_label(l) and not _is_section_header(l)]
    if len(bare) >= 4 and inline_hits < len(bare):
        labels, values = [], []
        for ln in lines:
            if _is_section_header(ln):
                continue                      # headers own no value - skip both sides
            (labels if _is_label(ln) else values).append(ln)
        if len(values) >= len(labels) * 0.7:
            for i, lab in enumerate(labels):
                if i >= len(values):
                    break
                f = LABEL_TO_FIELD.get(_norm_label(lab))
                if f and f not in fields:
                    v = values[i].strip()
                    if v and not _is_label(v):
                        fields[f] = v
            if len(values) != len(labels):
                warnings.append("two-column layout: %d labels vs %d values"
                                % (len(labels), len(values)))

    # -- pass 3: pattern rescue (more reliable than position) --------------
    blob = "\n".join(lines)
    if not _parse_date(fields.get("dob", "")):
        d = _parse_date(blob)
        if d:
            fields["dob"] = d
    else:
        fields["dob"] = _parse_date(fields["dob"])

    h = _parse_height(fields.get("height", "")) or _parse_height(blob)
    if h:
        fields["height"] = h

    inc = _parse_income(fields.get("income_lpa", "")) or _parse_income(blob)
    if inc:
        fields["income_lpa"] = inc
    elif "income_lpa" in fields:
        fields.pop("income_lpa")

    if not fields.get("contact_no"):
        phones = RE_PHONE.findall(blob)
        if phones:
            fields["contact_no"] = ", ".join(dict.fromkeys(phones))[:100]

    if not fields.get("pin_code"):
        pins = [p for p in RE_PIN.findall(blob) if p[0] in "123456789"]
        if pins:
            fields["pin_code"] = pins[0]

    # -- pass 4: astrology vocabulary (most reliable of all) ---------------
    nak = normalize_nakshatra(fields.get("nakshatra"))
    if not nak:
        for ln in lines:
            nak = normalize_nakshatra(ln)
            if nak:
                break
    if nak:
        fields["nakshatra"] = nak

    ras = normalize_rashi(fields.get("rashi"))
    if not ras:
        for ln in lines:
            if re.search(r"ra+shi|raasi|rasi|moon sign", ln, re.I):
                ras = normalize_rashi(ln)
                if ras:
                    break
    if ras:
        fields["rashi"] = ras

    tb = (fields.get("tob") or "").strip()
    if tb and not RE_TIME.search(tb):
        fields.pop("tob")

    ct = (fields.get("contact_no") or "").strip()
    if ct and not RE_PHONE.search(ct):
        fields.pop("contact_no")
        phones = RE_PHONE.findall(blob)
        if phones:
            fields["contact_no"] = ", ".join(dict.fromkeys(phones))[:100]

    # -- sanity: a name must not be a label, a date, or a phone number -----
    nm = (fields.get("name") or "").strip()
    if nm and (_is_label(nm) or RE_DATE.search(nm) or RE_PHONE.search(nm) or len(nm) < 3):
        warnings.append("discarded implausible name %r" % nm)
        fields.pop("name", None)

    if not fields.get("name"):
        warnings.append("no name found")

    return fields, warnings


# --------------------------------------------------------------- chat order
RE_CHAT = re.compile(
    r"^\[?(\d{1,2}/\d{1,2}/\d{2,4}),?\s+([\d:]+\s*[apAP]?\.?[mM]?)\]?\s*[-–]\s*([^:]+):\s*(.*)$")
RE_ATTACH = re.compile(r"([\w\-. ]+\.(?:jpg|jpeg|png|pdf))\s*\(file attached\)", re.I)


def _normalize_ws(text):
    """WhatsApp writes U+202F (narrow no-break space) before am/pm, plus
    stray U+200E marks. Without this the transcript parses as zero messages."""
    for ch in ("\u202f", "\u00a0", "\u2007", "\u2009"):
        text = text.replace(ch, " ")
    for ch in ("\u200e", "\u200f", "\ufeff"):
        text = text.replace(ch, "")
    return text


def read_chat_groups(extract_dir):
    """Return list of message groups: [[filename, ...], ...] in send order."""
    txts = []
    for root, _dirs, files in os.walk(extract_dir):
        for f in files:
            if f.lower().endswith(".txt"):
                txts.append(os.path.join(root, f))
    if not txts:
        return []
    groups, current, last_stamp = [], [], None
    try:
        raw = _normalize_ws(open(txts[0], encoding="utf-8", errors="replace").read())
    except Exception:
        return []
    for line in raw.splitlines():
        m = RE_CHAT.match(line.strip())
        if not m:
            continue
        date, time, _who, body = m.groups()
        stamp = date + " " + time
        att = RE_ATTACH.search(body)
        if att:
            if last_stamp and stamp != last_stamp and current:
                groups.append(current)
                current = []
            current.append(att.group(1))
            last_stamp = stamp
        else:
            if current:
                groups.append(current)
                current = []
            last_stamp = None
    if current:
        groups.append(current)
    return groups


# ------------------------------------------------------------------- public
def extract_profiles_from_zip(zip_path, photos_dir="profile_photos",
                              text_min_chars=180):
    """
    Returns a list of profile dicts. Each has _photo_file set when a portrait
    could be matched, and _needs_review when parsing was low confidence.
    """
    global LAST_RUN
    LAST_RUN = {"ocr_available": _init_ocr(), "ocr_langs": _OCR_LANGS,
                "images": 0, "biodatas": 0, "portraits": 0, "profiles": 0}
    os.makedirs(photos_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    extract_dir = os.path.join("temp_uploads", "x_" + stamp)
    os.makedirs(extract_dir, exist_ok=True)

    profiles = []
    try:
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(extract_dir)

        images = []
        for root, _dirs, files in os.walk(extract_dir):
            for f in sorted(files):
                if f.lower().endswith((".jpg", ".jpeg", ".png")):
                    images.append((f, os.path.join(root, f)))
        LAST_RUN["images"] = len(images)
        print("Found %d images in export" % len(images))

        groups = read_chat_groups(extract_dir)
        order = {}
        for gi, g in enumerate(groups):
            for fn in g:
                order[fn] = gi

        # 1. OCR every image, split into biodatas and portraits
        parsed, portraits = {}, []
        for fname, path in images:
            text = ocr_image(path)
            if len(text.strip()) >= text_min_chars:
                fields, warns = parse_biodata(text)
                gender, gev = infer_gender(text, fields.get("name"))
                if gender and not fields.get("gender"):
                    fields["gender"] = gender
                fields["_raw"] = text[:4000]
                fields["_warnings"] = warns
                fields["_gender_evidence"] = gev
                fields["_src_image"] = fname
                parsed[fname] = fields
            else:
                portraits.append(fname)
        LAST_RUN["biodatas"] = len(parsed)
        LAST_RUN["portraits"] = len(portraits)
        print("  %d biodata pages, %d portrait/other images" % (len(parsed), len(portraits)))
        if not LAST_RUN["ocr_available"]:
            print("  !! Tesseract OCR is not usable - no biodata text could be read.")
        elif len(parsed) == 0 and len(images):
            print("  !! OCR ran but produced too little text on every image "
                  "(languages installed: %s)." % _OCR_LANGS)

        # 2. copy every image into profile_photos (never discard them again)
        for fname, path in images:
            try:
                shutil.copyfile(path, os.path.join(photos_dir, fname))
            except Exception as e:
                print("  could not save %s: %s" % (fname, e))

        # 3. attach portraits to the biodata sent in the same message group
        used = set()
        for fname, fields in parsed.items():
            gi = order.get(fname)
            mate = None
            if gi is not None:
                for cand in groups[gi]:
                    if cand in portraits and cand not in used:
                        mate = cand
                        break
            fields["_photo_file"] = mate or fname
            if mate:
                used.add(mate)

        # 4. drop near-duplicate pages of the same person
        seen = {}
        for fname, f in parsed.items():
            key = ((f.get("name") or "").strip().lower(), f.get("dob") or "")
            if key == ("", ""):
                key = ("_unnamed_" + fname, "")
            if key in seen:
                prev = seen[key]
                for k, v in f.items():
                    if k.startswith("_"):
                        continue
                    if v and not prev.get(k):
                        prev[k] = v
                continue
            seen[key] = f

        for f in seen.values():
            f["_needs_review"] = bool(f.get("_warnings")) or not f.get("gender") \
                or not f.get("name")
            profiles.append(f)

    except zipfile.BadZipFile:
        print("ERROR: not a valid ZIP file")
    except Exception as e:
        import traceback
        print("ERROR extracting ZIP: %s" % e)
        print(traceback.format_exc())
    finally:
        shutil.rmtree(extract_dir, ignore_errors=True)

    LAST_RUN["profiles"] = len(profiles)
    print("Built %d candidate profiles" % len(profiles))
    return profiles
