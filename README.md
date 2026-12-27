# Token counts by language

How many tokens does the same text take in English, Thai and Chinese, and does it depend on the Claude model?

**On current Claude models, Thai takes about twice as many tokens as English, and Chinese takes about the same.**

## Context

### Tokens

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

### What tokens cost

The Claude API charges per token, so the price of a request depends on how many tokens the text becomes, not on how many words it has:

```
cost = input tokens x input price + output tokens x output price
```

| Model | Input, per 1M tokens | Output, per 1M tokens | Input tokens for $1 | Context window |
|---|---|---|---|---|
| Fable 5.2 | $8.00 | $40.00 | 125,000 | 1M |
| Opus 5.6 | $4.00 | $20.00 | 250,000 | 1M |
| Sonnet 5.6 | $2.00 | $10.00 | 500,000 | 1M |
| Haiku 5.5* | $0.10 | $0.50 | 10,000,000 | 1M |
| Opus 4.6 | $5.00 | $25.00 | 200,000 | 1M |
| Haiku 4.5 | $1.00 | $5.00 | 1,000,000 | 200K |

*\* Haiku 5.5 costs $0.50 for input and $2.50 for output when a prompt is over 100,000 tokens.*

Prices are from the [pricing page](https://platform.claude.com/docs/en/about-claude/pricing) and context sizes from the [models page](https://platform.claude.com/docs/en/models/overview), both checked on 27 December 2026.

- **Output costs five times as much as input** on all six models. A model's thinking is billed as output.
- **Prompt caching** makes repeated input much cheaper. Reading from the cache costs 2.5% to 10% of the input price, depending on the model, but saving text to it costs more than normal input.
- **Batch processing** halves both prices for work that can wait.

### Context windows

The [context window](https://platform.claude.com/docs/en/build-with-claude/context-windows) is a model's working memory for one request. Everything counts towards it: the system prompt, tools, conversation history, files, and the new reply, including its thinking.

- **How big it is:** Anthropic estimates that 1M tokens is about 555,000 words on the newer tokenizer and about 750,000 on the older one.
- **How it fills:** the API normally keeps no memory between requests, so the whole conversation is sent again each turn. If every turn adds 1,000 tokens, turn 10 sends about 10,000 tokens, and the ten turns together send about 55,000.
- **What happens when it is full:** a prompt that is too long is rejected. If the window fills while the model is replying, the reply stops early.
- **Bigger isn't always better:** accuracy and recall can fall as the context grows, even before it is full.
- **How to manage it:** compaction frees space by summarising older messages. Prompt caching lowers the price but does not free space.

### Does using more tokens lower quality?

Often yes, but gradually, and the token count is not the only cause. Quality tends to fall as a context gets longer, so a language that needs more tokens can get there with less actual content. For short requests, the extra tokens probably matter little.

**What more tokens do**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/conversation-dark.svg">
  <img src="charts/conversation-light.svg" alt="Line chart. If each turn adds 1,000 tokens in English, a 1M-token window fills at turn 1,000 in English and turn 482 in Thai.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/conversation-cost-dark.svg">
  <img src="charts/conversation-cost-light.svg" alt="Bar chart of input cost for a 100-turn chat on Opus 5.6 without caching: English $20.20, Thai $41.87, Chinese $20.35.">
</picture>

These two charts are calculated, not measured. They assume the ratios from this test hold for a whole conversation, and leave out the cost of replies. Prompt caching would lower the cost for every language.

- **Accuracy gets less reliable.** A [study of 18 models](https://research.trychroma.com/context-rot) found this as input grew, even on simple tasks. Irrelevant text made it worse. In [a test of long chat histories](https://arxiv.org/abs/2410.10813), chat assistants and long-context models were about 30% less accurate at remembering information spread across many conversations.
- **Details get missed.** Models tend to use information at the start or end of a long input better than information in the middle.
- **Less content fits,** so older messages have to be summarised or dropped sooner, and details can be lost.

**Whether this affects some languages more**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/language-gap-dark.svg">
  <img src="charts/language-gap-light.svg" alt="Bar chart. Accuracy gap between the five languages with most and least data: 11 points at 8K tokens, 34 points at 128K tokens.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/language-accuracy-dark.svg">
  <img src="charts/language-accuracy-light.svg" alt="Bar chart of accuracy at 64K and 128K tokens: Polish 88%, English 83.9%, Chinese 62.1%.">
</picture>

- **The gap grows with length.** In a [26-language benchmark](https://arxiv.org/abs/2503.01996), the accuracy gap between the five languages with the most data and the five with the least grew from 11 points at 8K tokens to 34 points at 128K. Data here means the size of each language's Wikipedia.
- **Splitting words into more pieces is linked to worse results.** [Another multilingual study](https://arxiv.org/pdf/2409.18006) found that models did better on long contexts when text was split less.
- **Token count doesn't explain everything.** The 26-language benchmark also compared languages using the same amount of information instead of the same number of tokens, and the gaps remained. Training data is a likely reason.
- **A low token count doesn't guarantee quality.** In that benchmark, English came 6th and Chinese 4th from last, partly because models often said an answer was missing when it was there.

No direct test of Thai was found. The benchmark did not test Claude, and most of these studies were read only in part, so current Claude models may behave differently.

**What helps**

- Send only the relevant text.
- Put long documents first and the question at the end.
- Start a new chat for a new topic, or summarise long ones.
- For long material in a language that uses many tokens, work in sections and check important details.

### How much is lost by compressing?

Compressing means shortening or summarising a long context so it fits. It can help or hurt, depending on what gets removed, so there is no single loss figure:

| What was measured | Result |
|---|---|
| [Removing irrelevant text before a question](https://arxiv.org/abs/2310.06839) | Up to 21.4% better, with about 4x fewer tokens |
| [Shortening prompts by up to 20x](https://www.microsoft.com/en-us/research/blog/llmlingua-innovating-llm-efficiency-with-prompt-compression/) | About 1.5 points lower on maths problems |
| [Summarising long agent tasks](https://arxiv.org/abs/2610.31778) | Little measurable effect on two models with 1M-token windows, but methods that discarded more cost some models up to 20 points |
| [Keeping the user's side instructions](https://arxiv.org/abs/2608.11242), such as "do not delete any emails until I confirm" | Only 17% survived on average |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/compression-dark.svg">
  <img src="charts/compression-light.svg" alt="Bar chart. Rules kept: 17% with an ordinary summary, over 90% when stored separately. Emails deleted without approval: 0 of 100 sessions before summarising, 30 of 100 after.">
</picture>

The first two tested older models and shorten the prompt automatically. The last two test what happens when a chat or agent summarises its own history.

- **Facts and progress often survive, but rules often don't.** In the side-instructions study, an agent deleted emails without approval in 30 of 100 sessions after its history was summarised, and in none before.
- **Summaries can be wrong, not just incomplete.** [Another study](https://arxiv.org/abs/2611.25673), which included Claude models, found that open problems were sometimes recorded as solved.
- **Repeating it adds up.** In the agent study, more rules were lost each time the history was summarised again.
- **Keeping rules separate helps.** Storing side instructions outside the summary kept over 90% of them. In practice, put important rules in the system prompt or a file, and repeat them after a summary.

A language that needs more tokens reaches the limit sooner, so its conversations would be summarised sooner and more often. That could mean more loss, but this is an inference: no study testing it was found. These papers were read mainly as abstracts.

### Earlier research

Most of these studies used older, non-Claude tokenizers, so they don't predict this script's results. Some were read only as abstracts.

- **Length:** the same text can differ by up to about 15x between languages in some tokenizers ([Petrov et al., 2023](https://arxiv.org/abs/2305.15425)).
- **Cost:** a study of 22 languages found that speakers of many languages pay more for worse results ([Ahia et al., 2023](https://aclanthology.org/2023.emnlp-main.614/)).
- **Quality:** more tokens per word went with lower accuracy in all 50 model and subject pairs tested, 12 of them significant after correction ([Lundin et al.](https://arxiv.org/html/2509.05486)). This is a correlation: languages with more tokens per word also tend to have less training data. The study covered African languages, not Thai or Chinese.
- **Thai:** GPT-2's tokenizer needed 3.8x more tokens for Thai than a small Thai-trained one (earlier work cited in the [Typhoon paper](https://arxiv.org/html/2312.13951v1)).
- **Chinese:** splitting characters into smaller parts gave shorter sequences with similar task performance ([Si et al.](https://arxiv.org/abs/2106.00400)).

#### Training data

No language breakdown was found for Claude's training data. Public web data gives a rough idea of how much text exists:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/web-data-dark.svg">
  <img src="charts/web-data-light.svg" alt="Bar chart. Share of Common Crawl web pages: English 44.19%, Chinese 4.42%, Thai 0.35%.">
</picture>

- **Web pages:** the chart shows [Common Crawl](https://commoncrawl.github.io/cc-crawl-statistics/plots/languages), a public web archive that many AI models draw on.
- **One model's training data:** [Llama 2](https://arxiv.org/pdf/2410.05873) was trained on 89.70% English and 0.13% Chinese. Thai was not listed.
- **Open datasets:** [FineWeb](https://huggingface.co/datasets/HuggingFaceFW/fineweb) has about 18.5 trillion tokens of English. [FineWeb2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2) has about 544 billion words of Chinese and 25 billion of Thai.

#### Scaling loss (illustration only)

A scaling law predicts how good a model gets as it grows and sees more data. This is a [corrected fit of the Chinchilla scaling law](https://arxiv.org/html/2404.10102v2):

```
L  =  E       +  A / N^α           +  B / D^β
L  =  1.8172  +  482.01 / N^0.3478  +  2085.43 / D^0.3658
```

- **`L` (loss)** is how badly the model predicts the next token, on average. Lower is better.
- **`N` (parameters)** is the model's size: how many adjustable numbers it has. Here it is 7 billion.
- **`D` (training tokens)** is how much text the model learns from. This is the only value that differs by language here.
- **`E` (the floor)** is the loss that remains however large the model and data get, because language is never fully predictable.
- **`A` and `α` (alpha)** set how much loss comes from the model being too small, and how fast that shrinks as it grows. At 7 billion parameters this adds 0.18.
- **`B` and `β` (beta)** do the same for having too little data. This adds 0.03 for English, 0.11 for Chinese and 0.33 for Thai.

`E`, `A`, `B`, `α` and `β` were found by fitting the formula to real training runs. `N` and `D` are the values you choose.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/scaling-loss-dark.svg">
  <img src="charts/scaling-loss-light.svg" alt="Line chart of predicted loss falling as training tokens increase, levelling off near 2.00. Thai 2.33 at about 25 billion, Chinese 2.11 at about 544 billion, English 2.03 at about 18.5 trillion.">
</picture>

- **Each extra token helps less.** Ten times more data cuts the data part of the loss by about 57%, and doubling it cuts it by about 22%.
- **More data helps Thai most.** Doubling it would lower Thai's predicted loss by about 0.07, against less than 0.01 for English.
- **The loss gap is much smaller than the data gap.** English has hundreds of times more text than Thai, but the predicted loss differs by only about 0.3.

These are predictions, not measurements, and they are rough:

- The formula was fitted on 5 billion to 500 billion training tokens. English is far beyond that range, and Chinese is just past it.
- The amounts are FineWeb tokens for English but FineWeb2 words for Thai and Chinese, treated as if they were the same unit.
- The fit comes from Chinchilla's mostly English training runs, and ignores what models carry over between languages.
- Loss per token can't be compared directly when languages are split differently. The [ATLAS study](https://arxiv.org/html/2510.22037v2) uses a vocabulary-insensitive loss for this reason.
- They say nothing about Claude, whose size and training data are not public.

## Method

1. **Texts:** 17 items, each written in English, Thai and Chinese: 4 single words and 13 sentences with different grammar, such as questions, passives, comparisons and conditionals. The particle and time sentences change one small piece at a time.
2. **Models:** six Claude models. The [docs](https://platform.claude.com/docs/en/build-with-claude/token-counting) say Claude 4.7 and later use a newer tokenizer that produces roughly 30% more tokens, depending on the content, so two older models are included for comparison.
3. **Counting:** each text is sent on its own to Claude's token counting endpoint, which returns the number of input tokens without generating a reply.
4. **Removing overhead:** Each count includes about 7 or 8 tokens of message formatting, which would swamp a one-word text. For each model, the script counts a message that is only a full stop (`.` for English and Thai, `。` for Chinese), assumes it is one token, and subtracts the rest. Chinese is measured separately because the older tokenizer adds one more formatting token before Chinese text. Repeating each sentence several times and working backwards gave the same overhead for every English and Chinese sentence and for most Thai ones. Adjusted counts are still approximate.
5. **Repeat check:** the whole run was done twice, with identical results.

English and Chinese sentences end with punctuation. Thai normally doesn't, so the Thai sentences have slightly less to count.

To reproduce the results, install `requirements.txt`, set up Claude API credentials and run `python compare_tokens.py`. The texts and models are listed at the top of the script.

## Results

Run on 27 December 2026. Totals for all 17 texts, with message overhead removed:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/totals-dark.svg">
  <img src="charts/totals-light.svg" alt="Bar chart of total tokens. Newer tokenizer: English 137, Thai 284, Chinese 138. Older tokenizer: English 93, Thai 284, Chinese 138.">
</picture>

- **Thai needs about twice as many tokens as English** on current models (2.07x). Chinese needs about the same as English (1.01x). On the older tokenizer the ratios were 3.05x and 1.48x.
- **The model only matters through its tokenizer.** All four newer models gave identical counts on every text, and so did both older ones.
- **The newer tokenizer raised only the English counts**, by 47% on these short texts. Every Thai and Chinese text kept the same count. The gap between languages narrowed because English went up, not because Thai or Chinese went down.
- **One word is not always one token.** "water" and 水 take one token each, but น้ำ takes five.

Text by text, on current models:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/per-text-dark.svg">
  <img src="charts/per-text-light.svg" alt="Bar chart of tokens for each of the 17 texts in English, Thai and Chinese. Thai is highest on every text except The cat drinks milk, where all three take 9.">
</picture>

Every count, including the older tokenizer and the Thai and Chinese texts, is in [results.csv](results.csv). `make_charts.py` draws the charts in this section from it.

### What it means for cost

Input cost of sending the whole test set 1 million times in short requests, not counting message overhead:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/cost-dark.svg">
  <img src="charts/cost-light.svg" alt="Bar chart of input cost for English, Thai and Chinese. Fable 5.2: $1,096, $2,272, $1,104. Opus 5.6: $548, $1,136, $552. Sonnet 5.6: $274, $568, $276. Haiku 5.5: $14, $28, $14. Opus 4.6: $465, $1,420, $690. Haiku 4.5: $93, $284, $138.">
</picture>

On current models, Thai costs about twice as much as English for the same content, and Chinese costs about the same.

Moving from Opus 4.6 to Opus 5.6 cuts the price per token by 20%. Thai and Chinese get that full saving, because their token counts didn't change. These short English texts cost about 18% more, because the extra tokens outweigh the lower price.

### What it means for context

How many copies of the test set fit in a full context window, not counting message overhead or a reply:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/context-dark.svg">
  <img src="charts/context-light.svg" alt="Bar chart of copies that fit, for English, Thai and Chinese. 1M tokens on current models: 7,299, 3,521, 7,246. 1M tokens on Opus 4.6: 10,752, 3,521, 7,246. 200K tokens on Haiku 4.5: 2,150, 704, 1,449.">
</picture>

If these ratios hold for longer text, a conversation held entirely in Thai would reach the limit about twice as fast on current models as the same one in English. Because history is sent again each turn, it would also cost about twice as much throughout.

### Limits

- The test set is 17 short texts. Longer or more specialised writing may give different ratios.
- The translations were written by Claude and have not been checked by native speakers.
- Counts are approximate, because message overhead is estimated.
- Token counts say nothing about how well a model answers in each language. Testing that would mean asking the same questions about matching documents in each language, at several lengths.
