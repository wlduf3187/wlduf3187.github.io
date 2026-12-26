#!/usr/bin/env python
"""Build assets/pdf/CV_OJY.pdf from _data/cv.yml (needs PyYAML and pdflatex).

Usage, from the repository root:  python bin/build_cv_pdf.py
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "pdf" / "CV_OJY.pdf"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def tex(value):
    text = str(value)
    for char in "&%$#_":
        text = text.replace(char, "\\" + char)
    return re.sub(r"(\d)-(\d)", r"\1--\2", text) if "pp." in text else text


def date(value):
    match = re.fullmatch(r"(\d{4})-(\d{2})", str(value))
    if match:
        return f"{MONTHS[int(match[2]) - 1]} {match[1]}"
    return str(value).capitalize()


def period(entry):
    return f"{date(entry['start_date'])} -- {date(entry['end_date'])}"


def bullets(items):
    if not items:
        return ""
    return "\\begin{itemize}" + "".join(f"\\item {tex(i)}" for i in items) + "\\end{itemize}\n"


def publication(entry):
    names = [f"\\textbf{{{a}}}" if a == "Jiyeol Oh" else tex(a) for a in entry["authors"]]
    authors = " and ".join(names) if len(names) < 3 else ", ".join(names[:-1]) + ", and " + names[-1]
    title = tex(entry["title"])
    if entry.get("url"):
        title = f"\\href{{{entry['url']}}}{{{title}}}"
    return f"\\item {authors}, ``{title},'' {tex(entry['journal'])}, {entry['date']}.\n"


def markdown(text):
    """Turn the Markdown used in "bullet" entries ("quotes" and **bold**) into LaTeX."""
    text = re.sub(r'"([^"]*)"', r"``\1''", text)
    return re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", text)


def section(title, entries):
    out = [f"\\section*{{{tex(title)}}}\n"]
    if title == "Publications":
        out += ["\\begin{enumerate}"] + [publication(e) for e in entries] + ["\\end{enumerate}\n"]
    elif "bullet" in entries[0]:
        out.append(markdown(bullets([e["bullet"] for e in entries])))
    elif "label" in entries[0]:
        out += ["\\begin{itemize}"]
        out += [f"\\item \\textbf{{{tex(e['label'])}:}} {tex(e['details'])}" for e in entries]
        out += ["\\end{itemize}\n"]
    else:
        for e in entries:
            if "degree" in e:
                head = f"\\textbf{{{e['degree']} in {tex(e['area'])}}}, {tex(e['institution'])}"
            elif "position" in e:
                head = f"\\textbf{{{tex(e['position'])}}}, {tex(e['company'])}"
            else:
                head = f"\\textbf{{{tex(e['name'])}}}"
            out.append(
                f"\\begin{{minipage}}{{\\linewidth}}\\begin{{minipage}}[t]{{0.76\\linewidth}}\\raggedright {head}\\strut\\end{{minipage}}"
                f"\\hfill {period(e)}\\par\n" + bullets(e.get("highlights")) + "\\end{minipage}\\par\\vspace{3pt}\n"
            )
    return "\n".join(out)


PREAMBLE = r"""\documentclass[10pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage[margin=2cm]{geometry}
\usepackage{enumitem}
\usepackage{titlesec}
\usepackage{xcolor}
\definecolor{link}{RGB}{0,84,166}
\usepackage[colorlinks=true,urlcolor=link]{hyperref}
\setlist{nosep,leftmargin=1.4em}
\setlist[enumerate]{itemsep=3pt}
\setlength{\parindent}{0pt}
\titleformat{\section}{\large\bfseries}{}{0pt}{}[\vspace{-6pt}\rule{\linewidth}{0.4pt}]
\titlespacing*{\section}{0pt}{10pt}{4pt}
\hypersetup{pdftitle={Jiyeol Oh - Curriculum Vitae},pdfauthor={Jiyeol Oh}}
\begin{document}
"""


def main():
    cv = yaml.safe_load((ROOT / "_data" / "cv.yml").read_text(encoding="utf-8"))["cv"]
    scholar = cv["social_networks"][0]["username"]
    head = (
        f"\\begin{{center}}{{\\LARGE\\bfseries {cv['name']}}}\\\\[4pt]"
        f"{cv['label']}, KAIST\\\\[2pt] {cv['location']} \\,|\\, "
        f"\\href{{mailto:{cv['email']}}}{{{cv['email']}}} \\,|\\, "
        f"\\href{{{cv['website']}}}{{{cv['website'].split('//')[1].strip('/')}}} \\,|\\, "
        f"\\href{{https://scholar.google.com/citations?user={scholar}}}{{Google Scholar}}\\end{{center}}\n"
    )
    body = "\n".join(section(t, e) for t, e in cv["sections"].items())
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "cv.tex").write_text(PREAMBLE + head + body + "\n\\end{document}\n", encoding="utf-8")
        for _ in range(2):
            run = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "cv.tex"],
                cwd=tmp, capture_output=True, text=True, errors="replace",
            )
            if run.returncode:
                sys.exit(run.stdout[-3000:])
        shutil.copy(Path(tmp) / "cv.pdf", OUT)
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
