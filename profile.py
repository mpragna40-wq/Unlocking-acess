"""User-profile fields and rule-based slot extraction.

The rule-based extractor works offline and handles English, transliterated
Hindi/Kannada/Telugu and native-script keywords. When an LLM is configured,
its output is merged on top (see dialogue.py), so this layer is the fallback
that keeps the assistant usable on low-resource deployments.
"""
from __future__ import annotations

import re

FIELD_TYPES: dict[str, str] = {
    "age": "int",
    "gender": "choice",
    "state": "choice",
    "area": "choice",
    "occupation": "choice",
    "annual_income": "int",
    "social_category": "choice",
    "has_bank_account": "bool",
    "is_income_tax_payer": "bool",
    "owns_farmland": "bool",
    "has_lpg_connection": "bool",
    "has_pucca_house": "bool",
    "has_girl_child_under_10": "bool",
    "is_household_head": "bool",
}
FIELD_ORDER = list(FIELD_TYPES)

CHOICES = {
    "gender": {"male", "female"},
    "area": {"rural", "urban"},
    "occupation": {"farmer", "student", "street_vendor", "worker", "entrepreneur", "other"},
    "social_category": {"general", "obc", "sc", "st"},
}

# Native digits -> ASCII (Devanagari, Kannada, Telugu)
_DIGITS = str.maketrans(
    "०१२३४५६७८९" "೦೧೨೩೪೫೬೭೮೯" "౦౧౨౩౪౫౬౭౮౯",
    "0123456789" * 3,
)

YES = {"yes", "yeah", "yep", "yup", "haan", "han", "haa", "ha", "ho", "houdu", "howdu",
       "avunu", "sure", "correct", "right", "हाँ", "हां", "हा", "ಹೌದು", "ಹೂಂ", "అవును", "ఔను", "1"}
NO = {"no", "nope", "nahi", "nahin", "nai", "illa", "ledu", "kaadu", "नहीं", "नही", "ना",
      "ಇಲ್ಲ", "ಇಲ್ಲಾ", "లేదు", "కాదు", "2"}
NEGATIONS = r"(?:no|not|don'?t|doesn'?t|without|never|nahi|nahin|illa|ledu|नहीं|ಇಲ್ಲ|లేదు)"

GENDER_WORDS = {
    "female": ["female", "woman", "women", "lady", "mahila", "aurat", "stree",
               "महिला", "औरत", "स्त्री", "ಮಹಿಳೆ", "ಹೆಣ್ಣು", "ಸ್ತ್ರೀ", "స్త్రీ", "మహిళ"],
    "male": ["male", "man", "gent", "purush", "aadmi",
             "पुरुष", "आदमी", "ಪುರುಷ", "ಗಂಡು", "పురుషుడు"],
}
AREA_WORDS = {
    "rural": ["village", "rural", "gaon", "gaav", "gram", "halli",
              "गांव", "गाँव", "ग्रामीण", "ಹಳ್ಳಿ", "ಗ್ರಾಮ", "గ్రామం", "పల్లె"],
    "urban": ["city", "town", "urban", "shahar", "nagar", "metro",
              "शहर", "नगर", "ಪಟ್ಟಣ", "ನಗರ", "పట్టణం", "నగరం"],
}
# Order matters: "street vendor" must win over generic "business/vyapari".
OCCUPATION_WORDS = [
    ("street_vendor", ["street vendor", "vendor", "hawker", "thela", "thelewala", "pushcart",
                       "रेहड़ी", "ठेला", "ಬೀದಿ ವ್ಯಾಪಾರಿ", "వీధి వ్యాపారి"]),
    ("farmer", ["farmer", "farming", "kisan", "kisaan", "raita", "raitha", "agriculture",
                "किसान", "खेती", "ರೈತ", "ಕೃಷಿ", "రైతు", "వ్యవసాయం"]),
    ("student", ["student", "studying", "college", "vidyarthi",
                 "छात्र", "विद्यार्थी", "ವಿದ್ಯಾರ್ಥಿ", "విద్యార్థి"]),
    ("worker", ["labour", "labourer", "laborer", "worker", "daily wage", "coolie", "kooli",
                "mazdoor", "मज़दूर", "मजदूर", "ಕೂಲಿ", "కూలీ"]),
    ("entrepreneur", ["business", "entrepreneur", "own shop", "startup", "vyapar",
                      "व्यापार", "व्यवसाय", "ಉದ್ಯಮ", "ವ್ಯಾಪಾರ", "వ్యాపారం"]),
    ("other", ["unemployed", "homemaker", "housewife", "retired", "गृहिणी", "ಗೃಹಿಣಿ", "గృహిణి"]),
]
STATE_WORDS = {
    "KA": ["karnataka", "bangalore", "bengaluru", "mysore", "mysuru", "hubli", "mangalore",
           "कर्नाटक", "ಕರ್ನಾಟಕ", "ಬೆಂಗಳೂರು", "కర్ణాటక"],
    "AP": ["andhra", "vijayawada", "visakhapatnam", "vizag", "आंध्र", "ಆಂಧ್ರ", "ఆంధ్ర"],
    "TG": ["telangana", "hyderabad", "warangal", "तेलंगाना", "ತೆಲಂಗಾಣ", "తెలంగాణ", "హైదరాబాద్"],
    "TN": ["tamil nadu", "tamilnadu", "chennai", "तमिलनाडु", "ತಮಿಳುನಾಡು", "తమిళనాడు"],
    "KL": ["kerala", "केरल", "ಕೇರಳ", "కేరళ"],
    "MH": ["maharashtra", "mumbai", "pune", "महाराष्ट्र", "ಮಹಾರಾಷ್ಟ್ರ", "మహారాష్ట్ర"],
    "UP": ["uttar pradesh", "lucknow", "उत्तर प्रदेश"],
    "BR": ["bihar", "patna", "बिहार"],
    "DL": ["delhi", "दिल्ली"],
    "WB": ["west bengal", "kolkata", "पश्चिम बंगाल"],
    "RJ": ["rajasthan", "jaipur", "राजस्थान"],
    "GJ": ["gujarat", "ahmedabad", "गुजरात"],
    "MP": ["madhya pradesh", "bhopal", "मध्य प्रदेश"],
    "OD": ["odisha", "orissa", "bhubaneswar", "ओडिशा"],
}
CATEGORY_WORDS = {
    "sc": [r"\bsc\b", "scheduled caste", "dalit", "एससी", "अनुसूचित जाति", "ಎಸ್‌ಸಿ", "ಎಸ್ಸಿ",
           "ಪರಿಶಿಷ್ಟ ಜಾತಿ", "ఎస్సీ"],
    "st": [r"\bst\b", "scheduled tribe", "adivasi", "tribal", "एसटी", "अनुसूचित जनजाति",
           "ಎಸ್‌ಟಿ", "ಎಸ್ಟಿ", "ಪರಿಶಿಷ್ಟ ಪಂಗಡ", "ఎస్టీ"],
    "obc": [r"\bobc\b", "backward", "ओबीसी", "ಒಬಿಸಿ", "ఓబీసీ"],
    "general": [r"\bgeneral\b", r"\bgen\b", r"\bopen\b", "सामान्य", "ಸಾಮಾನ್ಯ", "జనరల్"],
}

_AMOUNT_UNITS = {
    "lakh": 100_000, "lakhs": 100_000, "lac": 100_000, "lacs": 100_000, "l": 100_000,
    "लाख": 100_000, "ಲಕ್ಷ": 100_000, "లక్ష": 100_000, "లక్షలు": 100_000,
    "thousand": 1_000, "k": 1_000, "हज़ार": 1_000, "हजार": 1_000, "ಸಾವಿರ": 1_000,
    "వేలు": 1_000, "వెయ్యి": 1_000,
    "crore": 10_000_000, "cr": 10_000_000, "करोड़": 10_000_000,
}
_UNIT_RE = "|".join(sorted((re.escape(u) for u in _AMOUNT_UNITS), key=len, reverse=True))
_AMOUNT_RE = re.compile(rf"(\d+(?:\.\d+)?)\s*({_UNIT_RE})?(?![\w])", re.IGNORECASE)
_MONTHLY_RE = re.compile(r"month|monthly|per month|mahina|mahine|महीन|ತಿಂಗಳ|నెల", re.IGNORECASE)
_AGE_RE = re.compile(
    r"(\d{1,3})\s*(?:years?|yrs?|saal|sal|varsha|वर्ष|साल|ವರ್ಷ|ಏళ్ల|సంవత్సర\w*|ఏళ్ళు|ఏళ్లు)"
    r"|(?:age|aged|i am|i'm|umar|umr|vayassu|వయస్సు|ವಯಸ್ಸು|उम्र)\D{0,10}(\d{1,3})",
    re.IGNORECASE,
)
_INCOME_HINT = re.compile(r"income|earn|salary|kamai|aay|aamdani|आय|कमाई|ಆದಾಯ|ಸಂಬಳ|ఆదాయం|జీతం",
                          re.IGNORECASE)


def normalize_text(text: str) -> str:
    return (text or "").translate(_DIGITS).strip()


def _contains(text: str, word: str) -> bool:
    if word.startswith(r"\b"):
        return re.search(word, text, re.IGNORECASE) is not None
    if word.isascii():
        return re.search(rf"(?<![\w]){re.escape(word)}(?![\w])", text, re.IGNORECASE) is not None
    return word in text


def _match_map(text: str, mapping) -> str | None:
    items = mapping.items() if isinstance(mapping, dict) else mapping
    for value, words in items:
        if any(_contains(text, w) for w in words):
            return value
    return None


def parse_amount(text: str) -> int | None:
    text = normalize_text(text).replace(",", "")
    m = _AMOUNT_RE.search(text)
    if not m:
        return None
    value = float(m.group(1)) * _AMOUNT_UNITS.get((m.group(2) or "").lower(), 1)
    if _MONTHLY_RE.search(text):
        value *= 12
    return int(value)


def parse_yes_no(text: str) -> bool | None:
    tokens = re.findall(r"[\w'\u0900-\u0DFF]+", normalize_text(text).lower())
    if not tokens:
        return None
    if any(t in NO for t in tokens):
        return False
    if any(t in YES for t in tokens):
        return True
    return None


def _negated_mention(text: str, pattern: str) -> bool | None:
    """True if `pattern` is mentioned positively, False if negated, None if absent."""
    m = re.search(pattern, text, re.IGNORECASE)
    if not m:
        return None
    window = text[max(0, m.start() - 25): m.end() + 15]
    return not re.search(NEGATIONS, window, re.IGNORECASE)


def extract_rule_based(text: str, expected: str | None = None) -> dict:
    """Pull whatever profile facts we can from one utterance."""
    text = normalize_text(text)
    low = text.lower()
    out: dict = {}

    m = _AGE_RE.search(low)
    if m:
        age = int(m.group(1) or m.group(2))
        if 0 < age < 120:
            out["age"] = age

    if _INCOME_HINT.search(low) or expected == "annual_income":
        amount = parse_amount(low)
        if amount is not None and amount != out.get("age"):
            out["annual_income"] = amount

    if expected == "age" and "age" not in out:
        nums = re.findall(r"\d{1,3}", low)
        if nums and 0 < int(nums[0]) < 120:
            out["age"] = int(nums[0])

    for field, mapping in (("gender", GENDER_WORDS), ("area", AREA_WORDS),
                           ("occupation", OCCUPATION_WORDS), ("state", STATE_WORDS)):
        value = _match_map(low, mapping)
        if value:
            out[field] = value

    if expected == "social_category" or re.search(r"category|caste|jati|जाति|ಜಾತಿ|కులం", low):
        value = _match_map(low, CATEGORY_WORDS)
        if value:
            out["social_category"] = value

    # Facts users often volunteer without being asked.
    volunteered = {
        "has_bank_account": r"bank account|बैंक खाता|ಬ್ಯಾಂಕ್ ಖಾತೆ|బ్యాంక్ ఖాతా",
        "is_income_tax_payer": r"income tax|aaykar|आयकर|ಆದಾಯ ತೆರಿಗೆ|ఆదాయపు పన్ను",
        "owns_farmland": r"(?:own|my|have)\s+(?:\w+\s+)?(?:land|acre|farm)|ज़मीन|जमीन|ಜಮೀನು|ಭೂಮಿ|భూమి",
        "has_lpg_connection": r"lpg|gas connection|gas cylinder|गैस|ಗ್ಯಾಸ್|గ్యాస్",
        "has_pucca_house": r"pucca house|own house|पक्का|ಪಕ್ಕಾ|పక్కా",
    }
    for field, pattern in volunteered.items():
        if field == expected:
            continue
        value = _negated_mention(low, pattern)
        if value is not None:
            out[field] = value
    if re.search(r"homeless|kutcha|kachha|kaccha|कच्चा|ಗುಡಿಸಲು|గుడిసె", low):
        out["has_pucca_house"] = False

    if expected and FIELD_TYPES.get(expected) == "bool":
        yn = parse_yes_no(low)
        if yn is not None:
            out[expected] = yn

    return out


def coerce(field: str, value):
    """Validate a value (e.g. from the LLM). Returns None if invalid."""
    kind = FIELD_TYPES.get(field)
    if kind is None or value is None:
        return None
    try:
        if kind == "int":
            v = int(float(value))
            return v if v >= 0 else None
        if kind == "bool":
            if isinstance(value, bool):
                return value
            return parse_yes_no(str(value))
        if kind == "choice":
            v = str(value).strip()
            if field == "state":
                return v.upper() if len(v) == 2 else _match_map(v.lower(), STATE_WORDS)
            v = v.lower().replace(" ", "_")
            return v if v in CHOICES[field] else None
    except (TypeError, ValueError):
        return None
    return None
