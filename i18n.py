"""Prompts in English, Hindi, Kannada and Telugu."""
from __future__ import annotations

LANGS = {"en": "English", "hi": "Hindi", "kn": "Kannada", "te": "Telugu"}
# Locale codes for IVR speech recognition / <Say>
LOCALES = {"en": "en-IN", "hi": "hi-IN", "kn": "kn-IN", "te": "te-IN"}

QUESTIONS = {
    "age": {
        "en": "How old are you?",
        "hi": "आपकी उम्र कितनी है?",
        "kn": "ನಿಮ್ಮ ವಯಸ್ಸು ಎಷ್ಟು?",
        "te": "మీ వయస్సు ఎంత?",
    },
    "gender": {
        "en": "Are you a man or a woman?",
        "hi": "आप पुरुष हैं या महिला?",
        "kn": "ನೀವು ಪುರುಷರೇ ಅಥವಾ ಮಹಿಳೆಯೇ?",
        "te": "మీరు పురుషుడా లేదా స్త్రీనా?",
    },
    "state": {
        "en": "Which state do you live in?",
        "hi": "आप किस राज्य में रहते हैं?",
        "kn": "ನೀವು ಯಾವ ರಾಜ್ಯದಲ್ಲಿ ವಾಸಿಸುತ್ತೀರಿ?",
        "te": "మీరు ఏ రాష్ట్రంలో నివసిస్తున్నారు?",
    },
    "area": {
        "en": "Do you live in a village or in a town or city?",
        "hi": "आप गाँव में रहते हैं या शहर में?",
        "kn": "ನೀವು ಹಳ್ಳಿಯಲ್ಲಿ ವಾಸಿಸುತ್ತೀರಾ ಅಥವಾ ನಗರದಲ್ಲಿ?",
        "te": "మీరు గ్రామంలో ఉంటారా లేదా పట్టణంలోనా?",
    },
    "occupation": {
        "en": "What work do you do? For example farmer, student, daily-wage worker, street vendor or business.",
        "hi": "आप क्या काम करते हैं? जैसे किसान, छात्र, मज़दूर, रेहड़ी विक्रेता या व्यापार।",
        "kn": "ನೀವು ಯಾವ ಕೆಲಸ ಮಾಡುತ್ತೀರಿ? ಉದಾಹರಣೆಗೆ ರೈತ, ವಿದ್ಯಾರ್ಥಿ, ಕೂಲಿ, ಬೀದಿ ವ್ಯಾಪಾರಿ ಅಥವಾ ಉದ್ಯಮ.",
        "te": "మీరు ఏ పని చేస్తారు? ఉదాహరణకు రైతు, విద్యార్థి, కూలీ, వీధి వ్యాపారి లేదా వ్యాపారం.",
    },
    "annual_income": {
        "en": "Roughly, what is your family's total income in a year?",
        "hi": "आपके परिवार की सालाना आय लगभग कितनी है?",
        "kn": "ನಿಮ್ಮ ಕುಟುಂಬದ ವಾರ್ಷಿಕ ಆದಾಯ ಸುಮಾರು ಎಷ್ಟು?",
        "te": "మీ కుటుంబ వార్షిక ఆదాయం సుమారు ఎంత?",
    },
    "social_category": {
        "en": "Which category do you belong to: General, OBC, SC or ST?",
        "hi": "आपकी श्रेणी क्या है: सामान्य, ओबीसी, एससी या एसटी?",
        "kn": "ನಿಮ್ಮ ವರ್ಗ ಯಾವುದು: ಸಾಮಾನ್ಯ, ಒಬಿಸಿ, ಎಸ್‌ಸಿ ಅಥವಾ ಎಸ್‌ಟಿ?",
        "te": "మీ వర్గం ఏది: జనరల్, ఓబీసీ, ఎస్సీ లేదా ఎస్టీ?",
    },
    "has_bank_account": {
        "en": "Do you have a bank account?",
        "hi": "क्या आपका बैंक खाता है?",
        "kn": "ನಿಮಗೆ ಬ್ಯಾಂಕ್ ಖಾತೆ ಇದೆಯೇ?",
        "te": "మీకు బ్యాంక్ ఖాతా ఉందా?",
    },
    "is_income_tax_payer": {
        "en": "Does anyone in your family pay income tax?",
        "hi": "क्या आपके परिवार में कोई आयकर भरता है?",
        "kn": "ನಿಮ್ಮ ಕುಟುಂಬದಲ್ಲಿ ಯಾರಾದರೂ ಆದಾಯ ತೆರಿಗೆ ಪಾವತಿಸುತ್ತಾರೆಯೇ?",
        "te": "మీ కుటుంబంలో ఎవరైనా ఆదాయపు పన్ను కడతారా?",
    },
    "owns_farmland": {
        "en": "Do you own farm land in your name?",
        "hi": "क्या आपके नाम पर खेती की ज़मीन है?",
        "kn": "ನಿಮ್ಮ ಹೆಸರಿನಲ್ಲಿ ಕೃಷಿ ಭೂಮಿ ಇದೆಯೇ?",
        "te": "మీ పేరు మీద వ్యవసాయ భూమి ఉందా?",
    },
    "has_lpg_connection": {
        "en": "Does your household already have an LPG gas connection?",
        "hi": "क्या आपके घर में पहले से एलपीजी गैस कनेक्शन है?",
        "kn": "ನಿಮ್ಮ ಮನೆಯಲ್ಲಿ ಈಗಾಗಲೇ ಎಲ್‌ಪಿಜಿ ಗ್ಯಾಸ್ ಸಂಪರ್ಕ ಇದೆಯೇ?",
        "te": "మీ ఇంట్లో ఇప్పటికే ఎల్‌పీజీ గ్యాస్ కనెక్షన్ ఉందా?",
    },
    "has_pucca_house": {
        "en": "Does your family own a pucca, permanent house?",
        "hi": "क्या आपके परिवार के पास पक्का मकान है?",
        "kn": "ನಿಮ್ಮ ಕುಟುಂಬಕ್ಕೆ ಸ್ವಂತ ಪಕ್ಕಾ ಮನೆ ಇದೆಯೇ?",
        "te": "మీ కుటుంబానికి సొంత పక్కా ఇల్లు ఉందా?",
    },
    "has_girl_child_under_10": {
        "en": "Do you have a daughter below 10 years of age?",
        "hi": "क्या आपकी 10 साल से कम उम्र की बेटी है?",
        "kn": "ನಿಮಗೆ 10 ವರ್ಷಕ್ಕಿಂತ ಕಡಿಮೆ ವಯಸ್ಸಿನ ಮಗಳು ಇದ್ದಾಳೆಯೇ?",
        "te": "మీకు 10 సంవత్సరాల లోపు కుమార్తె ఉందా?",
    },
    "is_household_head": {
        "en": "Are you the head of your household on the ration card?",
        "hi": "क्या राशन कार्ड पर आप परिवार की मुखिया हैं?",
        "kn": "ಪಡಿತರ ಚೀಟಿಯ ಪ್ರಕಾರ ನೀವು ಕುಟುಂಬದ ಮುಖ್ಯಸ್ಥರೇ?",
        "te": "రేషన్ కార్డు ప్రకారం మీరు కుటుంబ పెద్దా?",
    },
}

MESSAGES = {
    "greeting": {
        "en": "Namaste! I can help you find government welfare schemes you may be eligible for. Tell me a little about yourself, or what kind of help you need.",
        "hi": "नमस्ते! मैं आपको उन सरकारी योजनाओं को खोजने में मदद कर सकता हूँ जिनके लिए आप पात्र हो सकते हैं। अपने बारे में या आपको किस तरह की मदद चाहिए, थोड़ा बताइए।",
        "kn": "ನಮಸ್ಕಾರ! ನೀವು ಅರ್ಹರಾಗಿರಬಹುದಾದ ಸರ್ಕಾರಿ ಯೋಜನೆಗಳನ್ನು ಹುಡುಕಲು ನಾನು ಸಹಾಯ ಮಾಡುತ್ತೇನೆ. ನಿಮ್ಮ ಬಗ್ಗೆ ಅಥವಾ ನಿಮಗೆ ಬೇಕಾದ ಸಹಾಯದ ಬಗ್ಗೆ ಸ್ವಲ್ಪ ಹೇಳಿ.",
        "te": "నమస్కారం! మీరు అర్హులైన ప్రభుత్వ పథకాలను కనుగొనడంలో నేను సహాయం చేస్తాను. మీ గురించి లేదా మీకు కావలసిన సహాయం గురించి కొంచెం చెప్పండి.",
    },
    "didnt_catch": {
        "en": "Sorry, I didn't catch that.",
        "hi": "माफ़ कीजिए, मैं समझ नहीं पाया।",
        "kn": "ಕ್ಷಮಿಸಿ, ನನಗೆ ಅರ್ಥವಾಗಲಿಲ್ಲ.",
        "te": "క్షమించండి, నాకు అర్థం కాలేదు.",
    },
    "results_header": {
        "en": "Based on what you told me, you may be eligible for:",
        "hi": "आपकी जानकारी के आधार पर, आप इन योजनाओं के लिए पात्र हो सकते हैं:",
        "kn": "ನೀವು ನೀಡಿದ ಮಾಹಿತಿಯ ಪ್ರಕಾರ, ನೀವು ಈ ಯೋಜನೆಗಳಿಗೆ ಅರ್ಹರಾಗಿರಬಹುದು:",
        "te": "మీరు చెప్పిన వివరాల ప్రకారం, మీరు ఈ పథకాలకు అర్హులు కావచ్చు:",
    },
    "possibly_header": {
        "en": "You might also qualify for (needs more checks):",
        "hi": "इनके लिए भी आप पात्र हो सकते हैं (और जाँच ज़रूरी):",
        "kn": "ಇವುಗಳಿಗೂ ನೀವು ಅರ್ಹರಾಗಿರಬಹುದು (ಇನ್ನಷ್ಟು ಪರಿಶೀಲನೆ ಬೇಕು):",
        "te": "వీటికి కూడా మీరు అర్హులు కావచ్చు (మరింత తనిఖీ అవసరం):",
    },
    "none_found": {
        "en": "I couldn't find a matching scheme with these details. You can visit your nearest Common Service Centre for help.",
        "hi": "इन जानकारियों से कोई योजना नहीं मिली। मदद के लिए अपने नज़दीकी कॉमन सर्विस सेंटर जाएँ।",
        "kn": "ಈ ಮಾಹಿತಿಗೆ ಹೊಂದುವ ಯೋಜನೆ ಸಿಗಲಿಲ್ಲ. ಸಹಾಯಕ್ಕಾಗಿ ಹತ್ತಿರದ ಸಾಮಾನ್ಯ ಸೇವಾ ಕೇಂದ್ರಕ್ಕೆ ಭೇಟಿ ನೀಡಿ.",
        "te": "ఈ వివరాలకు సరిపోయే పథకం దొరకలేదు. సహాయం కోసం దగ్గరలోని కామన్ సర్వీస్ సెంటర్‌ను సందర్శించండి.",
    },
    "follow_up": {
        "en": "Say the name of a scheme to hear how to apply, or say 'restart' to begin again.",
        "hi": "आवेदन कैसे करें जानने के लिए योजना का नाम बोलिए, या फिर से शुरू करने के लिए 'restart' बोलिए।",
        "kn": "ಅರ್ಜಿ ಹೇಗೆ ಸಲ್ಲಿಸಬೇಕು ಎಂದು ತಿಳಿಯಲು ಯೋಜನೆಯ ಹೆಸರು ಹೇಳಿ, ಅಥವಾ ಮತ್ತೆ ಪ್ರಾರಂಭಿಸಲು 'restart' ಎನ್ನಿ.",
        "te": "ఎలా దరఖాస్తు చేయాలో తెలుసుకోవడానికి పథకం పేరు చెప్పండి, లేదా మళ్లీ ప్రారంభించడానికి 'restart' అనండి.",
    },
    "apply": {"en": "How to apply", "hi": "आवेदन कैसे करें", "kn": "ಅರ್ಜಿ ಸಲ್ಲಿಸುವುದು ಹೇಗೆ", "te": "దరఖాస్తు విధానం"},
    "documents": {"en": "Documents", "hi": "दस्तावेज़", "kn": "ದಾಖಲೆಗಳು", "te": "పత్రాలు"},
    "disclaimer": {
        "en": "Please confirm eligibility on the official portal before applying.",
        "hi": "आवेदन से पहले आधिकारिक पोर्टल पर पात्रता की पुष्टि करें।",
        "kn": "ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಮೊದಲು ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಅರ್ಹತೆಯನ್ನು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
        "te": "దరఖాస్తు చేసే ముందు అధికారిక పోర్టల్‌లో అర్హతను నిర్ధారించుకోండి.",
    },
    "goodbye": {
        "en": "Thank you for calling. Goodbye!",
        "hi": "कॉल करने के लिए धन्यवाद। नमस्ते!",
        "kn": "ಕರೆ ಮಾಡಿದ್ದಕ್ಕೆ ಧನ್ಯವಾದಗಳು. ನಮಸ್ಕಾರ!",
        "te": "కాల్ చేసినందుకు ధన్యవాదాలు. నమస్కారం!",
    },
    "dtmf_hint": {
        "en": "You can also press 1 for yes or 2 for no.",
        "hi": "हाँ के लिए 1 और नहीं के लिए 2 भी दबा सकते हैं।",
        "kn": "ಹೌದು ಎಂದರೆ 1, ಇಲ್ಲ ಎಂದರೆ 2 ಒತ್ತಬಹುದು.",
        "te": "అవును కోసం 1, లేదు కోసం 2 నొక్కవచ్చు.",
    },
    "dtmf_number_hint": {
        "en": "You can also type the number and press hash.",
        "hi": "आप नंबर दबाकर हैश भी दबा सकते हैं।",
        "kn": "ಸಂಖ್ಯೆಯನ್ನು ಒತ್ತಿ ನಂತರ ಹ್ಯಾಶ್ ಒತ್ತಬಹುದು.",
        "te": "సంఖ్యను నొక్కి తర్వాత హాష్ నొక్కవచ్చు.",
    },
}

LANGUAGE_MENU = [
    ("en", "For English, press 1."),
    ("hi", "हिंदी के लिए 2 दबाएँ।"),
    ("kn", "ಕನ್ನಡಕ್ಕಾಗಿ 3 ಒತ್ತಿ."),
    ("te", "తెలుగు కోసం 4 నొక్కండి."),
]


def t(key: str, lang: str) -> str:
    table = QUESTIONS.get(key) or MESSAGES[key]
    return table.get(lang) or table["en"]


def detect_script(text: str) -> str | None:
    """Guess the language from the script used (good enough for routing)."""
    for ch in text or "":
        o = ord(ch)
        if 0x0900 <= o <= 0x097F:
            return "hi"
        if 0x0C80 <= o <= 0x0CFF:
            return "kn"
        if 0x0C00 <= o <= 0x0C7F:
            return "te"
    return None
