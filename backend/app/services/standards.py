"""Resume conventions by the *employer's* country (not the applicant's)."""

DEFAULT = {
    "name": "International",
    "doc_name": "Resume",
    "language": "en",
    "max_pages": 2,
    "photo": "omit",
    "notes": "Reverse-chronological, concise, no personal data such as age, marital status or photo.",
}

STANDARDS = {
    "US": {"name": "United States", "doc_name": "Resume", "language": "en", "max_pages": 1, "photo": "omit",
           "notes": "One page for <10 yrs experience. No photo, age, marital status or nationality. Achievement bullets with metrics. ATS-friendly plain structure."},
    "CA": {"name": "Canada", "doc_name": "Resume", "language": "en", "max_pages": 2, "photo": "omit",
           "notes": "1-2 pages. No photo or personal data. ATS-friendly. French version if the posting is French (Quebec)."},
    "GB": {"name": "United Kingdom", "doc_name": "CV", "language": "en", "max_pages": 2, "photo": "omit",
           "notes": "Called a CV, max 2 pages, British spelling, short personal statement at top, no photo or personal data."},
    "IE": {"name": "Ireland", "doc_name": "CV", "language": "en", "max_pages": 2, "photo": "omit",
           "notes": "2 pages, British/Irish spelling, personal profile at top, no photo."},
    "DE": {"name": "Germany", "doc_name": "Lebenslauf", "language": "de", "max_pages": 2, "photo": "optional",
           "notes": "Tabular, reverse-chronological Lebenslauf, 1-2 pages. Photo is customary but optional (not required). Do NOT add date of birth or marital status unless present in the profile and clearly wanted. Write in German if the posting is German, otherwise English."},
    "AT": {"name": "Austria", "doc_name": "Lebenslauf", "language": "de", "max_pages": 2, "photo": "optional",
           "notes": "Like Germany: tabular reverse-chronological Lebenslauf, photo optional."},
    "CH": {"name": "Switzerland", "doc_name": "CV / Lebenslauf", "language": "de", "max_pages": 2, "photo": "optional",
           "notes": "Detailed, precise, 2 pages. Photo common but optional. Language follows the posting (DE/FR/IT/EN)."},
    "FR": {"name": "France", "doc_name": "CV", "language": "fr", "max_pages": 1, "photo": "optional",
           "notes": "1 page preferred, photo optional, French if the posting is French."},
    "NL": {"name": "Netherlands", "doc_name": "CV", "language": "en", "max_pages": 2, "photo": "omit",
           "notes": "Direct and concise, 2 pages, photo not expected."},
    "SE": {"name": "Sweden", "doc_name": "CV", "language": "en", "max_pages": 2, "photo": "omit",
           "notes": "Concise, 2 pages, factual tone, no photo needed."},
    "AE": {"name": "UAE / Gulf", "doc_name": "CV", "language": "en", "max_pages": 2, "photo": "optional",
           "notes": "2-3 pages. Nationality, visa status and notice period are commonly listed - include only if present in the profile. Photo optional."},
    "AU": {"name": "Australia", "doc_name": "Resume", "language": "en", "max_pages": 3, "photo": "omit",
           "notes": "2-3 pages, Australian spelling, detailed roles, include a referees line ('available on request'), no photo."},
}


def get_standard(code: str | None) -> tuple[str, dict]:
    code = (code or "").upper()
    if code in STANDARDS:
        return code, STANDARDS[code]
    return "XX", DEFAULT
