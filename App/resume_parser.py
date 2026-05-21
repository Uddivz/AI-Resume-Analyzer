"""
Modern Resume Parser — replaces the unmaintained pyresparser library.

Uses:
  - pdfplumber  (PDF text extraction & page counting)
  - spaCy v3    (NER for name/degree, tokenization for skills)
  - regex       (email & phone extraction)

Drop-in compatible: call ResumeParser(filepath).get_extracted_data()
and receive the same dict shape the old pyresparser returned.
"""

import io
import os
import re

import pandas as pd
import pdfplumber
import spacy
from spacy.matcher import Matcher


# ---------------------------------------------------------------------------
# Constants (ported from pyresparser/constants.py)
# ---------------------------------------------------------------------------

NAME_PATTERN = [{"POS": "PROPN"}, {"POS": "PROPN"}]

EDUCATION = [
    "BE", "B.E.", "B.E", "BS", "B.S",
    "ME", "M.E", "M.E.", "MS", "M.S",
    "BTECH", "B.TECH", "MTECH", "M.TECH",
    "PHD", "PH.D", "MBA",
    "SSC", "HSC", "CBSE", "ICSE", "X", "XII",
    "BCA", "MCA", "BBA", "BSC", "B.SC", "MSC", "M.SC",
]


# ---------------------------------------------------------------------------
# Extraction helpers
# ---------------------------------------------------------------------------

def _extract_text_from_pdf(pdf_path):
    """Extract plain text from a PDF file using pdfplumber."""
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def _get_number_of_pages(pdf_path):
    """Return the number of pages in a PDF."""
    with pdfplumber.open(pdf_path) as pdf:
        return len(pdf.pages)


def _extract_email(text):
    """Extract the first email address found in *text*."""
    emails = re.findall(r"([^@|\s]+@[^@]+\.[^@|\s]+)", text)
    if emails:
        try:
            return emails[0].split()[0].strip(";")
        except IndexError:
            return None
    return None


def _extract_mobile_number(text, custom_regex=None):
    """Extract the first phone number found in *text*."""
    if not custom_regex:
        mob_num_regex = (
            r"(\d{3}[-.\s]??\d{3}[-.\s]??\d{4}|"
            r"\(\d{3}\)[-.\s]*\d{3}[-.\s]??\d{4}|"
            r"\d{3}[-.\s]??\d{4})"
        )
        phone = re.findall(re.compile(mob_num_regex), text)
    else:
        phone = re.findall(re.compile(custom_regex), text)
    if phone:
        number = "".join(phone[0]) if isinstance(phone[0], tuple) else phone[0]
        return number
    return None


def _extract_name(nlp_text, matcher):
    """
    Extract the candidate name using spaCy's Matcher (PROPN + PROPN pattern)
    and fall back to NER PERSON entities.
    """
    # spaCy v3 API: matcher.add(key, patterns)  — no None callback arg
    matcher.add("NAME", [NAME_PATTERN])

    matches = matcher(nlp_text)
    for _, start, end in matches:
        span = nlp_text[start:end]
        if "name" not in span.text.lower():
            return span.text

    # Fallback: NER PERSON entity
    for ent in nlp_text.ents:
        if ent.label_ == "PERSON":
            return ent.text

    return None


def _extract_skills(nlp_text, noun_chunks, skills_file=None):
    """
    Match resume tokens and noun-chunks against a skills database CSV.
    """
    tokens = [token.text for token in nlp_text if not token.is_stop]

    if not skills_file:
        skills_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "skills.csv")

    data = pd.read_csv(skills_file)
    skills = [s.lower().strip() for s in data.columns.values]

    skillset = set()

    # One-grams
    for token in tokens:
        if token.lower().strip() in skills:
            skillset.add(token)

    # Bi-grams and tri-grams from noun chunks
    for chunk in noun_chunks:
        chunk_text = chunk.text.lower().strip()
        if chunk_text in skills:
            skillset.add(chunk.text)

    return [s.capitalize() for s in sorted({s.lower() for s in skillset})]


def _extract_degree(nlp_text):
    """
    Extract education degrees by matching tokens against known
    degree abbreviations.
    """
    degrees = []
    text_tokens = [t.strip() for t in str(nlp_text).split()]
    for token in text_tokens:
        clean = re.sub(r"[?|$|.|!|,]", "", token)
        if clean.upper() in EDUCATION:
            degrees.append(clean)
    return list(set(degrees)) if degrees else None


# ---------------------------------------------------------------------------
# Main parser class
# ---------------------------------------------------------------------------

class ResumeParser:
    """
    Drop-in replacement for pyresparser.ResumeParser.

    Usage::

        data = ResumeParser("path/to/resume.pdf").get_extracted_data()
    """

    def __init__(self, resume, skills_file=None, custom_regex=None):
        nlp = spacy.load("en_core_web_sm")
        self.__matcher = Matcher(nlp.vocab)
        self.__skills_file = skills_file
        self.__custom_regex = custom_regex

        self.__details = {
            "name": None,
            "email": None,
            "mobile_number": None,
            "skills": None,
            "degree": None,
            "no_of_pages": None,
        }

        # Handle both file path strings and BytesIO objects
        if isinstance(resume, io.BytesIO):
            self.__text_raw = ""
            with pdfplumber.open(resume) as pdf:
                self.__details["no_of_pages"] = len(pdf.pages)
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        self.__text_raw += page_text + "\n"
        else:
            self.__text_raw = _extract_text_from_pdf(resume)
            self.__details["no_of_pages"] = _get_number_of_pages(resume)

        self.__text = " ".join(self.__text_raw.split())
        self.__nlp = nlp(self.__text)
        self.__noun_chunks = list(self.__nlp.noun_chunks)
        self.__get_basic_details()

    def get_extracted_data(self):
        """Return the extracted resume data as a dictionary."""
        return self.__details

    def __get_basic_details(self):
        """Populate self.__details with extracted information."""
        # Name
        self.__details["name"] = _extract_name(self.__nlp, self.__matcher)

        # Email
        self.__details["email"] = _extract_email(self.__text)

        # Mobile number
        self.__details["mobile_number"] = _extract_mobile_number(
            self.__text, self.__custom_regex
        )

        # Skills
        self.__details["skills"] = _extract_skills(
            self.__nlp, self.__noun_chunks, self.__skills_file
        )

        # Degree
        self.__details["degree"] = _extract_degree(self.__nlp)
