#!/usr/bin/env python3
"""Validador ATS automático para CVs exportados a PDF.

Verifica estructura interna del PDF (Tagged PDF, metadatos, ToUnicode CMaps),
extracción dual de texto (pypdf + pdfminer), ligaduras/caracteres corruptos,
integridad y orden de lectura de fechas, higiene de tokens y cobertura opcional
de keywords.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from collections import Counter
from typing import Any, List, Optional, Tuple


if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


MONTH_PATTERN = (
    r"(?:ene(?:ro)?|feb(?:rero)?|mar(?:zo)?|abr(?:il)?|may(?:o)?|jun(?:io)?|"
    r"jul(?:io)?|ago(?:sto)?|sep(?:t(?:iembre)?)?|oct(?:ubre)?|nov(?:iembre)?|dic(?:iembre)?|"
    r"jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
    r"jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?"
)
PRESENT_PATTERN = r"(?:presente|actualidad|actual|present|current|hoy)"
DASH_PATTERN = r"[–—\-]"

DATE_ENDPOINT_NUM = r"(?:0?[1-9]|1[0-2])/\d{4}"
DATE_ENDPOINT_WORD = rf"{MONTH_PATTERN}\s+\d{{4}}"
DATE_START = rf"(?:{DATE_ENDPOINT_NUM}|{DATE_ENDPOINT_WORD})"
DATE_END = rf"(?:{DATE_ENDPOINT_NUM}|{DATE_ENDPOINT_WORD}|{PRESENT_PATTERN})"

DATE_RANGE_RE = re.compile(
    rf"\b(?P<start>{DATE_START})\s*{DASH_PATTERN}\s*(?P<end>{DATE_END})\b",
    re.IGNORECASE,
)

PARTIAL_DATE_RANGE_RE = re.compile(
    rf"\b(?:{MONTH_PATTERN})\s*{DASH_PATTERN}\s*(?:{MONTH_PATTERN})\s+\d{{4}}\b",
    re.IGNORECASE,
)

CORRUPT_CHARS_RE = re.compile(r"[\ufb00-\ufb06\ufffd\u00ad\ue000-\uf8ff]")

SLASH_TOKEN_RE = re.compile(
    r"(?<![:/\w])([A-Za-zÀ-ÿ0-9+#.-]+(?:/[A-Za-zÀ-ÿ0-9+#.-]+)+)(?![\w])"
)

WHITELIST_SLASH_LOWER = {
    "ui/ux",
    "ci/cd",
    "i/o",
    "tcp/ip",
    "b2b/b2c",
    "html/css",
    "técnico/a",
    "universitario/a",
    "tecnico/a",
    "o/a",
    "y/o",
}

DOMAIN_EXT_RE = re.compile(
    r"\.(?:com|ar|app|dev|org|io|net|edu|gov|me|co|ai)(?:/|$)", re.IGNORECASE
)
NUMERIC_FRACTION_RE = re.compile(r"^\d+/\d+$")
GITHUB_SLUG_RE = re.compile(r"^(?:github\.com|linkedin\.com)/", re.IGNORECASE)
REPO_PATH_RE = re.compile(r"^[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+$")


class Report:
    def __init__(self) -> None:
        self.counts = {"PASS": 0, "WARN": 0, "FAIL": 0}

    def add(self, level: str, message: str) -> None:
        self.counts[level] = self.counts.get(level, 0) + 1
        print(f"[{level}] {message}")

    def pass_(self, message: str) -> None:
        self.add("PASS", message)

    def warn(self, message: str) -> None:
        self.add("WARN", message)

    def fail(self, message: str) -> None:
        self.add("FAIL", message)


def resolve_obj(obj: Any) -> Any:
    return obj.get_object() if hasattr(obj, "get_object") else obj


def normalize_date_token(token: str) -> str:
    return re.sub(r"\s+", " ", token.strip().lower()).replace("—", "-").replace("–", "-")


def collect_struct_tags(node: Any, counter: Counter, visited: set) -> None:
    try:
        ref_id = getattr(node, "idnum", None)
        if ref_id is not None:
            if ref_id in visited:
                return
            visited.add(ref_id)
        obj = resolve_obj(node)
    except Exception:
        return

    if isinstance(obj, dict):
        tag = obj.get("/S")
        if tag:
            counter[str(tag)] += 1
        kids = obj.get("/K")
        if isinstance(kids, list):
            for child in kids:
                collect_struct_tags(child, counter, visited)
        elif kids is not None:
            collect_struct_tags(kids, counter, visited)


def is_ignored_slash_token(token: str, full_line: str) -> bool:
    low = token.lower()
    if low in WHITELIST_SLASH_LOWER:
        return True
    if NUMERIC_FRACTION_RE.match(token):
        return True
    if DATE_ENDPOINT_NUM == token or re.fullmatch(r"\d{1,2}/\d{4}", token):
        return True
    if GITHUB_SLUG_RE.match(token):
        return True
    if DOMAIN_EXT_RE.search(token):
        return True
    if f"http://{token}" in full_line or f"https://{token}" in full_line:
        return True
    # Allow explicit repo slugs inside parentheses like (Mateo1223/fix-pc) when preceded by repo context
    if REPO_PATH_RE.match(token) and re.search(
        rf"(?:repo|repositorio|github).*?{re.escape(token)}", full_line, re.IGNORECASE
    ):
        return True
    return False


def check_dates(
    report: Report,
    pypdf_text: Optional[str],
    pdfminer_text: Optional[str],
) -> None:
    sources: List[Tuple[str, str]] = []
    if pypdf_text is not None:
        sources.append(("pypdf", pypdf_text))
    if pdfminer_text is not None:
        sources.append(("pdfminer", pdfminer_text))

    if not sources:
        return

    double_hits: List[str] = []
    partial_hits: List[str] = []
    sequences: dict[str, List[str]] = {}

    for name, text in sources:
        seq: List[str] = []
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            matches = list(DATE_RANGE_RE.finditer(line))
            if len(matches) >= 2:
                double_hits.append(f"{name}: {line}")
            for m in matches:
                seq.append(normalize_date_token(m.group(0)))
            for pm in PARTIAL_DATE_RANGE_RE.finditer(line):
                partial_hits.append(f"{name}: {pm.group(0)}")
        sequences[name] = seq

    if double_hits:
        sample = " | ".join(double_hits[:3])
        report.fail(f"Doble rango de fechas en una misma línea ({len(double_hits)}): {sample}")
    else:
        report.pass_("Sin dobles rangos de fechas en una misma línea.")

    if partial_hits:
        unique_partials = sorted(set(partial_hits))
        report.warn(
            f"Fechas parciales sin año inicial detectadas: {', '.join(unique_partials[:6])}"
        )
    else:
        report.pass_("Sin fechas parciales sin año inicial.")

    if "pypdf" in sequences and "pdfminer" in sequences:
        py_seq = sequences["pypdf"]
        pm_seq = sequences["pdfminer"]
        if not py_seq and not pm_seq:
            report.warn("No se detectaron rangos de fecha estándar (MM/AAAA – MM/AAAA o mes año).")
        elif py_seq == pm_seq:
            report.pass_(
                f"Orden de fechas idéntico entre pypdf y pdfminer ({len(py_seq)} rangos)."
            )
        else:
            report.warn(
                f"Desajuste en secuencia de fechas pypdf ({len(py_seq)}) vs pdfminer ({len(pm_seq)}). "
                f"pypdf={py_seq[:6]} | pdfminer={pm_seq[:6]}"
            )

    if pdfminer_text is not None:
        orphaned_dates: List[str] = []
        lines = [ln.rstrip() for ln in pdfminer_text.splitlines()]
        for idx, raw_line in enumerate(lines):
            stripped = raw_line.strip()
            if not stripped:
                continue
            m = DATE_RANGE_RE.search(stripped)
            if not m:
                continue
            # A date-only line isolated after a blank line and a subtitle/location/demo line
            only_date = stripped == m.group(0).strip() or len(stripped) <= len(m.group(0)) + 4
            if only_date and idx >= 2 and lines[idx - 1].strip() == "":
                prev_non_empty = ""
                for j in range(idx - 1, -1, -1):
                    if lines[j].strip():
                        prev_non_empty = lines[j].strip()
                        break
                if re.search(
                    r"(?:^demo:|presencial|remoto|híbrido|hibrido|buenos aires|argentina|·)",
                    prev_non_empty,
                    re.IGNORECASE,
                ):
                    orphaned_dates.append(f"'{stripped}' tras '{prev_non_empty[:60]}'")

        if orphaned_dates:
            report.warn(
                "Fechas potencialmente desacopladas en pdfminer (probable flex space-between): "
                + "; ".join(orphaned_dates[:4])
            )
        else:
            report.pass_("Sin fechas huérfanas/desacopladas en lectura por coordenadas (pdfminer).")


def check_hygiene(report: Report, text: str, link_count: int) -> None:
    slash_suspects: List[str] = []
    pipe_lines: List[str] = []

    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for idx, line in enumerate(lines):
        # Allow '|' in the very first few contact header lines
        if idx >= 5 and "|" in line:
            pipe_lines.append(line[:80])

        for m in SLASH_TOKEN_RE.finditer(line):
            tok = m.group(1)
            if not is_ignored_slash_token(tok, line):
                slash_suspects.append(tok)

    if slash_suspects:
        unique_slash = sorted(set(slash_suspects))
        report.warn(
            f"Tokens unidos por '/' sin espacios ({len(unique_slash)}): {', '.join(unique_slash[:15])}"
        )
    else:
        report.pass_("Sin tokens problemáticos unidos por '/' sin espacios.")

    if pipe_lines:
        report.warn(
            f"Carácter '|' detectado en el cuerpo ({len(pipe_lines)} línea(s)): {pipe_lines[0]}"
        )
    else:
        report.pass_("Sin carácter '|' en el cuerpo del CV.")

    report.pass_(f"Hipervínculos clicables (/Link) detectados: {link_count}.")


def check_keywords(report: Report, text: str, keywords_raw: str) -> None:
    keywords = [kw.strip() for kw in keywords_raw.split(",") if kw.strip()]
    if not keywords:
        return
    norm_text = re.sub(r"\s+", " ", text.lower())
    found: List[str] = []
    missing: List[str] = []

    for kw in keywords:
        kw_low = re.sub(r"\s+", " ", kw.lower())
        if re.search(rf"(?<![\w+#]){re.escape(kw_low)}(?![\w+#])", norm_text):
            found.append(kw)
        elif kw_low in norm_text:
            found.append(kw)
        else:
            missing.append(kw)

    if missing:
        report.warn(
            f"Keywords {len(found)}/{len(keywords)} encontradas. Faltantes: {', '.join(missing)}"
        )
    else:
        report.pass_(f"Cobertura de keywords exacta: {len(found)}/{len(keywords)} encontradas.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validador ATS automático para CVs en PDF.")
    parser.add_argument("pdf_path", help="Ruta al archivo PDF a validar.")
    parser.add_argument(
        "--keywords",
        default="",
        help="Lista de keywords separadas por comas para validar cobertura.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Devuelve código de salida 1 también si existen advertencias (WARN).",
    )
    args = parser.parse_args()

    report = Report()
    pdf_path = args.pdf_path

    # 1. File existence & size
    if not os.path.isfile(pdf_path):
        report.fail(f"No se encontró el archivo PDF: {pdf_path}")
        return 1

    size_bytes = os.path.getsize(pdf_path)
    if size_bytes == 0:
        report.fail(f"El archivo PDF está vacío (0 bytes): {pdf_path}")
        return 1

    size_kb = size_bytes / 1024
    if size_bytes > 2 * 1024 * 1024:
        report.warn(f"Tamaño elevado del PDF: {size_bytes / (1024 * 1024):.2f} MB (> 2 MB).")
    else:
        report.pass_(f"Tamaño de archivo adecuado: {size_kb:.1f} KB.")

    # Optional imports
    try:
        import pypdf  # type: ignore

        has_pypdf = True
    except ImportError:
        pypdf = None
        has_pypdf = False
        report.warn("Librería 'pypdf' no instalada; se omiten checks internos de estructura PDF.")

    try:
        from pdfminer.high_level import extract_text as pdfminer_extract_text  # type: ignore

        has_pdfminer = True
    except ImportError:
        pdfminer_extract_text = None
        has_pdfminer = False
        report.warn("Librería 'pdfminer' no instalada; se omite verificación por coordenadas.")

    if not has_pypdf and not has_pdfminer:
        report.warn("Ni pypdf ni pdfminer están disponibles; validación ATS degradada (salida 0).")
        print(
            f"\nResumen ATS: {report.counts['PASS']} PASS · "
            f"{report.counts['WARN']} WARN · {report.counts['FAIL']} FAIL"
        )
        return 0

    pypdf_text: Optional[str] = None
    pdfminer_text: Optional[str] = None
    link_count = 0

    # 2 & 3. pypdf checks (pages, tags, metadata, fonts, links, text)
    if has_pypdf:
        reader = pypdf.PdfReader(pdf_path)
        num_pages = len(reader.pages)
        if num_pages > 2:
            report.warn(f"Cantidad de páginas: {num_pages} (> 2 páginas recomendadas).")
        else:
            report.pass_(f"Cantidad de páginas: {num_pages}.")

        root = resolve_obj(reader.trailer["/Root"])
        has_struct = "/StructTreeRoot" in root
        mark_info = resolve_obj(root.get("/MarkInfo")) if "/MarkInfo" in root else None
        is_marked = bool(isinstance(mark_info, dict) and mark_info.get("/Marked"))
        lang = root.get("/Lang")

        if has_struct and is_marked:
            report.pass_(f"Tagged PDF válido (/StructTreeRoot, /Marked True, /Lang={lang}).")
        elif has_struct:
            report.warn(f"PDF tiene /StructTreeRoot pero /Marked={is_marked} (/Lang={lang}).")
        else:
            report.warn("PDF no es Tagged PDF (falta /StructTreeRoot).")

        if not lang:
            report.warn("Falta atributo /Lang en el catálogo del PDF.")

        meta = reader.metadata or {}
        title = str(meta.get("/Title") or "").strip()
        author = str(meta.get("/Author") or "").strip()
        if title:
            report.pass_(f"Metadato /Title presente: '{title}'.")
        else:
            report.warn("Falta metadato /Title en el PDF.")
        if author:
            report.pass_(f"Metadato /Author presente: '{author}'.")
        else:
            print(
                "[INFO] Metadato /Author ausente (esperado en Chromium/Skia --print-to-pdf; "
                "los ATS leen el nombre desde el texto/H1)."
            )

        if has_struct:
            tag_counts: Counter = Counter()
            collect_struct_tags(root["/StructTreeRoot"], tag_counts, set())
            h1 = tag_counts.get("/H1", 0)
            h2 = tag_counts.get("/H2", 0)
            h3 = tag_counts.get("/H3", 0)
            summary = (
                f"H1={h1}, H2={h2}, H3={h3}, P={tag_counts.get('/P', 0)}, "
                f"L={tag_counts.get('/L', 0)}, LI={tag_counts.get('/LI', 0)}, "
                f"Link={tag_counts.get('/Link', 0)}"
            )
            if h1 > 0 and h2 > 0 and h3 > 0:
                report.pass_(f"Árbol semántico completo: {summary}.")
            else:
                missing_tags = []
                if h1 == 0:
                    missing_tags.append("/H1")
                if h2 == 0:
                    missing_tags.append("/H2")
                if h3 == 0:
                    missing_tags.append("/H3")
                report.warn(
                    f"Faltan encabezados semánticos {', '.join(missing_tags)} en PDF ({summary})."
                )

        # Fonts & ToUnicode
        seen_fonts = set()
        missing_tounicode: List[str] = []
        type0_count = 0
        for page in reader.pages:
            res = resolve_obj(page.get("/Resources")) if page.get("/Resources") else None
            if isinstance(res, dict) and "/Font" in res:
                fonts_dict = resolve_obj(res["/Font"])
                for fref in fonts_dict.values():
                    fobj = resolve_obj(fref)
                    if not isinstance(fobj, dict):
                        continue
                    base = str(fobj.get("/BaseFont", "unknown"))
                    subtype = str(fobj.get("/Subtype", "unknown"))
                    has_tu = "/ToUnicode" in fobj
                    key = (base, subtype, has_tu)
                    if key in seen_fonts:
                        continue
                    seen_fonts.add(key)
                    if subtype == "/Type0":
                        type0_count += 1
                        if not has_tu:
                            missing_tounicode.append(base)
            # Count clickable links
            annots = page.get("/Annots")
            if annots:
                for a in resolve_obj(annots):
                    ao = resolve_obj(a)
                    if isinstance(ao, dict) and ao.get("/Subtype") == "/Link":
                        link_count += 1

        if missing_tounicode:
            report.fail(
                f"Fuentes /Type0 sin /ToUnicode CMap: {', '.join(sorted(set(missing_tounicode)))}"
            )
        else:
            report.pass_(
                f"100 % de las fuentes /Type0 ({type0_count}) tienen mapa /ToUnicode."
            )

        pypdf_text = "\n".join((p.extract_text() or "") for p in reader.pages)

    # 4. pdfminer extraction
    if has_pdfminer and pdfminer_extract_text is not None:
        pdfminer_text = pdfminer_extract_text(pdf_path) or ""

    # Verify text layer length
    for name, txt in [("pypdf", pypdf_text), ("pdfminer", pdfminer_text)]:
        if txt is None:
            continue
        char_len = len(txt.strip())
        if char_len < 200:
            report.fail(
                f"Capa de texto insuficiente con {name}: {char_len} caracteres (< 200, posible PDF rasterizado)."
            )
        else:
            report.pass_(f"Extracción de texto con {name}: {char_len} caracteres.")

    # 5. Ligatures and corrupted characters
    corrupt_found: List[str] = []
    for name, txt in [("pypdf", pypdf_text), ("pdfminer", pdfminer_text)]:
        if txt is None:
            continue
        chars = sorted(set(CORRUPT_CHARS_RE.findall(txt)))
        if chars:
            desc = ", ".join(f"U+{ord(c):04X}" for c in chars)
            corrupt_found.append(f"{name}: {desc}")

    if corrupt_found:
        report.fail(
            "Ligaduras Unicode o caracteres corruptos detectados: " + " | ".join(corrupt_found)
        )
    else:
        report.pass_("Cero ligaduras rotas, reemplazos (U+FFFD) o caracteres PUA.")

    # 6. Dates integrity & reading order
    check_dates(report, pypdf_text, pdfminer_text)

    # 7. Content hygiene
    primary_text = pypdf_text if pypdf_text is not None else (pdfminer_text or "")
    check_hygiene(report, primary_text, link_count)

    # 8. Optional keywords
    if args.keywords:
        check_keywords(report, primary_text, args.keywords)

    print(
        f"\nResumen ATS: {report.counts['PASS']} PASS · "
        f"{report.counts['WARN']} WARN · {report.counts['FAIL']} FAIL"
    )

    if report.counts["FAIL"] > 0:
        return 1
    if args.strict and report.counts["WARN"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
