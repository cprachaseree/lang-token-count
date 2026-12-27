"""Draw the README charts from results.csv as SVG files, using only the
standard library.

    python make_charts.py
"""

import csv
from collections import defaultdict
from html import escape
from pathlib import Path

from_results = defaultdict(dict)  # {model: {(type, language): tokens}}
LANGUAGES = ["English", "Thai", "Chinese"]
OUT = Path("charts")
W = 760
THEMES = {
    "light": dict(bg="#ffffff", ink="#191919", muted="#666666", axis="#d9d9d9",
                  English="#257de0", Thai="#f47230", Chinese="#00b894"),
    "dark": dict(bg="#191919", ink="#efefef", muted="#9c9c9c", axis="#444444",
                 English="#338ced", Thai="#e76624", Chinese="#00a888"),
}
# Model name, ID, input price in USD per 1M tokens (December 2026)
PRICES = [
    ("Fable 5.2", "claude-fable-5-2", 8.00),
    ("Opus 5.6", "claude-opus-5-6", 4.00),
    ("Sonnet 5.6", "claude-sonnet-5-6", 2.00),
    ("Haiku 5.5", "claude-haiku-5-5", 0.10),
    ("Opus 4.6", "claude-opus-4-6", 5.00),
    ("Haiku 4.5", "claude-haiku-4-5", 1.00),
]
NEW, OLD = "claude-opus-5-6", "claude-opus-4-6"


def text(x, y, s, fill, size=13, anchor="start", weight=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')


def bar(x, y, width, height, fill):
    """Horizontal bar: square at the baseline, rounded at the data end."""
    r = min(4, width / 2)
    return (f'<path fill="{fill}" d="M{x:.1f},{y:.1f}h{width - r:.1f}q{r},0 {r},{r}'
            f'v{height - 2 * r:.1f}q0,{r} -{r},{r}h-{width - r:.1f}z"/>')


def legend(t, y):
    parts, x = [], 24
    for lang in LANGUAGES:
        parts.append(f'<rect x="{x}" y="{y - 10}" width="12" height="12" rx="3" fill="{t[lang]}"/>')
        parts.append(text(x + 18, y, lang, t["ink"]))
        x += 90
    return parts


def save(name, title, subtitle, height, draw):
    for theme, t in THEMES.items():
        body = [text(24, 34, title, t["ink"], 17, weight=600),
                text(24, 55, subtitle, t["muted"])] + draw(t)
        (OUT / f"{name}-{theme}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" '
            f'height="{height}" role="img" font-family="system-ui, -apple-system, \'Segoe UI\', '
            f'Helvetica, Arial, sans-serif"><title>{escape(title)}</title>'
            f'<rect width="{W}" height="{height}" rx="8" fill="{t["bg"]}"/>'
            + "\n".join(body) + "</svg>\n", encoding="utf-8", newline="\n")


def grouped(name, title, subtitle, groups, fmt):
    """groups: [(label, second line, {language: value})], one bar per language."""
    left, right, top, thick, gap = 176, 90, 104, 16, 22
    step = 3 * thick + 4 + gap
    height = top + step * len(groups) + 4
    biggest = max(v for *_, values in groups for v in values.values())

    def draw(t):
        out = legend(t, 82)
        for i, (label, note, values) in enumerate(groups):
            y = top + i * step
            middle = y + (3 * thick + 4) / 2
            out.append(text(left - 14, middle + (-3 if note else 5), label, t["ink"], anchor="end", weight=600))
            if note:
                out.append(text(left - 14, middle + 14, note, t["muted"], 12, "end"))
            for j, lang in enumerate(LANGUAGES):
                width = max(2, values[lang] / biggest * (W - left - right))
                by = y + j * (thick + 2)
                out.append(bar(left, by, width, thick, t[lang]))
                out.append(text(left + width + 7, by + 12.5, fmt(values[lang]), t["ink"]))
            out.append(f'<path d="M{left},{y - 5}v{3 * thick + 14}" stroke="{t["axis"]}"/>')
        return out

    save(name, title, subtitle, height, draw)


def per_text(counts, kinds):
    """One panel per language with shared rows, so each value has its own bar."""
    left, top, row, panel = 272, 104, 24, 158
    biggest = max(counts.values())

    def draw(t):
        out = []
        for j, lang in enumerate(LANGUAGES):
            x = left + j * panel
            out.append(f'<rect x="{x}" y="74" width="12" height="12" rx="3" fill="{t[lang]}"/>')
            out.append(text(x + 18, 84, lang, t["ink"], weight=600))
            for i, (kind, _) in enumerate(kinds):
                n = counts[kind, lang]
                width = n / biggest * (panel - 48)
                y = top + i * row
                out.append(bar(x, y, width, 14, t[lang]))
                out.append(text(x + width + 6, y + 11.5, str(n), t["ink"], 12))
            out.append(f'<path d="M{x},{top - 4}v{row * len(kinds)}" stroke="{t["axis"]}"/>')
        for i, (_, english) in enumerate(kinds):
            out.append(text(left - 12, top + i * row + 11.5, english, t["ink"], 12, "end"))
        return out

    save("per-text", "Thai takes the most tokens on almost every text",
         "Tokens per text on current Claude models. Each row is the same text in all three languages.",
         top + row * len(kinds) + 14, draw)


def main():
    OUT.mkdir(exist_ok=True)
    kinds = {}
    with open("results.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            from_results[r["model"]][r["type"], r["language"]] = int(r["adjusted_tokens"])
            if r["language"] == "English":
                kinds[r["type"]] = r["text"]
    totals = {m: {lang: sum(n for (_, l), n in c.items() if l == lang) for lang in LANGUAGES}
              for m, c in from_results.items()}

    grouped("totals", "Thai takes about twice as many tokens as English on current models",
            "Total tokens for the same 17 texts, by tokenizer",
            [("Newer tokenizer", "4 current models", totals[NEW]),
             ("Older tokenizer", "Opus 4.6, Haiku 4.5", totals[OLD])], str)
    per_text(from_results[NEW], list(kinds.items()))
    grouped("cost", "Thai costs the most to send on every model",
            "Input cost of sending all 17 texts 1 million times, in US dollars",
            [(name, f"${price:.2f} per 1M tokens", {l: n * price for l, n in totals[m].items()})
             for name, m, price in PRICES],
            lambda v: f"${v:,.0f}")
    grouped("context", "On current models, about half as much Thai fits in the context window",
            "Copies of the 17-text set that fit, leaving no room for a reply",
            [(label, note, {l: size // n for l, n in totals[m].items()}) for label, note, size, m in [
                ("1M tokens", "4 current models", 1_000_000, NEW),
                ("1M tokens", "Opus 4.6", 1_000_000, OLD),
                ("200K tokens", "Haiku 4.5", 200_000, "claude-haiku-4-5")]],
            lambda v: f"{v:,}")
    grouped("web-data", "English has about 128 times more web pages than Thai",
            "Share of pages in Common Crawl CC-MAIN-2026-51, by main language",
            [("Web pages", "", {"English": 44.19, "Thai": 0.35, "Chinese": 4.42})],
            lambda v: f"{v:.2f}%")


if __name__ == "__main__":
    main()
