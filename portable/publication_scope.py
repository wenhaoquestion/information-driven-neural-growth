"""Publication exceptions for the exact historical workspace. No acquisition or filesystem writes."""
from functools import lru_cache
import json
from pathlib import Path, PurePosixPath
import re


HERE = Path(__file__).resolve().parent
LITERATURE = ('sources', 'phase3/sources', 'phase4/sources', 'phase5/research/prior_art_attack/sources',
              'audit_20261007_phase8_10/literature/sources', 'theory_line_20261011/research/sources')
PAPER = 'Third-party source paper, transcription or page image; retain the citation and source manifest.'
CACS = 'Third-party CACS source distribution or extracted code/documentation without confirmed redistribution permission.'
RAW_TRIPS = 'Operator trip-level source; reproduce from the official Citi Bike archive under its data-sharing policy.'
OPEN_PAPERS = {
    'sources/price_hierarchy', 'sources/charvin_successive_refinement',
    'phase3/sources/huang_2026_self_certification', 'phase4/sources/huang_2026_v2_candidate',
    'phase5/research/prior_art_attack/sources/bach',
    'audit_20261007_phase8_10/literature/sources/arutyunova_roeglin2025',
    'audit_20261007_phase8_10/literature/sources/slot_laurent2020',
}
QA_ARTICLES = {'phase4/publication/finite/qa/kartowsky.txt', 'phase4/publication/finite/qa/chaudhuri.txt'}
ARCHIVE = 'Contains an excluded original; see the member path and recovery record in portable/recovery_sources.json.'


@lru_cache(maxsize=1)
def _records():
    p = HERE/'recovery_sources.json'
    return json.loads(p.read_text(encoding='utf-8'))['files']


def path_reason(rel):
    p = PurePosixPath(rel)
    if str(p) in ('phase5/research/prior_art_attack/sources/blackwell.pdf',
                   'phase5/research/prior_art_attack/sources/chen_elsevier.xml'):
        return None  # Empty failed download and metadata-only catalogue response.
    if str(p.with_suffix('')) in OPEN_PAPERS:
        return None
    if str(p) in QA_ARTICLES:
        return PAPER
    if str(p.parent) in LITERATURE:
        if p.name in ('cacs.zip', 'cacs_README.md', 'cacs_selection.py'):
            return CACS
        if p.suffix.lower() in ('.pdf', '.txt', '.png', '.html', '.xml'):
            return PAPER
    if re.fullmatch(r'(?:JC-)?\d{6}(?:-citibike)?-?tripdata(?:_\d+)?\.csv(?:\.(?:zip|gz))?', p.name, re.I):
        return RAW_TRIPS
    return None


def exclusion_reason(rel: str) -> str | None:
    """Classify a slash-separated project-relative path, independently of its current directory."""
    p = PurePosixPath(rel)
    if p.is_absolute() or '..' in p.parts:
        raise ValueError('Expected a project-relative path')
    direct = path_reason(str(p))
    if direct:
        return direct
    record = _records().get(str(p))
    return record['reason'] if record else None
