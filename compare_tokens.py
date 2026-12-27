"""Compare how many tokens the same text takes in English, Thai and Chinese
across Claude models, using the free token counting endpoint.

    python compare_tokens.py
    python compare_tokens.py --models claude-opus-5-6 claude-haiku-4-5
    python compare_tokens.py --detail claude-haiku-4-5 --raw
"""

import argparse
import csv
import sys
from concurrent.futures import ThreadPoolExecutor

import anthropic

LANGUAGES = ["English", "Thai", "Chinese"]

# (kind, label, English, Thai, Chinese). Add or change rows freely.
TEXTS = [
    ("word", "Common noun", "water", "น้ำ", "水"),
    ("word", "Greeting", "hello", "สวัสดี", "你好"),
    ("word", "Verb", "eat", "กิน", "吃"),
    ("word", "Long word", "internationalization", "การทำให้เป็นสากล", "国际化"),
    ("sentence", "Simple statement", "The cat drinks milk.", "แมวดื่มนม", "猫喝牛奶。"),
    ("sentence", "Question", "Where is the train station?", "สถานีรถไฟอยู่ที่ไหน", "火车站在哪里？"),
    ("sentence", "Command", "Please close the door.", "กรุณาปิดประตู", "请关门。"),
    ("sentence", "Negative, past", "I did not go to work yesterday.", "เมื่อวานฉันไม่ได้ไปทำงาน", "我昨天没去上班。"),
    ("sentence", "Passive", "The window was broken by the boy.", "หน้าต่างถูกเด็กผู้ชายทำแตก", "窗户被男孩打破了。"),
    ("sentence", "Comparison", "This book is more expensive than that one.", "หนังสือเล่มนี้แพงกว่าเล่มนั้น", "这本书比那本贵。"),
    ("sentence", "Conditional", "If it rains tomorrow, we will stay home.", "ถ้าพรุ่งนี้ฝนตก เราจะอยู่บ้าน", "如果明天下雨，我们就待在家里。"),
    ("sentence", "Relative clause", "The woman who lives next door is a doctor.", "ผู้หญิงที่อยู่ข้างบ้านเป็นหมอ", "住在隔壁的女人是医生。"),
    ("sentence", "Particle: statement", "You like coffee.", "คุณชอบกาแฟ", "你喜欢咖啡。"),
    ("sentence", "Particle: question", "Do you like coffee?", "คุณชอบกาแฟไหม", "你喜欢咖啡吗？"),
    ("sentence", "Time: habit", "I eat rice every day.", "ฉันกินข้าวทุกวัน", "我每天吃米饭。"),
    ("sentence", "Time: past", "I ate rice yesterday.", "เมื่อวานฉันกินข้าว", "我昨天吃了米饭。"),
    ("sentence", "Time: future", "I will eat rice tomorrow.", "พรุ่งนี้ฉันจะกินข้าว", "我明天吃米饭。"),
]

# model ID: (tokenizer generation, input price in USD per 1M tokens, Dec 2026)
MODELS = {
    "claude-fable-5-2": ("newer", 8.00),
    "claude-opus-5-6": ("newer", 4.00),
    "claude-sonnet-5-6": ("newer", 2.00),
    "claude-haiku-5-5": ("newer", 0.10),  # prompts up to 100K tokens
    "claude-opus-4-6": ("older", 5.00),
    "claude-haiku-4-5": ("older", 1.00),
}

# One-token texts used to estimate message overhead. Chinese has its own because
# the older tokenizer adds one more formatting token before Chinese text.
PROBES = {"English": ".", "Thai": ".", "Chinese": "。"}


def count(client, model, text):
    return client.messages.count_tokens(
        model=model, messages=[{"role": "user", "content": text}]
    ).input_tokens


def measure(client, model):
    """Return ({language: overhead}, {(row, language): raw tokens}) for one model."""
    # The first call runs alone, so a bad model or login fails only once.
    probes = {p: count(client, model, p) - 1 for p in dict.fromkeys(PROBES.values())}
    overhead = {lang: probes[p] for lang, p in PROBES.items()}
    keys = [(r, lang) for r in range(len(TEXTS)) for lang in LANGUAGES]
    texts = [TEXTS[r][2 + LANGUAGES.index(lang)] for r, lang in keys]
    with ThreadPoolExecutor(max_workers=8) as pool:
        counts = list(pool.map(lambda t: count(client, model, t), texts))
    return overhead, dict(zip(keys, counts))


def total(counts, lang, kind=None):
    return sum(
        n for (r, l), n in counts.items()
        if l == lang and kind in (None, TEXTS[r][0])
    )


def print_summary(results):
    print("\nTotal tokens for the whole test set")
    print("Cost = input price of sending the set 1 million times, text only")
    print(f"{'Model':<20}{'Tokenizer':<11}{'EN':>6}{'TH':>6}{'ZH':>6}"
          f"{'TH/EN':>8}{'ZH/EN':>8}{'EN $':>10}{'TH $':>10}{'ZH $':>10}")
    for model, counts in results.items():
        generation, price = MODELS.get(model, ("?", None))
        en, th, zh = (total(counts, lang) for lang in LANGUAGES)
        costs = "".join(
            f"{n * price:>10,.2f}" if price is not None else f"{'?':>10}"
            for n in (en, th, zh)
        )
        print(f"{model:<20}{generation:<11}{en:>6}{th:>6}{zh:>6}"
              f"{th / en:>8.2f}{zh / en:>8.2f}{costs}")


def print_tokenizers(results):
    groups = []
    for model, counts in results.items():
        for models, seen in groups:
            if seen == counts:
                models.append(model)
                break
        else:
            groups.append(([model], counts))
    print("\nModels with identical counts on every text")
    for models, _ in groups:
        print("  " + ", ".join(models))

    old = next((m for m in results if MODELS.get(m, "?")[0] == "older"), None)
    new = next((m for m in results if MODELS.get(m, "?")[0] == "newer"), None)
    if old and new:
        print(f"\nChange from older to newer tokenizer ({old} -> {new})")
        for lang in LANGUAGES:
            a, b = total(results[old], lang), total(results[new], lang)
            print(f"  {lang:<8}{a:>5} -> {b:<5}{(b / a - 1) * 100:+.0f}%")


def print_detail(model, counts):
    print(f"\nTokens per text: {model}")
    print(f"{'Type':<22}{'EN':>5}{'TH':>5}{'ZH':>5}{'TH/EN':>8}{'ZH/EN':>8}   English text")

    def line(label, values, note=""):
        en, th, zh = values
        ratios = f"{th / en:>8.2f}{zh / en:>8.2f}" if en > 0 else f"{'-':>8}{'-':>8}"
        print(f"{label:<22}{en:>5}{th:>5}{zh:>5}{ratios}   {note}".rstrip())

    for r, row in enumerate(TEXTS):
        line(row[1], [counts[r, lang] for lang in LANGUAGES], row[2])
    line("ALL WORDS", [total(counts, lang, "word") for lang in LANGUAGES])
    line("ALL SENTENCES", [total(counts, lang, "sentence") for lang in LANGUAGES])

    print(f"\n{'Language':<10}{'Characters':>11}{'UTF-8 bytes':>13}{'Tokens':>8}{'Tokens/char':>13}")
    for i, lang in enumerate(LANGUAGES):
        chars = sum(len(row[2 + i]) for row in TEXTS)
        size = sum(len(row[2 + i].encode("utf-8")) for row in TEXTS)
        tokens = total(counts, lang)
        print(f"{lang:<10}{chars:>11}{size:>13}{tokens:>8}{tokens / chars:>13.2f}")


def write_csv(path, raw, overheads):
    # utf-8-sig lets Excel recognise the Thai and Chinese text.
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        out = csv.writer(f)
        out.writerow(["model", "kind", "type", "language", "text", "characters",
                      "utf8_bytes", "raw_tokens", "overhead", "adjusted_tokens"])
        for model, counts in raw.items():
            for (r, lang), n in counts.items():
                text = TEXTS[r][2 + LANGUAGES.index(lang)]
                out.writerow([model, TEXTS[r][0], TEXTS[r][1], lang, text, len(text),
                              len(text.encode("utf-8")), n, overheads[model][lang],
                              n - overheads[model][lang]])


def run(client, args):
    raw, overheads = {}, {}
    for model in args.models:
        try:
            overheads[model], raw[model] = measure(client, model)
            sizes = ", ".join(f"{lang} {n}" for lang, n in overheads[model].items())
            print(f"Counted {model} (approximate message overhead: {sizes})")
        except anthropic.AuthenticationError:
            sys.exit("Claude rejected the credentials. Check your API key or sign in again.")
        except anthropic.RateLimitError:
            print(f"Skipped {model}: rate limit reached. Try again in a minute.")
        except anthropic.APIStatusError as e:
            print(f"Skipped {model}: API error {e.status_code}: {e.message}")
        except anthropic.APIConnectionError:
            sys.exit("Could not reach the Claude API. Check your internet connection.")
    if not raw:
        sys.exit("No model could be counted.")

    if args.raw:
        shown = raw
        print("\nShowing raw counts, including message overhead.")
    else:
        shown = {m: {(r, lang): n - overheads[m][lang] for (r, lang), n in c.items()}
                 for m, c in raw.items()}
        print("\nCounts are approximate: message overhead is estimated and subtracted.")

    print_summary(shown)
    print_tokenizers(shown)
    detail = args.detail if args.detail in shown else next(iter(shown))
    if detail != args.detail:
        print(f"\nNo counts for {args.detail}, so showing {detail} instead.")
    print_detail(detail, shown[detail])
    write_csv(args.csv, raw, overheads)
    print(f"\nSaved every count to {args.csv}")


def main():
    # Windows consoles may default to an encoding without Thai or Chinese.
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Compare Claude token counts by language.")
    parser.add_argument("--models", nargs="+", default=list(MODELS), help="model IDs to count with")
    parser.add_argument("--detail", default="claude-opus-5-6", help="model for the per-text table")
    parser.add_argument("--raw", action="store_true", help="keep message overhead in the counts")
    parser.add_argument("--csv", default="results.csv", help="output file")
    args = parser.parse_args()

    client = anthropic.Anthropic()
    if not (client.api_key or client.auth_token or getattr(client, "credentials", None)):
        sys.exit("No Claude credentials found. Run `ant auth login` or set "
                 "ANTHROPIC_API_KEY, then try again. See README.md.")
    run(client, args)


if __name__ == "__main__":
    main()
