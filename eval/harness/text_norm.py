"""Arabic text normalisation used before WER.

Follows the Open Universal Arabic ASR Leaderboard idea: remove punctuation and
diacritics, unify hamza/madda forms of alef. Latin letters are kept so that
code-switched words (e.g. "O(1)", "hash") still count.
"""
import re
import unicodedata

_DIACRITICS = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭ]")
_TATWEEL = "ـ"
_ALEF_FORMS = re.compile(r"[آأإٱ]")  # آ أ إ ٱ -> ا
_PUNCT = re.compile(r"[^\w\s]", flags=re.UNICODE)
_SPACES = re.compile(r"\s+")
_ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def normalize_arabic(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = _DIACRITICS.sub("", text).replace(_TATWEEL, "")
    text = _ALEF_FORMS.sub("ا", text)
    text = text.replace("ى", "ي")  # ى -> ي
    text = text.replace("ة", "ه")  # ة -> ه
    text = text.translate(_ARABIC_DIGITS)
    text = _PUNCT.sub(" ", text).lower()
    return _SPACES.sub(" ", text).strip()
