"""GroundCheck engine.

Checks whether each sentence of an AI answer is supported by the source
documents it claims to be based on. Pure standard library: TF-IDF cosine
similarity, content word coverage, number checking and negation checking.
No model download, no API key, no network call.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field

STOPWORDS = set(
    """a an the and or but if then else when at by for with about into through
    after over between out against during without before under around among
    is are was were be been being have has had do does did will would shall
    should can could may might must of to in on as it its this that these
    those i you he she we they them his her their our your my me him us
    not no nor so than too very just also from up down""".split()
)

NEGATIONS = {"not", "no", "never", "none", "cannot", "without", "fails",
             "failed", "unable", "denied", "refused", "excluded"}

_TOKEN = re.compile(r"[^\W_]+(?:\.\d+)?", re.UNICODE)
_NUMBER = re.compile(r"\d+(?:[.,]\d+)?%?")
_SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])")
_ABBREV = ("e.g.", "i.e.", "Dr.", "Mr.", "Mrs.", "Ms.", "Prof.", "Fig.", "vs.")


def split_sentences(text: str) -> list[str]:
    text = " ".join((text or "").split())
    if not text:
        return []
    protected = text
    for i, abbr in enumerate(_ABBREV):
        protected = protected.replace(abbr, abbr.replace(".", f"\x00{i}\x00"))
    parts = _SENTENCE.split(protected)
    out = []
    for part in parts:
        for i, abbr in enumerate(_ABBREV):
            part = part.replace(abbr.replace(".", f"\x00{i}\x00"), abbr)
        part = part.strip()
        if len(part) >= 12:
            out.append(part)
    return out


def tokens(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN.findall(text or "")]


def content_tokens(text: str) -> list[str]:
    return [t for t in tokens(text) if t not in STOPWORDS and len(t) > 1]


def numbers_in(text: str) -> list[str]:
    found = []
    for raw in _NUMBER.findall(text or ""):
        cleaned = raw.rstrip("%").replace(",", "")
        try:
            value = float(cleaned)
        except ValueError:
            continue
        found.append(str(int(value)) if value == int(value) else str(value))
    return found


@dataclass
class Evidence:
    doc: str
    text: str
    index: int


@dataclass
class ClaimResult:
    claim: str
    verdict: str
    score: float
    cosine: float
    coverage: float
    evidence: str
    evidence_doc: str
    missing_numbers: list[str] = field(default_factory=list)
    unsupported_words: list[str] = field(default_factory=list)
    negation_mismatch: bool = False
    reason: str = ""


def _idf(documents: list[list[str]]) -> dict[str, float]:
    n = max(len(documents), 1)
    df: Counter[str] = Counter()
    for doc in documents:
        df.update(set(doc))
    return {term: math.log((n + 1) / (count + 1)) + 1.0
            for term, count in df.items()}


def _vector(terms: list[str], idf: dict[str, float]) -> dict[str, float]:
    counts = Counter(terms)
    vec = {t: (1 + math.log(c)) * idf.get(t, 1.0) for t, c in counts.items()}
    norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
    return {t: v / norm for t, v in vec.items()}


def _cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(t, 0.0) for t, v in a.items())


def chunk_sources(sources: list[dict]) -> list[Evidence]:
    """Split each source into sentence sized evidence units.

    Adjacent sentence pairs are added as extra units, because a claim often
    combines a fact from one sentence with a condition from the next.
    """
    units: list[Evidence] = []
    for source in sources:
        title = str(source.get("title") or "Source")
        sentences = split_sentences(str(source.get("text") or ""))
        for i, sentence in enumerate(sentences):
            units.append(Evidence(title, sentence, len(units)))
            if i + 1 < len(sentences):
                units.append(Evidence(
                    title, sentence + " " + sentences[i + 1], len(units)))
    return units


def check_answer(answer: str, sources: list[dict]) -> dict:
    claims = split_sentences(answer)
    units = chunk_sources(sources)
    if not claims:
        return {"groundedness": 0.0, "claims": [],
                "counts": {"supported": 0, "partial": 0, "unsupported": 0},
                "error": "The answer has no checkable sentences."}
    if not units:
        return {"groundedness": 0.0, "claims": [],
                "counts": {"supported": 0, "partial": 0, "unsupported": 0},
                "error": "Add at least one source document."}

    claim_terms = [content_tokens(c) for c in claims]
    unit_terms = [content_tokens(u.text) for u in units]
    idf = _idf(unit_terms + claim_terms)
    unit_vecs = [_vector(t, idf) for t in unit_terms]
    all_source_numbers = set()
    for source in sources:
        all_source_numbers.update(numbers_in(str(source.get("text") or "")))
    all_source_terms = set()
    for terms in unit_terms:
        all_source_terms.update(terms)

    results: list[ClaimResult] = []
    for claim, terms in zip(claims, claim_terms):
        vec = _vector(terms, idf)
        best_i, best_cos = 0, -1.0
        for i, unit_vec in enumerate(unit_vecs):
            cos = _cosine(vec, unit_vec)
            if cos > best_cos:
                best_i, best_cos = i, cos
        unit = units[best_i]
        unit_term_set = set(unit_terms[best_i])
        unique_terms = set(terms)
        coverage = (len(unique_terms & unit_term_set) / len(unique_terms)
                    if unique_terms else 0.0)
        score = 0.55 * best_cos + 0.45 * coverage

        missing = [n for n in numbers_in(claim)
                   if n not in all_source_numbers]
        if missing:
            score *= 0.45
        claim_neg = bool(set(tokens(claim)) & NEGATIONS)
        unit_neg = bool(set(tokens(unit.text)) & NEGATIONS)
        negation_mismatch = claim_neg != unit_neg and coverage >= 0.35
        if negation_mismatch:
            score *= 0.55

        unknown = [t for t in unique_terms if t not in all_source_terms
                   and not t.replace(".", "").isdigit()]
        invented_detail = len(unknown) >= 2 and unique_terms and \
            len(unknown) / len(unique_terms) >= 0.25
        if score >= 0.42 and not missing and not negation_mismatch \
                and not invented_detail:
            verdict = "supported"
        elif score >= 0.28 or (score >= 0.20 and invented_detail):
            verdict = "partial"
        else:
            verdict = "unsupported"

        unsupported = sorted(t for t in unique_terms
                             if t not in all_source_terms
                             and not t.replace(".", "").isdigit())[:8]
        if missing:
            reason = ("Numbers " + ", ".join(missing) +
                      " appear in no source document.")
        elif negation_mismatch:
            reason = "The claim and its closest evidence disagree on negation."
        elif verdict == "supported":
            reason = "Close match with the evidence sentence below."
        elif verdict == "partial":
            reason = "Some content matches, some words appear in no source."
        else:
            reason = "No evidence sentence covers this claim."
        results.append(ClaimResult(
            claim=claim, verdict=verdict, score=round(score, 4),
            cosine=round(best_cos, 4), coverage=round(coverage, 4),
            evidence=unit.text, evidence_doc=unit.doc,
            missing_numbers=missing, unsupported_words=unsupported,
            negation_mismatch=negation_mismatch, reason=reason))

    counts = Counter(r.verdict for r in results)
    groundedness = round(
        100.0 * (counts["supported"] + 0.5 * counts["partial"])
        / len(results), 1)
    return {
        "groundedness": groundedness,
        "counts": {k: counts.get(k, 0)
                   for k in ("supported", "partial", "unsupported")},
        "claims": [r.__dict__ for r in results],
        "evidence_units": len(units),
    }
