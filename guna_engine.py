"""
Ashtakoota (36-point Guna Milan) engine - Drikpanchang-compatible.

Replaces the earlier stub which had only 9 of 27 nakshatras and hardcoded
Nadi to a full 8 points regardless of input.
"""

# ---------------------------------------------------------------- nakshatras
# index, yoni, yoni-sex, gana, nadi
NAKSHATRAS = [
    ("Ashwini",           "Horse",    "M", "Deva",     "Aadi"),
    ("Bharani",           "Elephant", "M", "Manushya", "Madhya"),
    ("Krittika",          "Sheep",    "F", "Rakshasa", "Antya"),
    ("Rohini",            "Serpent",  "M", "Manushya", "Antya"),
    ("Mrigashira",        "Serpent",  "F", "Deva",     "Madhya"),
    ("Ardra",             "Dog",      "F", "Manushya", "Aadi"),
    ("Punarvasu",         "Cat",      "F", "Deva",     "Aadi"),
    ("Pushya",            "Sheep",    "M", "Deva",     "Madhya"),
    ("Ashlesha",          "Cat",      "M", "Rakshasa", "Antya"),
    ("Magha",             "Rat",      "M", "Rakshasa", "Antya"),
    ("Purva Phalguni",    "Rat",      "F", "Manushya", "Madhya"),
    ("Uttara Phalguni",   "Cow",      "M", "Manushya", "Aadi"),
    ("Hasta",             "Buffalo",  "F", "Deva",     "Aadi"),
    ("Chitra",            "Tiger",    "F", "Rakshasa", "Madhya"),
    ("Swati",             "Buffalo",  "M", "Deva",     "Antya"),
    ("Vishakha",          "Tiger",    "M", "Rakshasa", "Antya"),
    ("Anuradha",          "Deer",     "F", "Deva",     "Madhya"),
    ("Jyeshtha",          "Deer",     "M", "Rakshasa", "Aadi"),
    ("Mula",              "Dog",      "M", "Rakshasa", "Aadi"),
    ("Purva Ashadha",     "Monkey",   "M", "Manushya", "Madhya"),
    ("Uttara Ashadha",    "Mongoose", "M", "Manushya", "Antya"),
    ("Shravana",          "Monkey",   "F", "Deva",     "Antya"),
    ("Dhanishta",         "Lion",     "F", "Rakshasa", "Madhya"),
    ("Shatabhisha",       "Horse",    "F", "Rakshasa", "Aadi"),
    ("Purva Bhadrapada",  "Lion",     "M", "Manushya", "Aadi"),
    ("Uttara Bhadrapada", "Cow",      "F", "Manushya", "Madhya"),
    ("Revati",            "Elephant", "F", "Deva",     "Antya"),
]

# common spellings / regional variants -> canonical name
NAK_ALIASES = {
    "aswini": "Ashwini", "ashvini": "Ashwini", "aswathi": "Ashwini",
    "bharani": "Bharani",
    "krithika": "Krittika", "karthika": "Krittika", "kritika": "Krittika",
    "rohini": "Rohini",
    "mrigasira": "Mrigashira", "mrigashirsha": "Mrigashira", "makayiram": "Mrigashira",
    "arudra": "Ardra", "thiruvathira": "Ardra",
    "punarvasu": "Punarvasu", "punarpoosam": "Punarvasu", "punarvasu 4th paadam": "Punarvasu",
    "pushya": "Pushya", "poosam": "Pushya", "pushyami": "Pushya", "pooyam": "Pushya",
    "aslesha": "Ashlesha", "ayilyam": "Ashlesha", "ashlesa": "Ashlesha",
    "magha": "Magha", "makha": "Magha", "makam": "Magha",
    "pubba": "Purva Phalguni", "pooram": "Purva Phalguni", "purva phalguni": "Purva Phalguni",
    "poorva phalguni": "Purva Phalguni", "pura phalguni": "Purva Phalguni",
    "uttara": "Uttara Phalguni", "uttara phalguni": "Uttara Phalguni", "uthram": "Uttara Phalguni",
    "hastha": "Hasta", "hasta": "Hasta", "hastam": "Hasta",
    "chitta": "Chitra", "chitra": "Chitra", "chithira": "Chitra",
    "swathi": "Swati", "swati": "Swati", "chothi": "Swati",
    "visakha": "Vishakha", "vishaka": "Vishakha", "visakam": "Vishakha",
    "anuradha": "Anuradha", "anusham": "Anuradha", "anuratha": "Anuradha",
    "jyestha": "Jyeshtha", "kettai": "Jyeshtha", "jyeshta": "Jyeshtha",
    "moola": "Mula", "mula": "Mula", "moolam": "Mula",
    "purvashada": "Purva Ashadha", "purva ashadha": "Purva Ashadha",
    "poorvashada": "Purva Ashadha", "pooradam": "Purva Ashadha",
    "uttarashada": "Uttara Ashadha", "uttara ashadha": "Uttara Ashadha",
    "uthradam": "Uttara Ashadha", "uttarashadha": "Uttara Ashadha",
    "sravana": "Shravana", "shravana": "Shravana", "thiruvonam": "Shravana",
    "dhanishta": "Dhanishta", "dhanista": "Dhanishta", "avittam": "Dhanishta",
    "satabhisha": "Shatabhisha", "shatabhisha": "Shatabhisha", "sadayam": "Shatabhisha",
    "poorvabhadra": "Purva Bhadrapada", "purva bhadrapada": "Purva Bhadrapada",
    "poorvabhadrapada": "Purva Bhadrapada", "pooruruttathi": "Purva Bhadrapada",
    "uttarabhadra": "Uttara Bhadrapada", "uttara bhadrapada": "Uttara Bhadrapada",
    "uttarabhadrapada": "Uttara Bhadrapada", "uthrattathi": "Uttara Bhadrapada",
    "uttara bhadra": "Uttara Bhadrapada",
    "revati": "Revati", "revathi": "Revati",
}

RASHIS = ["Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya",
          "Tula", "Vrischika", "Dhanu", "Makara", "Kumbha", "Meena"]

RASHI_ALIASES = {
    "mesha": "Mesha", "mesham": "Mesha", "aries": "Mesha",
    "vrishabha": "Vrishabha", "vrushabam": "Vrishabha", "vrushabha": "Vrishabha",
    "rishabam": "Vrishabha", "taurus": "Vrishabha", "vrishab": "Vrishabha",
    "mithuna": "Mithuna", "midhunam": "Mithuna", "gemini": "Mithuna",
    "karka": "Karka", "karkataka": "Karka", "kataka": "Karka", "kadagam": "Karka",
    "cancer": "Karka", "karkata": "Karka",
    "simha": "Simha", "simham": "Simha", "leo": "Simha",
    "kanya": "Kanya", "kanni": "Kanya", "virgo": "Kanya",
    "tula": "Tula", "thula": "Tula", "libra": "Tula",
    "vrischika": "Vrischika", "vrishchika": "Vrischika", "scorpio": "Vrischika",
    "dhanu": "Dhanu", "dhanur": "Dhanu", "dhanassu": "Dhanu", "dhanus": "Dhanu",
    "sagittarius": "Dhanu", "sagittarious": "Dhanu",
    "makara": "Makara", "makaram": "Makara", "capricorn": "Makara",
    "kumbha": "Kumbha", "kumbham": "Kumbha", "aquarius": "Kumbha",
    "meena": "Meena", "meenam": "Meena", "pisces": "Meena",
}

# ------------------------------------------------------------------- tables
YONI_ORDER = ["Horse", "Elephant", "Sheep", "Serpent", "Dog", "Cat", "Rat",
              "Cow", "Buffalo", "Tiger", "Deer", "Monkey", "Mongoose", "Lion"]

YONI_MATRIX = [
    [4, 2, 2, 3, 2, 2, 2, 1, 0, 1, 1, 3, 2, 1],  # Horse
    [2, 4, 3, 3, 3, 2, 2, 2, 3, 1, 2, 3, 2, 0],  # Elephant
    [2, 3, 4, 2, 1, 2, 1, 3, 3, 1, 2, 0, 3, 1],  # Sheep
    [3, 3, 2, 4, 2, 1, 1, 1, 1, 2, 2, 2, 0, 2],  # Serpent
    [2, 3, 1, 2, 4, 2, 1, 2, 2, 1, 0, 2, 1, 1],  # Dog
    [2, 2, 2, 1, 2, 4, 0, 2, 2, 1, 3, 3, 2, 1],  # Cat
    [2, 2, 1, 1, 1, 0, 4, 2, 2, 2, 2, 2, 1, 2],  # Rat
    [1, 2, 3, 1, 2, 2, 2, 4, 3, 0, 3, 2, 2, 1],  # Cow
    [0, 3, 3, 1, 2, 2, 2, 3, 4, 1, 2, 2, 2, 1],  # Buffalo
    [1, 1, 1, 2, 1, 1, 2, 0, 1, 4, 1, 1, 2, 1],  # Tiger
    [1, 2, 2, 2, 0, 3, 2, 3, 2, 1, 4, 2, 2, 1],  # Deer
    [3, 3, 0, 2, 2, 3, 2, 2, 2, 1, 2, 4, 3, 1],  # Monkey
    [2, 2, 3, 0, 1, 2, 1, 2, 2, 2, 2, 3, 4, 2],  # Mongoose
    [1, 0, 1, 2, 1, 1, 2, 1, 1, 1, 1, 1, 2, 4],  # Lion
]

# groom gana -> bride gana
GANA_MATRIX = {
    "Deva":     {"Deva": 6, "Manushya": 6, "Rakshasa": 0},
    "Manushya": {"Deva": 5, "Manushya": 6, "Rakshasa": 0},
    "Rakshasa": {"Deva": 1, "Manushya": 0, "Rakshasa": 6},
}

VARNA_BY_RASHI = {
    "Karka": "Brahmin", "Vrischika": "Brahmin", "Meena": "Brahmin",
    "Mesha": "Kshatriya", "Simha": "Kshatriya", "Dhanu": "Kshatriya",
    "Vrishabha": "Vaishya", "Kanya": "Vaishya", "Makara": "Vaishya",
    "Mithuna": "Shudra", "Tula": "Shudra", "Kumbha": "Shudra",
}
VARNA_RANK = {"Shudra": 1, "Vaishya": 2, "Kshatriya": 3, "Brahmin": 4}

VASHYA_BY_RASHI = {
    "Mesha": "Chatushpada", "Vrishabha": "Chatushpada", "Mithuna": "Manava",
    "Karka": "Jalachara", "Simha": "Vanachara", "Kanya": "Manava",
    "Tula": "Manava", "Vrischika": "Keeta", "Dhanu": "Manava",
    "Makara": "Jalachara", "Kumbha": "Manava", "Meena": "Jalachara",
}
VASHYA_MATRIX = {
    "Chatushpada": {"Chatushpada": 2, "Manava": 1, "Jalachara": 2, "Vanachara": 0,   "Keeta": 2},
    "Manava":      {"Chatushpada": 1, "Manava": 2, "Jalachara": 2, "Vanachara": 0.5, "Keeta": 2},
    "Jalachara":   {"Chatushpada": 2, "Manava": 1, "Jalachara": 2, "Vanachara": 0,   "Keeta": 2},
    "Vanachara":   {"Chatushpada": 1, "Manava": 0, "Jalachara": 1, "Vanachara": 2,   "Keeta": 2},
    "Keeta":       {"Chatushpada": 2, "Manava": 1, "Jalachara": 0.5, "Vanachara": 1, "Keeta": 2},
}

RASHI_LORD = {
    "Mesha": "Mars", "Vrischika": "Mars",
    "Vrishabha": "Venus", "Tula": "Venus",
    "Mithuna": "Mercury", "Kanya": "Mercury",
    "Karka": "Moon", "Simha": "Sun",
    "Dhanu": "Jupiter", "Meena": "Jupiter",
    "Makara": "Saturn", "Kumbha": "Saturn",
}
PLANET_FRIENDS = {
    "Sun":     {"friend": {"Moon", "Mars", "Jupiter"},   "enemy": {"Venus", "Saturn"}},
    "Moon":    {"friend": {"Sun", "Mercury"},            "enemy": set()},
    "Mars":    {"friend": {"Sun", "Moon", "Jupiter"},    "enemy": {"Mercury"}},
    "Mercury": {"friend": {"Sun", "Venus"},              "enemy": {"Moon"}},
    "Jupiter": {"friend": {"Sun", "Moon", "Mars"},       "enemy": {"Mercury", "Venus"}},
    "Venus":   {"friend": {"Mercury", "Saturn"},         "enemy": {"Sun", "Moon"}},
    "Saturn":  {"friend": {"Mercury", "Venus"},          "enemy": {"Sun", "Moon", "Mars"}},
}


# ----------------------------------------------------------------- helpers
def _clean(s):
    return "".join(c for c in str(s or "").lower() if c.isalnum() or c.isspace()).strip()


def normalize_nakshatra(value):
    """'Uttarabhadra 1st pada' / 'Poosam (Pushya)' -> 'Uttara Bhadrapada' / 'Pushya'."""
    if not value:
        return None
    t = _clean(value)
    for junk in ["1st", "2nd", "3rd", "4th", "1va", "first", "second", "third", "fourth",
                 "pada", "padam", "paada", "paadam", "charana", "charan", "nakshatra",
                 "nakshatram", "star", "1", "2", "3", "4"]:
        t = t.replace(junk, " ")
    t = "".join(c for c in t if not c.isdigit())
    t = " ".join(t.split())
    if not t:
        return None
    if t in NAK_ALIASES:
        return NAK_ALIASES[t]
    for n in NAKSHATRAS:
        if _clean(n[0]) == t:
            return n[0]
    # substring fallback, longest keys first so "uttara" never beats
    # "uttarashada" / "uttarabhadra"
    candidates = [(_clean(n[0]), n[0]) for n in NAKSHATRAS] + list(NAK_ALIASES.items())
    for key, canon in sorted(candidates, key=lambda kv: -len(kv[0])):
        if key and (key in t or t in key):
            return canon
    return None


def normalize_rashi(value):
    """'Dhanur (Sagittarious)' -> 'Dhanu'."""
    if not value:
        return None
    t = _clean(value).replace("rashi", "").replace("raasi", "").replace("rasi", "").strip()
    t = " ".join(t.split())
    if not t:
        return None
    if t in RASHI_ALIASES:
        return RASHI_ALIASES[t]
    for key, canon in RASHI_ALIASES.items():
        if key in t:
            return canon
    return None


def nak_index(name):
    for i, n in enumerate(NAKSHATRAS):
        if n[0] == name:
            return i
    return None


def nak_props(name):
    i = nak_index(name)
    if i is None:
        return None
    n = NAKSHATRAS[i]
    return {"index": i, "name": n[0], "yoni": n[1], "yoni_sex": n[2],
            "gana": n[3], "nadi": n[4]}


# ------------------------------------------------------------------- kootas
def koota_varna(bride_rashi, groom_rashi):
    bv, gv = VARNA_BY_RASHI.get(bride_rashi), VARNA_BY_RASHI.get(groom_rashi)
    if not bv or not gv:
        return 0, "Varna could not be determined"
    ok = VARNA_RANK[gv] >= VARNA_RANK[bv]
    return (1 if ok else 0), f"Groom {gv}, bride {bv}"


def koota_vashya(bride_rashi, groom_rashi):
    bg, gg = VASHYA_BY_RASHI.get(bride_rashi), VASHYA_BY_RASHI.get(groom_rashi)
    if not bg or not gg:
        return 0, "Vashya could not be determined"
    return VASHYA_MATRIX[gg][bg], f"Groom {gg}, bride {bg}"


def koota_tara(bride_nak, groom_nak):
    bi, gi = nak_index(bride_nak), nak_index(groom_nak)
    if bi is None or gi is None:
        return 0, "Tara could not be determined"
    t1 = ((gi - bi) % 27 + 1) % 9 or 9      # bride -> groom
    t2 = ((bi - gi) % 27 + 1) % 9 or 9      # groom -> bride
    bad = {3, 5, 7}
    good = (t1 not in bad) + (t2 not in bad)
    score = {2: 3, 1: 1.5, 0: 0}[good]
    return score, f"Tara {t1} / {t2}"


def koota_yoni(bride_nak, groom_nak):
    bp, gp = nak_props(bride_nak), nak_props(groom_nak)
    if not bp or not gp:
        return 0, "Yoni could not be determined"
    s = YONI_MATRIX[YONI_ORDER.index(gp["yoni"])][YONI_ORDER.index(bp["yoni"])]
    return s, f"Groom {gp['yoni']}, bride {bp['yoni']}"


def koota_graha_maitri(bride_rashi, groom_rashi):
    bl, gl = RASHI_LORD.get(bride_rashi), RASHI_LORD.get(groom_rashi)
    if not bl or not gl:
        return 0, "Graha Maitri could not be determined"
    if bl == gl:
        return 5, f"Both ruled by {bl}"

    def rel(a, b):
        if b in PLANET_FRIENDS[a]["friend"]:
            return "friend"
        if b in PLANET_FRIENDS[a]["enemy"]:
            return "enemy"
        return "neutral"

    r1, r2 = rel(gl, bl), rel(bl, gl)
    pair = {r1, r2}
    if pair == {"friend"}:
        s = 5
    elif pair == {"friend", "neutral"}:
        s = 4
    elif pair == {"neutral"}:
        s = 3
    elif pair == {"friend", "enemy"}:
        s = 1
    elif pair == {"neutral", "enemy"}:
        s = 0.5
    else:
        s = 0
    return s, f"{gl} ({r1}) / {bl} ({r2})"


def koota_gana(bride_nak, groom_nak):
    bp, gp = nak_props(bride_nak), nak_props(groom_nak)
    if not bp or not gp:
        return 0, "Gana could not be determined"
    s = GANA_MATRIX[gp["gana"]][bp["gana"]]
    return s, f"Groom {gp['gana']}, bride {bp['gana']}"


def koota_bhakut(bride_rashi, groom_rashi):
    if bride_rashi not in RASHIS or groom_rashi not in RASHIS:
        return 0, "Bhakut could not be determined"
    bi, gi = RASHIS.index(bride_rashi), RASHIS.index(groom_rashi)
    d1 = (gi - bi) % 12 + 1
    d2 = (bi - gi) % 12 + 1
    pair = {d1, d2}
    if pair in ({6, 8}, {5, 9}, {2, 12}):
        return 0, f"{d1}/{d2} - Bhakut dosha"
    return 7, f"{d1}/{d2}"


def koota_nadi(bride_nak, groom_nak):
    bp, gp = nak_props(bride_nak), nak_props(groom_nak)
    if not bp or not gp:
        return 0, "Nadi could not be determined"
    if bp["nadi"] == gp["nadi"]:
        return 0, f"Both {bp['nadi']} - Nadi dosha"
    return 8, f"Groom {gp['nadi']}, bride {bp['nadi']}"


# ------------------------------------------------------------------- public
class GunaMatchingEngine:
    """36-point Ashtakoota. bride/groom are dicts with 'nakshatra' and 'rashi'."""

    MAX = {"varna": 1, "vashya": 2, "tara": 3, "yoni": 4,
           "graha_maitri": 5, "gana": 6, "bhakut": 7, "nadi": 8}

    def calculate_guna_milan(self, bride, groom):
        b_nak = normalize_nakshatra(bride.get("nakshatra"))
        g_nak = normalize_nakshatra(groom.get("nakshatra"))
        b_ras = normalize_rashi(bride.get("rashi"))
        g_ras = normalize_rashi(groom.get("rashi"))

        results, scores, details = {}, {}, {}
        for key, fn, args in [
            ("varna",        koota_varna,        (b_ras, g_ras)),
            ("vashya",       koota_vashya,       (b_ras, g_ras)),
            ("tara",         koota_tara,         (b_nak, g_nak)),
            ("yoni",         koota_yoni,         (b_nak, g_nak)),
            ("graha_maitri", koota_graha_maitri, (b_ras, g_ras)),
            ("gana",         koota_gana,         (b_nak, g_nak)),
            ("bhakut",       koota_bhakut,       (b_ras, g_ras)),
            ("nadi",         koota_nadi,         (b_nak, g_nak)),
        ]:
            s, note = fn(*args)
            scores[key] = s
            details[key] = {"score": s, "max": self.MAX[key], "note": note}

        total = sum(scores.values())
        missing = []
        if not b_nak:
            missing.append("bride nakshatra")
        if not g_nak:
            missing.append("groom nakshatra")
        if not b_ras:
            missing.append("bride rashi")
        if not g_ras:
            missing.append("groom rashi")

        results = {
            "guna_scores": scores,
            "guna_details": details,
            "total_points": round(total, 1),
            "max_points": 36,
            "percentage": round(total / 36 * 100, 1),
            "interpretation": self.interpret_score(total),
            "resolved": {"bride_nakshatra": b_nak, "groom_nakshatra": g_nak,
                         "bride_rashi": b_ras, "groom_rashi": g_ras},
            "incomplete_data": missing,
        }
        return results

    def interpret_score(self, score):
        if score >= 32:
            return "Excellent Match"
        if score >= 26:
            return "Very Good Match"
        if score >= 18:
            return "Good Match"
        if score >= 12:
            return "Average Match"
        return "Not Recommended"

    def check_doshas(self, bride, groom):
        b_nak = normalize_nakshatra(bride.get("nakshatra"))
        g_nak = normalize_nakshatra(groom.get("nakshatra"))
        b_ras = normalize_rashi(bride.get("rashi"))
        g_ras = normalize_rashi(groom.get("rashi"))

        nadi_s, nadi_note = koota_nadi(b_nak, g_nak)
        bhak_s, bhak_note = koota_bhakut(b_ras, g_ras)
        gana_s, gana_note = koota_gana(b_nak, g_nak)

        b_mang = str(bride.get("manglik") or "").strip().lower() in ("yes", "y", "true", "1")
        g_mang = str(groom.get("manglik") or "").strip().lower() in ("yes", "y", "true", "1")
        b_known = bool(str(bride.get("manglik") or "").strip())
        g_known = bool(str(groom.get("manglik") or "").strip())

        doshas = []
        if b_nak and g_nak and nadi_s == 0:
            doshas.append({"name": "Nadi Dosha", "severity": "High", "detail": nadi_note,
                           "remedy": "Maha Mrityunjaya japa; Nadi dosha nivarana puja. "
                                     "Traditionally cancelled if both share the same rashi "
                                     "with different nakshatras, or the same nakshatra with "
                                     "different padas."})
        if b_ras and g_ras and bhak_s == 0:
            doshas.append({"name": "Bhakut Dosha", "severity": "Medium", "detail": bhak_note,
                           "remedy": "Often cancelled when Graha Maitri scores full points "
                                     "or both rashis share a lord."})
        if b_nak and g_nak and gana_s == 0:
            doshas.append({"name": "Gana Dosha", "severity": "Medium", "detail": gana_note,
                           "remedy": "Reduced when Rashi lords are friendly."})
        if b_mang != g_mang and (b_known and g_known):
            doshas.append({"name": "Manglik Dosha", "severity": "High",
                           "detail": f"Bride {'is' if b_mang else 'is not'} Manglik, "
                                     f"groom {'is' if g_mang else 'is not'} Manglik",
                           "remedy": "Kumbh Vivah, Mangal Shanti puja; verify Mars placement "
                                     "in an actual chart."})

        return {
            "manglik": {"bride": b_mang if b_known else None,
                        "groom": g_mang if g_known else None,
                        "both_manglik": b_mang and g_mang,
                        "compatible": (b_mang == g_mang) if (b_known and g_known) else None,
                        "data_available": b_known and g_known},
            "doshas": doshas,
            "dosha_count": len(doshas),
            "overall": "No major doshas detected" if not doshas
                       else f"{len(doshas)} dosha(s) present",
        }
