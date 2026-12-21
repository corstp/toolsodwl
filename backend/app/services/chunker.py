"""Structure-aware parser and clause chunker for internal IT policy documents."""

from __future__ import annotations

import io
import re
import unicodedata
from dataclasses import dataclass

from docx import Document as DocxDocument
from pypdf import PdfReader


@dataclass
class ParsedChunk:
    chunk_index: int
    section_ref: str
    heading: str
    content: str
    keywords: list[str]
    label_type: str = "caution"


_STOPWORDS = {
    "va", "cua", "cac", "cho", "voi", "trong", "khi", "duoc", "khong", "phai",
    "nhung", "hoac", "theo", "tai", "tu", "den", "la", "co", "can", "mot",
    "nguoi", "dung", "se", "da", "nay", "do", "de", "nhu", "ve", "neu",
    "the", "and", "for", "with", "that", "this", "from", "are", "must", "not",
}

_CLAUSE_PATTERN = re.compile(
    r"^(?:#{1,4}\s+|(?:Ch[uươ]ơng|M[uụ]c|[ĐD]i[eề]u|Kho[aả]n|Section|Article)\s+[\dIVX]+[\.\d]*\s*[:\.\-–]?)",
    re.IGNORECASE,
)


def normalize_vi(text: str) -> str:
    """Lowercase and strip Vietnamese diacritics for robust search matching."""
    text = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", text)
    ascii_str = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", ascii_str.lower()).strip()


def extract_keywords(text: str, max_keywords: int = 16) -> list[str]:
    norm = normalize_vi(text)
    tokens = re.findall(r"[a-z0-9][a-z0-9\-\.\+]{1,}", norm)
    freq: dict[str, int] = {}
    for tok in tokens:
        if tok in _STOPWORDS or len(tok) < 2:
            continue
        freq[tok] = freq.get(tok, 0) + 1
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return [k for k, _ in ranked[:max_keywords]]


def extract_text_from_upload(filename: str, raw_bytes: bytes) -> str:
    """Extract readable text/markdown from PDF, DOCX, Markdown, or TXT uploads."""
    lower = filename.lower()
    if lower.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(raw_bytes))
        pages = []
        for idx, page in enumerate(reader.pages, start=1):
            txt = (page.extract_text() or "").strip()
            if txt:
                pages.append(f"## Trang {idx}\n{txt}")
        return "\n\n".join(pages)
    if lower.endswith(".docx"):
        doc = DocxDocument(io.BytesIO(raw_bytes))
        lines = [p.text.strip() for p in doc.paragraphs if p.text and p.text.strip()]
        return "\n\n".join(lines)
    return raw_bytes.decode("utf-8", errors="replace")


def _extract_section_ref(heading: str, fallback_idx: int) -> str:
    cleaned = re.sub(r"^#{1,4}\s*", "", heading).strip()
    m = re.match(
        r"^((?:Ch[uươ]ơng|M[uụ]c|[ĐD]i[eề]u|Kho[aả]n|Section|Article)\s+[\dIVX]+(?:\.\d+)*)",
        cleaned,
        re.IGNORECASE,
    )
    if m:
        return m.group(1).strip()
    m_num = re.match(r"^(\d+(?:\.\d+)*)[\.\)]\s+", cleaned)
    if m_num:
        return f"Mục {m_num.group(1)}"
    return cleaned[:60] if cleaned else f"Mục {fallback_idx}"


def classify_clause_label(text: str, default_label: str = "caution") -> str:
    """Classify a policy clause into one of 4 Label Info levels: prohibited | warning | caution | recommended."""
    norm = normalize_vi(text)

    prohibited_signals = [
        "nghiem cam", "bi cam", "cam tuyet doi", "cam su dung", "cam tu y",
        "cam tao public", "khong duoc phep", "khong duoc tai", "blocked", "be khoa", "crack",
    ]
    warning_signals = [
        "canh bao", "rui ro", "lo hong", "tiem an nguy co", "vi pham",
        "go bo", "lo lot", "xam nhap", "warning", "nguy hiem",
    ]
    recommended_signals = [
        "khuyen nghi", "khuyen khich", "uu tien su dung", "duoc phep", "approved",
        "chuan hoa", "tot nhat", "recommended", "bat buoc su dung bitwarden",
    ]
    caution_signals = [
        "can than", "luu y", "co dieu kien", "conditional", "han che", "restricted",
        "kiem tra", "xac thuc", "read-only", "tat telemetry", "chu ky so", "sha-256",
        "khong cap quyen local admin", "quyen administrator",
    ]

    if any(k in norm for k in prohibited_signals):
        return "prohibited"
    if any(k in norm for k in warning_signals):
        return "warning"
    if any(k in norm for k in caution_signals):
        return "caution"
    if any(k in norm for k in recommended_signals):
        return "recommended"
    return default_label


def chunk_policy_document(content_md: str, max_chars: int = 1200, default_label: str = "caution") -> list[ParsedChunk]:
    """Split a policy document along structural headings (Chương/Điều/Mục/Markdown headers)."""
    lines = content_md.replace("\r\n", "\n").split("\n")
    sections: list[tuple[str, str, list[str]]] = []

    current_chapter = ""
    current_heading = "Quy định chung"
    current_lines: list[str] = []

    def flush():
        body = "\n".join(current_lines).strip()
        if body:
            sections.append((current_chapter, current_heading, [body]))

    for line in lines:
        stripped = line.strip()
        if not stripped:
            if current_lines:
                current_lines.append("")
            continue

        if _CLAUSE_PATTERN.match(stripped):
            flush()
            current_lines = []
            clean_h = re.sub(r"^#{1,4}\s*", "", stripped).strip()
            if re.match(r"^(?:Ch[uươ]ơng|Chapter)\b", clean_h, re.IGNORECASE) or stripped.startswith("## "):
                current_chapter = clean_h
            current_heading = clean_h
            current_lines.append(stripped)
        else:
            current_lines.append(line)

    flush()

    if not sections and content_md.strip():
        sections.append(("", "Nội dung chính", [content_md.strip()]))

    chunks: list[ParsedChunk] = []
    idx = 0
    for chapter, heading, bodies in sections:
        full_body = "\n".join(bodies).strip()
        ref = _extract_section_ref(heading, idx + 1)
        if chapter and chapter != heading and ref not in chapter:
            chap_ref = _extract_section_ref(chapter, idx + 1)
            if chap_ref and chap_ref != ref and len(f"{chap_ref} - {ref}") <= 120:
                ref = f"{chap_ref} - {ref}"

        # Sub-split overly long clauses by paragraph while preserving section_ref
        if len(full_body) <= max_chars:
            chunks.append(
                ParsedChunk(
                    chunk_index=idx,
                    section_ref=ref,
                    heading=heading[:240],
                    content=full_body,
                    keywords=extract_keywords(f"{heading} {full_body}"),
                    label_type=classify_clause_label(f"{heading} {full_body}", default_label=default_label),
                )
            )
            idx += 1
        else:
            paras = [p.strip() for p in full_body.split("\n\n") if p.strip()]
            buf = ""
            part = 1
            for p in paras:
                if buf and len(buf) + len(p) + 2 > max_chars:
                    chunks.append(
                        ParsedChunk(
                            chunk_index=idx,
                            section_ref=f"{ref} (Phần {part})",
                            heading=heading[:240],
                            content=buf.strip(),
                            keywords=extract_keywords(f"{heading} {buf}"),
                            label_type=classify_clause_label(f"{heading} {buf}", default_label=default_label),
                        )
                    )
                    idx += 1
                    part += 1
                    buf = p
                else:
                    buf = f"{buf}\n\n{p}" if buf else p
            if buf:
                chunks.append(
                    ParsedChunk(
                        chunk_index=idx,
                        section_ref=f"{ref} (Phần {part})" if part > 1 else ref,
                        heading=heading[:240],
                        content=buf.strip(),
                        keywords=extract_keywords(f"{heading} {buf}"),
                        label_type=classify_clause_label(f"{heading} {buf}", default_label=default_label),
                    )
                )
                idx += 1

    return chunks
