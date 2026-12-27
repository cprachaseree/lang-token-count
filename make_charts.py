"""Draw the README charts from results.csv as SVG files, using only the
standard library.

    python make_charts.py
"""

import csv
import math
from collections import defaultdict
from html import escape
from pathlib import Path

from_results = defaultdict(dict)  # {model: {(type, language): tokens}}
LANGUAGES = ["English", "Thai", "Chinese"]
OUT = Path("charts")
W = 760
THEMES = {
    "light": dict(bg="#ffffff", ink="#191919", muted="#666666", axis="#d9d9d9",
                  English="#257de0", Thai="#f47230", Chinese="#00b894", other="#6a4ce2"),
    "dark": dict(bg="#191919", ink="#efefef", muted="#9c9c9c", axis="#444444",
                 English="#338ced", Thai="#e76624", Chinese="#00a888", other="#9887ef"),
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
            f'Helvetica, Arial, \'Noto Sans Thai\', \'Noto Sans CJK SC\', sans-serif"><title>{escape(title)}</title>'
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


def simple(name, title, subtitle, rows, biggest):
    """rows: [(label, second line, value, value text, colour name)]"""
    left, right, top, step = 250, 90, 84, 46

    def draw(t):
        out = []
        for i, (label, note, value, shown, colour) in enumerate(rows):
            y = top + i * step
            out.append(text(left - 14, y + (8 if note else 15), label, t["ink"], anchor="end", weight=600))
            if note:
                out.append(text(left - 14, y + 24, note, t["muted"], 12, "end"))
            width = value / biggest * (W - left - right)
            if width:
                out.append(bar(left, y, width, 20, t[colour]))
            out.append(text(left + width + 7, y + 15, shown, t["ink"]))
        out.append(f'<path d="M{left},{top - 8}v{step * len(rows) - 10}" stroke="{t["axis"]}"/>')
        return out

    save(name, title, subtitle, top + step * len(rows) + 4, draw)


def conversation(totals):
    """A chat where every turn adds text worth 1,000 tokens in English."""
    per_turn = {l: 1000 * totals[NEW][l] / totals[NEW]["English"] for l in LANGUAGES}
    limit, last = 1_000_000, 1000
    left, right, top, bottom, height = 64, 40, 84, 336, 400

    def px(turn):
        return left + turn / last * (W - left - right)

    def py(tokens):
        return bottom - tokens / 1_200_000 * (bottom - top)

    def draw(t):
        out = []
        for n in range(0, 1_200_001, 200_000):
            if n != limit:
                out.append(f'<path d="M{left},{py(n):.1f}H{W - right}" stroke="{t["axis"]}"/>')
            out.append(text(left - 10, py(n) + 4, "0" if n == 0 else f"{n / 1e6:g}M" if n >= 1e6 else f"{n // 1000}K", t["muted"], 12, "end"))
        for turn in range(0, last + 1, 200):
            out.append(text(px(turn), bottom + 20, f"{turn:,}", t["muted"], 12, "middle"))
        out.append(text((left + W - right) / 2, bottom + 44, "Turns in the conversation", t["muted"], 12, "middle"))
        out.append(f'<path d="M{left},{py(limit):.1f}H{W - right}" stroke="{t["muted"]}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        out.append(text(left + 8, py(limit) - 8, "Context window limit: 1M tokens", t["muted"], 12))
        for lang in ("English", "Thai"):
            full = min(last, int(limit / per_turn[lang]))
            x, y = px(full), py(limit)
            out.append(f'<path d="M{px(0):.1f},{py(0):.1f}L{x:.1f},{y:.1f}" stroke="{t[lang]}" stroke-width="2" stroke-linecap="round"/>')
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{t[lang]}" stroke="{t["bg"]}" stroke-width="2"/>')
            anchor, dx = ("end", 0) if lang == "English" else ("middle", 0)
            out.append(text(x + dx, y - 14, f"{lang}: full at turn {full:,}", t["ink"], anchor=anchor, weight=600))
        return out

    save("conversation", "A Thai conversation fills the context window in about half the turns",
         "Calculated from the measured ratios. Each turn adds text worth 1,000 tokens in English. Chinese is like English.",
         height, draw)

    turns = 100
    sent = {l: per_turn[l] * turns * (turns + 1) / 2 for l in LANGUAGES}
    cost = {l: n * 4.00 / 1e6 for l, n in sent.items()}
    simple("conversation-cost", "Resending the history makes long chats expensive, most of all in Thai",
           f"Calculated input cost of a {turns}-turn chat on Opus 5.6, without prompt caching",
           [(l, f"{sent[l] / 1e6:.2f}M tokens sent", cost[l], f"${cost[l]:.2f}", l) for l in LANGUAGES],
           max(cost.values()))


def published_studies():
    simple("language-gap", "The gap between languages widens as the context gets longer",
           "Accuracy gap in points between the five languages with most and least data (OneRuler, 26 languages)",
           [("8K tokens", "", 11, "11 points", "other"), ("128K tokens", "", 34, "34 points", "other")], 40)
    simple("language-accuracy", "A low token count doesn't guarantee good answers",
           "Average accuracy at finding facts in 64K and 128K token texts (OneRuler). Thai was not tested.",
           [("Polish", "best of 26", 88, "88%", "other"), ("English", "6th", 83.9, "83.9%", "English"),
            ("Chinese", "4th from last", 62.1, "62.1%", "Chinese")], 100)
    simple("compression", "Summarising a chat often loses the user's rules",
           "Results from Lost in Context Compaction (2026)",
           [("Rules kept", "ordinary summary", 17, "17%", "other"),
            ("Rules kept", "rules stored separately", 90, "over 90%", "other"),
            ("Emails deleted without approval", "before summarising", 0, "0 of 100 sessions", "other"),
            ("Emails deleted without approval", "after summarising", 30, "30 of 100 sessions", "other")], 100)


def split_picture(name, title, subtitle, rows, footer):
    """rows: [(label, second line, language, [(piece, tokens)])]

    Each piece is a box, with one numbered cell under it for every token.
    """
    left, top, step, cell, gap = 176, 84, 92, 38, 6
    height = top + step * len(rows) + 20 * len(footer) + 6

    def draw(t):
        out = []
        for i, (label, note, lang, pieces) in enumerate(rows):
            y, x, token = top + i * step, left, 0
            out.append(text(left - 14, y + 24, label, t["ink"], anchor="end", weight=600))
            out.append(text(left - 14, y + 42, note, t["muted"], 12, "end"))
            for piece, count in pieces:
                width = max(count * cell, 14 + 11 * len(piece))
                out.append(f'<rect x="{x:.1f}" y="{y}" width="{width:.1f}" height="36" rx="4" fill="{t[lang]}" opacity="0.18"/>')
                out.append(text(x + width / 2, y + 25, piece, t["ink"], 19, "middle"))
                each = (width - 2 * (count - 1)) / count
                for j in range(count):
                    token += 1
                    cx = x + j * (each + 2)
                    out.append(f'<rect x="{cx:.1f}" y="{y + 40}" width="{each:.1f}" height="6" rx="2" fill="{t[lang]}"/>')
                    out.append(text(cx + each / 2, y + 60, str(token), t["muted"], 12, "middle"))
                x += width + gap
        for k, line in enumerate(footer):
            out.append(text(24, top + step * len(rows) + 8 + 20 * k, line, t["muted"], 12))
        return out

    save(name, title, subtitle, height, draw)


def token_splits():
    # Worked out on 27 December 2026 from token counts. A cut is kept where the
    # counts of the text before and after it add up to the count of the whole.
    newer = [("You", 1), ("·like", 1), ("·c", 1), ("off", 1), ("ee", 1), (".", 1)]
    split_picture("split-languages", "The same sentence splits very differently in each language",
                  "“You like coffee.” on current Claude models. Each numbered bar is one token.",
                  [("English", "6 tokens", "English", newer),
                   ("Thai", "12 tokens", "Thai", [("คุณช", 4), ("อบก", 3), ("า", 1), ("แฟ", 4)]),
                   ("Chinese", "10 tokens", "Chinese",
                    [("你", 1), ("喜", 2), ("欢", 2), ("咖", 2), ("啡", 2), ("。", 1)])],
                  ["Estimated from token counts. A dot (·) marks a space.",
                   "Boxes with several bars hold several tokens whose exact boundaries can't be seen from counts."])
    split_picture("split-models", "The newer tokenizer cuts “coffee” into three pieces",
                  "The same English sentence on two Claude models. Each numbered bar is one token.",
                  [("Opus 5.6", "newer, 6 tokens", "English", newer),
                   ("Opus 4.6", "older, 4 tokens", "English",
                    [("You", 1), ("·like", 1), ("·coffee", 1), (".", 1)])],
                  ["Estimated from token counts. A dot (·) marks a space."])


def predicted_loss(tokens, parameters=7e9):
    """Corrected Chinchilla fit, https://arxiv.org/html/2404.10102v2"""
    return 1.8172 + 482.01 / parameters ** 0.3478 + 2085.43 / tokens ** 0.3658


def scaling_loss():
    # FineWeb tokens for English, FineWeb2 words for Thai and Chinese.
    data = {"English": 18.527e12, "Chinese": 543.5e9, "Thai": 24.66e9}
    left, right, top, bottom, height = 64, 40, 84, 356, 420
    low, high, y_low, y_high = 9.5, 14, 1.9, 2.7  # log10(tokens), loss

    def px(tokens):
        return left + (math.log10(tokens) - low) / (high - low) * (W - left - right)

    def py(loss):
        return bottom - (loss - y_low) / (y_high - y_low) * (bottom - top)

    def draw(t):
        a, b = px(5e9), px(500e9)
        out = [f'<rect x="{a:.1f}" y="{top}" width="{b - a:.1f}" height="{bottom - top}" fill="{t["axis"]}" opacity="0.35"/>',
               text((a + b) / 2, top + 18, "Data range the formula was fitted on", t["muted"], 12, "middle")]
        for loss in (1.9, 2.1, 2.3, 2.5, 2.7):
            out.append(f'<path d="M{left},{py(loss):.1f}H{W - right}" stroke="{t["axis"]}"/>')
            out.append(text(left - 10, py(loss) + 4, f"{loss:.1f}", t["muted"], 12, "end"))
        for tokens, label in ((1e10, "10B"), (1e11, "100B"), (1e12, "1T"), (1e13, "10T"), (1e14, "100T")):
            out.append(text(px(tokens), bottom + 20, label, t["muted"], 12, "middle"))
        out.append(text((left + W - right) / 2, bottom + 44, "Training tokens (each step is 10 times more)", t["muted"], 12, "middle"))
        floor = predicted_loss(math.inf)
        out.append(f'<path d="M{left},{py(floor):.1f}H{W - right}" stroke="{t["muted"]}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        out.append(text(left + 8, py(floor) + 17, f"Lowest possible at this model size: {floor:.2f}", t["muted"], 12))
        points = [10 ** (low + i * (high - low) / 120) for i in range(121)]
        curve = "L".join(f"{px(d):.1f},{py(predicted_loss(d)):.1f}" for d in points if predicted_loss(d) <= y_high)
        out.append(f'<path d="M{curve}" fill="none" stroke="{t["ink"]}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
        for lang, d in data.items():
            x, y = px(d), py(predicted_loss(d))
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{t[lang]}" stroke="{t["bg"]}" stroke-width="2"/>')
            out.append(text(x + 10, y - 12, f"{lang} {predicted_loss(d):.2f}", t["ink"], weight=600))
        return out

    save("scaling-loss", "More data lowers predicted loss, but by less each time",
         "Illustration, not a measurement. Predicted loss for a separate 7-billion-parameter model per language.",
         height, draw)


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
    scaling_loss()
    conversation(totals)
    published_studies()
    token_splits()


if __name__ == "__main__":
    main()
