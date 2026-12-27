# Token counts by language

How many tokens does the same text take in English, Thai and Chinese, and does it depend on the Claude model? `compare_tokens.py` counts 17 matched texts (single words and different grammar structures) in three languages across six Claude models.

It uses Claude's [token counting endpoint](https://platform.claude.com/docs/en/build-with-claude/token-counting), which is free, rate limited and generates no reply. Your Console account still needs a credit balance, or the API refuses the request.

## Results

Run on 27 December 2026. Totals for all 17 texts, with message overhead removed:

| Tokenizer | Models | English | Thai | Chinese | Thai / English | Chinese / English |
|---|---|---|---|---|---|---|
| Newer | Fable 5.2, Opus 5.6, Sonnet 5.6, Haiku 5.5 | 137 | 284 | 138 | 2.07x | 1.01x |
| Older | Opus 4.6, Haiku 4.5 | 93 | 284 | 138 | 3.05x | 1.48x |

- **Thai needs about twice as many tokens as English** on current models. Chinese needs about the same as English.
- **The model only matters through its tokenizer.** All four newer models gave identical counts on every text, and so did both older ones.
- **The newer tokenizer raised only the English counts**, by 47% on these short texts. Every Thai and Chinese text kept the same count. The gap between languages narrowed because English went up, not because Thai or Chinese went down.
- **One word is not always one token.** "water" and 水 take one token each, but น้ำ takes five.

Tokens per text. Thai and Chinese counts are the same on both tokenizers:

| Type | English text | English | Thai | Chinese | English (older tokenizer) |
|---|---|---|---|---|---|
| Common noun | water | 1 | 5 | 1 | 1 |
| Greeting | hello | 2 | 6 | 2 | 1 |
| Verb | eat | 2 | 3 | 2 | 1 |
| Long word | internationalization | 4 | 12 | 3 | 2 |
| Simple statement | The cat drinks milk. | 9 | 9 | 9 | 5 |
| Question | Where is the train station? | 7 | 20 | 8 | 6 |
| Command | Please close the door. | 6 | 11 | 4 | 5 |
| Negative, past | I did not go to work yesterday. | 11 | 24 | 9 | 8 |
| Passive | The window was broken by the boy. | 10 | 25 | 11 | 8 |
| Comparison | This book is more expensive than that one. | 11 | 27 | 9 | 9 |
| Conditional | If it rains tomorrow, we will stay home. | 16 | 33 | 16 | 11 |
| Relative clause | The woman who lives next door is a doctor. | 14 | 30 | 13 | 10 |
| Particle: statement | You like coffee. | 6 | 12 | 10 | 4 |
| Particle: question | Do you like coffee? | 8 | 14 | 12 | 5 |
| Time: habit | I eat rice every day. | 8 | 16 | 9 | 6 |
| Time: past | I ate rice yesterday. | 10 | 16 | 11 | 5 |
| Time: future | I will eat rice tomorrow. | 12 | 21 | 9 | 6 |

This is a small set of short texts, so expect different ratios on longer or more specialised writing. Every count is in [results.csv](results.csv).

## Run it

You need Python 3.10 or later.

```
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
ant auth login                  # or set ANTHROPIC_API_KEY
python compare_tokens.py
```

`ant` is [Anthropic's command line tool](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart). Signing in needs a Claude Console account, which is separate from claude.ai. On Windows, clone into a folder with a short path, or installing the packages can fail.

| Option | What it does |
|---|---|
| `--models ID ...` | Count with only these models |
| `--detail ID` | Model for the per-text table (default `claude-opus-5-6`) |
| `--raw` | Keep message overhead in the counts |
| `--csv FILE` | Output file (default `results.csv`) |

To test your own text, edit the `TEXTS` list at the top of the script.

## How the counts work

- **Overhead:** each count includes about 7 or 8 tokens of message formatting, which would swamp a one-word text. For each model, the script counts a message that is only a full stop (`.` for English and Thai, `。` for Chinese), assumes it is one token, and subtracts the rest. Chinese is measured separately because the older tokenizer adds one more formatting token before Chinese text. Repeating each sentence several times and working backwards gave the same overhead for every English and Chinese sentence and for most Thai ones. Adjusted counts are still approximate.
- **Models:** the docs say Claude 4.7 and later use a newer tokenizer that produces roughly 30% more tokens, depending on the content. The script includes two older models to show that change in each language.
- **Punctuation:** the English and Chinese sentences end with punctuation. Thai normally doesn't, so the Thai sentences have slightly less to count.
- **Translations:** they were written by Claude and have not been checked by native speakers. Corrections are welcome.
- **Prices:** these are Anthropic's list prices from December 2026 and may change.

## Tokens and context

**Tokens** are the chunks of text a model reads and writes. A token can be a whole word, part of a word, a character, or part of a character, so one word is not always one token.

**Languages differ** because a tokenizer learns common chunks from sample text. Languages that appear often tend to get longer chunks, and so need fewer tokens. Thai has no spaces between words and uses combining vowel and tone marks. Chinese puts more meaning into each character, so it can use more tokens per character but still need few per sentence.

**Grammar matters too.** English often changes the verb or adds helper words, while Thai and Chinese keep the verb and use time words or particles:

| | English | Thai | Chinese |
|---|---|---|---|
| Statement | You like coffee. | คุณชอบกาแฟ | 你喜欢咖啡。 |
| Question | **Do** you like coffee? | คุณชอบกาแฟ**ไหม** | 你喜欢咖啡**吗**？ |
| Habit | I **eat** rice every day. | ฉัน**กิน**ข้าวทุกวัน | 我每天**吃**米饭。 |
| Past | I **ate** rice yesterday. | เมื่อวานฉัน**กิน**ข้าว | 我昨天**吃**了米饭。 |
| Future | I **will eat** rice tomorrow. | พรุ่งนี้ฉันจะ**กิน**ข้าว | 我明天**吃**米饭。 |

These few examples illustrate the idea. They don't prove a general rule.

**The [context window](https://platform.claude.com/docs/en/build-with-claude/context-windows)** is a model's working memory for a request: system prompt, tools, conversation history, files and the new reply, including its thinking. It is 1M tokens on most current Claude models.

- The API normally keeps no memory between requests, so the whole conversation is sent again each turn. Long chats cost more per turn.
- A language that needs more tokens costs more and fits less text in the same window.
- Accuracy and recall can fall as the context grows, even before it is full.
- Prompt caching makes repeated text cheaper but does not free up space. Compaction does, by summarising older messages.

## Research background

Most of these studies used older, non-Claude tokenizers, so they don't predict this script's results. Some were read only as abstracts.

- **Length:** the same text can differ by up to about 15x between languages in some tokenizers ([Petrov et al., 2023](https://arxiv.org/abs/2305.15425)).
- **Cost:** a study of 22 languages found that speakers of many languages pay more for worse results ([Ahia et al., 2023](https://aclanthology.org/2023.emnlp-main.614/)).
- **Quality:** more tokens per word went with lower accuracy in all 50 model and subject pairs tested, 12 of them significant after correction ([Lundin et al.](https://arxiv.org/html/2509.05486)). This is a correlation: languages with more tokens per word also tend to have less training data. The study covered African languages, not Thai or Chinese.
- **Thai:** GPT-2's tokenizer needed 3.8x more tokens for Thai than a small Thai-trained one (earlier work cited in the [Typhoon paper](https://arxiv.org/html/2312.13951v1)).
- **Chinese:** splitting characters into smaller parts gave shorter sequences with similar task performance ([Si et al.](https://arxiv.org/abs/2106.00400)).

### Training data

No language breakdown was found for Claude's training data. Public web data gives a rough idea of how much text exists:

| Source | English | Chinese | Thai |
|---|---|---|---|
| [Common Crawl](https://commoncrawl.github.io/cc-crawl-statistics/plots/languages) CC-MAIN-2026-51, share of pages | 44.19% | 4.42% | 0.35% |
| [Llama 2 training data](https://arxiv.org/pdf/2410.05873) | 89.70% | 0.13% | not listed |
| [FineWeb](https://huggingface.co/datasets/HuggingFaceFW/fineweb) (English) and [FineWeb2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2) | ~18.5T tokens | ~544B words | ~25B words |

### Scaling loss (illustration only)

Loss measures how badly a model predicts the next token, so lower is better. A [corrected fit of the Chinchilla scaling law](https://arxiv.org/html/2404.10102v2) estimates it from parameters `N` and training tokens `D`:

```
L = 1.8172 + 482.01 / N^0.3478 + 2085.43 / D^0.3658
```

Putting the FineWeb amounts into it, with a separate 7-billion-parameter model for each language, gives about 2.03 for English, 2.11 for Chinese and 2.33 for Thai. English has hundreds of times more text than Thai, but the predicted loss differs by only about 0.3.

These are not measurements. The calculation treats words as tokens, uses a formula fitted to Chinchilla's mostly English training runs, and ignores what models carry over between languages. Loss per token also can't be compared directly when languages are split differently. The [ATLAS study](https://arxiv.org/html/2510.22037v2) uses a vocabulary-insensitive loss for this reason. The script does not measure loss.
