"""Shared helpers for the check scripts (check_book.py, check_numbers.py, check_pdf.py)."""
import html
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "source"
sys.path.insert(0, str(SRC))
import build  # noqa: E402


class Report:
    def __init__(self, name):
        self.name, self.errors, self.warnings = name, [], []

    def err(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)

    def finish(self, ok_summary):
        for w in self.warnings:
            print("warning:", w)
        if self.errors:
            print(f"\n{self.name}: {len(self.errors)} problem(s):")
            for e in self.errors:
                print(" -", e)
            sys.exit(1)
        print(f"{self.name} OK: {ok_summary}" + (f" ({len(self.warnings)} warning(s))" if self.warnings else ""))


def body_of(book_html):
    """The <body> of the assembled book, without the stylesheet."""
    return book_html.split("<body>", 1)[1]


def plain(fragment):
    """Readable text of an HTML fragment: <sup>8</sup> -> ^(8), minus sign normalised, entities decoded."""
    s = re.sub(r"<sup>(.*?)</sup>", r"^(\1)", fragment)
    s = re.sub(r"<sub>(.*?)</sub>", r"_(\1)", s)
    s = re.sub(r"<br\s*/?>|</p>|</div>|</li>|</tr>|</h\d>|</table>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    return s.replace("−", "-").replace(" ", " ")


def pdf_pages(pdf, layout=False):
    cmd = ["pdftotext"] + (["-layout"] if layout else []) + [str(pdf), "-"]
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.split("\f")
