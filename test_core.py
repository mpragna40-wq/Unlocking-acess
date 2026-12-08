from app.core.dialogue import DialogueManager
from app.core.eligibility import evaluate
from app.core.profile import extract_rule_based, parse_amount, parse_yes_no
from app.core.retriever import BM25Retriever
from app.core.session import Session


def dm():
    return DialogueManager()


def scheme(dm_, sid):
    return dm_.by_id[sid]


# --- extraction -----------------------------------------------------------
def test_amounts():
    assert parse_amount("2 lakh") == 200_000
    assert parse_amount("1.5 lakhs") == 150_000
    assert parse_amount("50,000") == 50_000
    assert parse_amount("8000 per month") == 96_000
    assert parse_amount("२ लाख") == 200_000


def test_yes_no_multilingual():
    assert parse_yes_no("yes I do") is True
    assert parse_yes_no("ಇಲ್ಲ") is False
    assert parse_yes_no("అవును") is True
    assert parse_yes_no("नहीं") is False
    assert parse_yes_no("maybe") is None


def test_free_text_extraction():
    out = extract_rule_based("I am a 45 year old farmer from a village near Mandya, Karnataka")
    assert out["age"] == 45
    assert out["occupation"] == "farmer"
    assert out["area"] == "rural"
    assert out["state"] == "KA"


def test_woman_is_not_man():
    assert extract_rule_based("I am a woman")["gender"] == "female"
    assert extract_rule_based("I am a man")["gender"] == "male"


def test_native_script():
    out = extract_rule_based("ನಾನು ರೈತ, ನನ್ನ ವಯಸ್ಸು 50")
    assert out["occupation"] == "farmer" and out["age"] == 50


def test_negated_volunteered_fact():
    assert extract_rule_based("I don't have a bank account")["has_bank_account"] is False
    assert extract_rule_based("I have a bank account")["has_bank_account"] is True


def test_expected_field_bare_answer():
    assert extract_rule_based("62", expected="age") == {"age": 62}
    assert extract_rule_based("2", expected="owns_farmland")["owns_farmland"] is False


# --- eligibility ----------------------------------------------------------
def test_three_valued_eligibility():
    d = dm()
    kisan = scheme(d, "pm_kisan")
    assert evaluate(kisan, {}).status == "unknown"
    assert evaluate(kisan, {"occupation": "student"}).status == "ineligible"
    full = {"occupation": "farmer", "owns_farmland": True, "is_income_tax_payer": False}
    assert evaluate(kisan, full).status == "eligible"


def test_any_rule():
    d = dm()
    sui = scheme(d, "stand_up_india")
    base = {"age": 30, "occupation": "entrepreneur"}
    assert evaluate(sui, base).status == "unknown"
    assert evaluate(sui, {**base, "gender": "female"}).status == "eligible"
    assert evaluate(sui, {**base, "gender": "male", "social_category": "general"}).status == "ineligible"
    assert evaluate(sui, {**base, "gender": "male", "social_category": "st"}).status == "eligible"


# --- retrieval ------------------------------------------------------------
def test_retrieval_ranks_relevant_scheme_first():
    d = dm()
    r = BM25Retriever(d.schemes)
    assert r.search("I need money to build a house")[0][0]["id"].startswith("pmay")
    assert r.search("pension for old age")[0][0]["id"] in {"ignoaps", "apy"}
    assert r.match_by_alias("tell me about pm kisan")["id"] == "pm_kisan"
    assert r.match_by_alias("ಗೃಹ ಲಕ್ಷ್ಮಿ ಬಗ್ಗೆ ಹೇಳಿ")["id"] == "gruha_lakshmi"


# --- dialogue -------------------------------------------------------------
def test_farmer_conversation_reaches_pm_kisan():
    d = dm()
    s = Session(id="t1")
    r = d.handle(s, "I am a farmer and I own 2 acres of land")
    turns = 0
    answers = {"is_income_tax_payer": "no", "has_bank_account": "yes", "age": "45",
               "area": "village", "annual_income": "1 lakh", "gender": "man",
               "has_pucca_house": "yes", "state": "Karnataka"}
    while not r.done and turns < 10:
        r = d.handle(s, answers.get(r.expecting, "no"))
        turns += 1
    assert r.done
    eligible = [c["id"] for c in r.schemes if c["status"] == "eligible"]
    assert "pm_kisan" in eligible
    assert turns <= 6  # focused questioning, not a 14-field form


def test_asks_most_useful_question_first():
    d = dm()
    s = Session(id="t2")
    r = d.handle(s, "hello")
    assert r.expecting in {"age", "annual_income", "gender", "area"}


def test_retry_then_skip():
    d = dm()
    s = Session(id="t3")
    first = d.handle(s, "I want a house")
    asked = first.expecting
    again = d.handle(s, "blah")
    assert again.expecting == asked and "Sorry" in again.text
    moved_on = d.handle(s, "blah")
    assert moved_on.expecting != asked


def test_language_switches_on_native_script():
    d = dm()
    s = Session(id="t4")
    r = d.handle(s, "ನಾನು ರೈತ")
    assert r.lang == "kn"
    assert any("ಀ" <= ch <= "೿" for ch in r.text)


def test_restart():
    d = dm()
    s = Session(id="t5")
    d.handle(s, "I am 30 years old")
    d.handle(s, "restart")
    assert s.profile == {}


def test_widens_search_when_focused_schemes_fail():
    d = dm()
    s = Session(id="t6")
    r = d.handle(s, "I am a farmer")
    assert s.candidates == ["pm_kisan"]
    while not r.done and r.expecting != "is_income_tax_payer":
        r = d.handle(s, "yes")
    r = d.handle(s, "yes")  # pays income tax -> PM-KISAN ruled out
    assert not r.done, "should keep looking (e.g. pensions) instead of giving up"
