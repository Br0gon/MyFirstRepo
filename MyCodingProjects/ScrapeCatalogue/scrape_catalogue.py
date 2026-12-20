"""
Scrape the University of Regina 2024-25 undergraduate course catalogue PDF
into a list of Course objects.

Requires:  pip install pdfplumber

Set PDF_DIR / PDF_NAME below, then just run the file (no command line needed).
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Optional

import pdfplumber

# --------------------------------------------------------------------------
# SETTINGS - edit these
# --------------------------------------------------------------------------

# Folder that contains the catalogue PDF. Use a raw string (r"...") on Windows.
#   Windows example: PDF_DIR = Path(r"C:\Users\you\Downloads")
#   Same folder as this script: PDF_DIR = Path(__file__).parent
PDF_DIR = Path(r"C:\MyCodingProjects\FirstProjects\ScrapeCatalogue")
PDF_NAME = "undergraduate(24-25).pdf"
PDF_PATH = PDF_DIR / PDF_NAME

# Where the scraped courses get saved (set to None to skip writing a file).
OUTPUT_JSON = Path(r"C:\MyCodingProjects\FirstProjects\ScrapeCatalogue") / "courses.json"

# --------------------------------------------------------------------------
# Data types
# --------------------------------------------------------------------------


@dataclass
class CreditHours:
    """Parsed form of the catalogue's  credits:lecture-lab  code, e.g. 3:3-0.

    Some courses have variable credit (e.g. '1-3:3-0'), so credits is a
    min/max pair; for a fixed-credit course the two are equal.
    """
    raw: str                 # e.g. "3:3-0"
    credits_min: float
    credits_max: float
    lecture: float           # max lecture hours per week
    lab: float               # max lab/seminar/studio hours per week

    @property
    def credits(self) -> float:
        """Credit value (the maximum, for variable-credit courses)."""
        return self.credits_max

    def __str__(self) -> str:
        return self.raw


@dataclass
class Course:
    subject_code: str                 # "ACSC"
    subject_name: str                 # "Actuarial Science"
    number: str                       # "318" (str: some are "390AA")
    title: str                        # "Actuarial Models II"
    description: str
    credit_hours: CreditHours
    prerequisite: Optional[str] = None
    corequisite: Optional[str] = None
    notes: list[str] = field(default_factory=list)

    @property
    def code(self) -> str:
        return f"{self.subject_code} {self.number}"

    def __str__(self) -> str:
        return f"{self.code} ({self.credit_hours}) - {self.title}"


# --------------------------------------------------------------------------
# Parsing
# --------------------------------------------------------------------------

NUM = r"\d+(?:\.\d+)?"
HOURS_RE = rf"{NUM}(?:-{NUM})?:{NUM}-{NUM}"            # 3:3-0, 1-3:3-0, 3:3-1.5
COURSE_LINE = re.compile(rf"^([A-Z]{{2,5}}) (\d{{3}}[A-Z]{{0,2}})\s+({HOURS_RE})$")
SUBJECT_LINE = re.compile(r"^([A-Z]{2,5})\s+(\S.*)$")

FIRST_COURSE_PAGE = 6        # 1-based; page 5 is the "how to read" example
HEADER_Y, FOOTER_Y = 50, 734  # crop out running page header / footer

# Page header/footer text that occasionally lands inside the crop area.
NOISE = re.compile(
    r"^(\d{1,3}\s+)?2024-2025 University of Regina(\s+\d{1,3})?$"
    r"|^Undergraduate Calendar$|^and Course Catalogue$"
    r"|^(Course )?Catalogue$|^Course$|^\d{1,3}$"
)
# Same pattern with all whitespace removed: pdfplumber occasionally splits
# a bold course line into "S W 452 3:3-0".
COMPACT_COURSE = re.compile(rf"^([A-Z]{{2,5}})(\d{{3}}[A-Z]{{0,2}})({HOURS_RE})$")


def parse_hours(raw: str) -> CreditHours:
    credit_part, contact = raw.split(":")
    lecture, lab = contact.split("-")
    if "-" in credit_part:
        lo, hi = credit_part.split("-")
    else:
        lo = hi = credit_part
    return CreditHours(raw, float(lo), float(hi), float(lecture), float(lab))


SPACED = re.compile(r"(?:^|\s)\S\s\S\s\S(?:\s|$)")   # e.g. "b o t h S W 4 52"


def text_from_chars(chars: list[dict]) -> str:
    """Rebuild a line's text from character positions (a space wherever there
    is a real gap). Used when pdfplumber's own spacing is garbled."""
    chars = sorted(chars, key=lambda c: c["x0"])
    out, prev = "", None
    for c in chars:
        if c["text"].isspace():
            out += " "
        else:
            if prev is not None and c["x0"] - prev["x1"] > 0.15 * c["size"] \
                    and not out.endswith(" "):
                out += " "
            out += c["text"]
        prev = c
    return re.sub(r"\s+", " ", out).strip()


def iter_column_lines(pdf: pdfplumber.PDF):
    """Yield (text, font_size, is_bold) for each text line in reading order:
    left column then right column, page by page."""
    for page in pdf.pages[FIRST_COURSE_PAGE - 1:]:
        mid = page.width / 2
        for x0, x1 in ((0, mid), (mid, page.width)):
            col = page.crop((x0, HEADER_Y, x1, FOOTER_Y))
            for line in col.extract_text_lines(return_chars=True):
                text = line["text"].strip()
                if SPACED.search(text):
                    text = text_from_chars(line["chars"])
                if not text or NOISE.match(text):
                    continue
                chars = [c for c in line["chars"] if c["text"].strip()]
                size = max(c["size"] for c in chars)
                bold = all("Bold" in c["fontname"] for c in chars)
                yield text, size, bold


def join_lines(lines: list[str]) -> str:
    """Join wrapped lines into one string (no space after a mid-word hyphen)."""
    out = ""
    for ln in lines:
        if out and re.search(r"\w-$", out):
            out += ln
        else:
            out += (" " if out else "") + ln
    return re.sub(r"\s+", " ", out).strip()


def split_body(text: str) -> tuple[str, list[str]]:
    """Separate a course body into (description, starred_blocks).

    Prerequisites / corequisites / notes are wrapped in runs of asterisks
    ('***Prerequisite: ...***', '**Corequisite: ...**', '*Note: ...*') and
    may start in the middle of a line, so we split on the asterisk runs and
    treat them as alternating open/close markers.
    """
    parts = re.split(r"\*+", text)
    description = parts[0].strip()
    blocks: list[str] = []
    for i, part in enumerate(parts[1:], start=1):
        part = part.strip()
        if i % 2 == 1:                       # inside a starred block
            if part:
                blocks.append(part)
        elif re.search(r"[A-Za-z0-9]", part):  # stray text between blocks
            blocks.append(part)
    return description, blocks


def _strip_label(text: str, label: str) -> str:
    return re.sub(rf"^{label}s?\s*(\(s\))?\s*:?\s*", "", text, flags=re.I).strip()


def blocks_have_prereq(blocks: list[str]) -> bool:
    return any(b.lower().startswith(("prerequisite", "prealable", "préalable")) for b in blocks)


def build_course(subject_code, subject_name, number, hours, title_lines, body_lines) -> Course:
    description, blocks = split_body(join_lines(body_lines))
    prereq = coreq = None
    notes: list[str] = []
    # A few courses state "Prerequisite: ..." as plain text, with no asterisks.
    m = re.search(r"(?:^|(?<=[.!?]))\s*(Prerequisites?\s*:\s*.+)$", description)
    if m and not blocks_have_prereq(blocks):
        blocks.insert(0, m.group(1))
        description = description[:m.start()].strip()
    for b in blocks:
        low = b.lower()
        if low.startswith(("prerequisite", "prealable", "préalable")):
            either = re.match(r"prerequisites?\s+or\s+corequisites?", b, flags=re.I)
            t = re.sub(r"^(prerequisites?(\s+or\s+corequisites?)?|pr[eé]alables?)\s*(\(s\))?\s*(:|\bis\b|\bof\b|\bare\b)?\s*", "", b, flags=re.I)
            t = t.rstrip(".").strip()
            if either:                      # keep the "or corequisite" meaning
                t += " (prerequisite or corequisite)"
            prereq = f"{prereq}; {t}" if prereq else t
        elif low.startswith("corequisite"):
            t = _strip_label(b, "corequisite").rstrip(".").strip()
            coreq = f"{coreq}; {t}" if coreq else t
        else:
            notes.append(_strip_label(b, "note"))
    return Course(
        subject_code=subject_code,
        subject_name=subject_name,
        number=number,
        title=join_lines(title_lines),
        description=description,
        credit_hours=parse_hours(hours),
        prerequisite=prereq or None,
        corequisite=coreq or None,
        notes=notes,
    )


def scrape(pdf_path: str) -> list[Course]:
    courses: list[Course] = []
    subject_code = subject_name = ""
    cur: Optional[tuple] = None            # (subj_code, subj_name, number, hours)
    title: list[str] = []
    body: list[str] = []
    in_title = False

    def flush():
        nonlocal cur, title, body, in_title
        if cur:
            courses.append(build_course(*cur, title, body))
        cur, title, body, in_title = None, [], [], False

    with pdfplumber.open(pdf_path) as pdf:
        for text, size, bold in iter_column_lines(pdf):
            m = COMPACT_COURSE.match(re.sub(r"\s+", "", text)) if bold else None
            if m:
                flush()
                # the course line's own subject code is authoritative
                cur = (m.group(1), subject_name if m.group(1) == subject_code else "",
                       m.group(2), m.group(3))
                in_title = True
                continue
            if size >= 9.5 and bold:       # big bold text = subject heading
                s = SUBJECT_LINE.match(text)
                if s:
                    flush()
                    subject_code, subject_name = s.group(1), s.group(2).strip()
                    continue
            if cur is None:
                continue
            if in_title and bold:          # title may wrap onto several bold lines
                title.append(text)
            else:
                in_title = False
                body.append(text)
        flush()
    return courses


# --------------------------------------------------------------------------
# Demo / CLI
# --------------------------------------------------------------------------

def main() -> list[Course]:
    if not PDF_PATH.is_file():
        raise FileNotFoundError(
            f"Couldn't find the PDF at {PDF_PATH}\n"
            "Edit PDF_DIR / PDF_NAME near the top of this file."
        )

    courses = scrape(str(PDF_PATH))
    print(f"Scraped {len(courses)} courses in "
          f"{len({c.subject_code for c in courses})} subjects")

    if OUTPUT_JSON:
        with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
            json.dump([asdict(c) for c in courses], f, indent=2, ensure_ascii=False)
        print(f"Wrote {OUTPUT_JSON}\n")

    # ---- example usage ----
    by_code = {c.code: c for c in courses}
    c = by_code["ENSE 352"]
    print(c)
    print("  subject:     ", c.subject_name)
    print("  prerequisite:", c.prerequisite)
    print("  credits:     ", c.credit_hours.credits, "| lecture:", c.credit_hours.lecture,
          "| lab:", c.credit_hours.lab)
    print("  description: ", c.description[:100], "...")

    print("\nAll ENSE courses:")
    for c in courses:
        if c.subject_code == "ENSE":
            print("  ", c)
    return courses


if __name__ == "__main__":
    courses = main()