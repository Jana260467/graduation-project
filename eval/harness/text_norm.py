"""Arabic text normalisation used before WER.

Follows the Open Universal Arabic ASR Leaderboard idea: remove punctuation and
diacritics, unify hamza/madda forms of alef. Latin letters are kept so that
code-switched words (e.g. "O(1)", "hash") still count.

Every step can be switched off (keyword arguments or NormConfig) so the speech
evaluation can report which normalisation it used. The defaults are unchanged
from Week 1, so all existing results stay comparable.

The function only returns a normalised copy: the reference transcript itself is never changed.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass

_DIACRITICS = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
_TATWEEL = "\u0640"
_ALEF_FORMS = re.compile("[\u0622\u0623\u0625\u0671]")  # alef with madda / hamza above / hamza below / wasla -> bare alef
_PUNCT = re.compile(r"[^\w\s]", flags=re.UNICODE)
_SPACES = re.compile(r"\s+")
_ARABIC_DIGITS = str.maketrans("\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669", "0123456789")
UNCLEAR_MARK = "[غير واضح]"  # recording protocol §6: unclear words are marked and excluded from WER


@dataclass(frozen=True)
class NormConfig:
    """Which normalisation steps run before WER (all on by default = the Week 1 behaviour)."""

    remove_diacritics: bool = True
    remove_tatweel: bool = True
    unify_alef: bool = True
    alef_maqsura_to_ya: bool = True
    ta_marbuta_to_ha: bool = True
    arabic_digits_to_latin: bool = True
    remove_punctuation: bool = True
    lowercase: bool = True

    def as_dict(self) -> dict:
        return asdict(self)


DEFAULT_NORM = NormConfig()


def normalize_arabic(text: str, config: NormConfig | None = None, **overrides) -> str:
    cfg = config or DEFAULT_NORM
    if overrides:
        cfg = NormConfig(**{**cfg.as_dict(), **overrides})
    text = unicodedata.normalize("NFKC", text or "")
    if cfg.remove_diacritics:
        text = _DIACRITICS.sub("", text)
    if cfg.remove_tatweel:
        text = text.replace(_TATWEEL, "")
    if cfg.unify_alef:
        text = _ALEF_FORMS.sub("\u0627", text)
    if cfg.alef_maqsura_to_ya:
        text = text.replace("\u0649", "\u064a")  # alef maqsura -> ya
    if cfg.ta_marbuta_to_ha:
        text = text.replace("\u0629", "\u0647")  # ta marbuta -> ha
    if cfg.arabic_digits_to_latin:
        text = text.translate(_ARABIC_DIGITS)
    if cfg.remove_punctuation:
        text = _PUNCT.sub(" ", text)
    if cfg.lowercase:
        text = text.lower()
    return _SPACES.sub(" ", text).strip()


def drop_unclear_marks(text: str) -> str:
    """Remove the protocol's [غير واضح] marker so unclear words are not scored (reference side only)."""
    return _SPACES.sub(" ", (text or "").replace(UNCLEAR_MARK, " ")).strip()
