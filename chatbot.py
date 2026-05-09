import json
import re
from googletrans import Translator

translator = Translator()

# =========================
# LOAD DATA
# =========================
with open("legal_data.json", "r", encoding="utf-8") as file:
    legal_data = json.load(file)


# =========================
# STOPWORDS (ignored during scoring)
# =========================

STOPWORDS = {
    "the", "for", "and", "what", "is", "are", "how", "can", "do",
    "does", "a", "an", "of", "in", "to", "my", "me", "i", "you",
    "it", "this", "that", "with", "about", "get", "have", "has",
    "will", "would", "could", "should", "who", "when", "where",
    "people", "person", "someone", "man", "woman", "rules", "law",
    "legal", "rights", "right", "case", "question",
}


# =========================
# LANGUAGE DETECTION
# =========================

def is_arabic_text(text: str) -> bool:
    return sum(1 for c in text if "\u0600" <= c <= "\u06FF") > 0


# =========================
# PRIMARY MATCHING: keywords from JSON
# Arabic and English both use the same logic —
# read keywords from the JSON, match longest first.
# =========================

def _find_by_arabic_keywords(text: str) -> dict | None:
    for item in legal_data:
        keywords = sorted(item.get("arabic_keywords", []), key=len, reverse=True)
        for keyword in keywords:
            if keyword in text:
                return item
    return None


def _find_by_english_keywords(text: str) -> dict | None:
    lowered = text.lower()
    for item in legal_data:
        keywords = sorted(item.get("english_keywords", []), key=len, reverse=True)
        for keyword in keywords:
            # Whole-word match to avoid partial hits
            if re.search(r'\b' + re.escape(keyword.lower()) + r'\b', lowered):
                return item
    return None


# =========================
# FALLBACK: KEYWORD SCORING
# Used when both direct maps find nothing.
# =========================

def _translate_to_english(text: str) -> str:
    try:
        return translator.translate(text, src="ar", dest="en").text
    except Exception:
        return text


def _score_item(item: dict, query_words: list[str]) -> int:
    searchable = " ".join([
        item.get("title", ""),
        item.get("category", ""),
        item.get("description", ""),
        " ".join(item.get("examples_use_cases", [])),
        " ".join(item.get("key_articles_rules", [])),
        " ".join(item.get("arabic_keywords", [])),
        " ".join(item.get("english_keywords", [])),
    ]).lower()

    score = 0
    for word in query_words:
        word = word.strip().lower()
        if len(word) < 4 or word in STOPWORDS:
            continue
        if word in searchable:
            score += 2
        elif any(word in token for token in searchable.split()):
            score += 1
    return score


def _find_by_keyword_score(query_en: str) -> dict | None:
    query_words = [w for w in query_en.lower().split()
                   if len(w) >= 4 and w not in STOPWORDS]
    if not query_words:
        return None

    best_match = None
    highest_score = 0
    for item in legal_data:
        score = _score_item(item, query_words)
        if score > highest_score:
            highest_score = score
            best_match = item

    return best_match if highest_score >= 2 else None


# =========================
# RESPONSE FORMATTING
# =========================

def _format_english(item: dict) -> str:
    examples = "\n".join(f"  • {e}" for e in item.get("examples_use_cases", []))
    rules    = "\n".join(f"  • {r}" for r in item.get("key_articles_rules", []))
    notes    = "\n".join(f"  • {n}" for n in item.get("notes_exceptions", []))

    parts = [f" {item.get('title', '')}",
             f" Description:\n{item.get('description', '')}"]
    if examples: parts.append(f" Examples:\n{examples}")
    if rules:    parts.append(f" Key Rules:\n{rules}")
    if notes:    parts.append(f" Notes:\n{notes}")
    return "\n\n".join(parts)


def _format_arabic(item: dict) -> str:
    en_text = _format_english(item)
    try:
        return translator.translate(en_text, src="en", dest="ar").text
    except Exception:
        return en_text


# =========================
# MAIN ENTRY POINT
# =========================

def get_response(user_input: str) -> str:
    if not user_input or not user_input.strip():
        return "يرجى كتابة سؤالك القانوني." if is_arabic_text(user_input or "") \
               else "Please type your legal question."

    user_is_arabic = is_arabic_text(user_input)

    # Step 1: Direct keyword match from JSON
    if user_is_arabic:
        match = _find_by_arabic_keywords(user_input)
    else:
        match = _find_by_english_keywords(user_input)

    # Step 2: Translate + keyword score (fallback)
    if match is None:
        query_en = _translate_to_english(user_input) if user_is_arabic else user_input
        match = _find_by_keyword_score(query_en)

    # Step 3: No result
    if match is None:
        if user_is_arabic:
            return (
                "عذراً، لم أجد إجابة مناسبة. حاول إعادة الصياغة أو اسأل عن موضوع "
                "قانوني محدد مثل: الزواج، الطلاق، العقود، الشركات..."
            )
        return (
            "Sorry, I could not find a suitable answer. "
            "Try asking about: marriage, divorce, contracts, company law, labor rights..."
        )

    return _format_arabic(match) if user_is_arabic else _format_english(match)