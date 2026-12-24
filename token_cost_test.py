"""
Same sentence, different language: how many tokens does an AI model use?

Counts tokens for the same 10 everyday questions written in English,
Hinglish (Hindi in English letters), Hindi (Devanagari) and Tamil, across
several AI tokenizers. Then it prints the numbers for your post, saves two
CSV files and a chart sized for LinkedIn (1080 x 1350).

Setup (one time):
    pip install tiktoken transformers sentencepiece protobuf matplotlib

Run:
    python token_cost_test.py

Notes
- Only tokenizer files are downloaded (a few MB each). No model, no GPU,
  no API key needed. Ignore the "PyTorch was not found" warning.
- Llama and Gemma are "gated" on Hugging Face. To include them, accept each
  model's license on huggingface.co, then log in with `hf auth login`
  (or set the HF_TOKEN environment variable). Any tokenizer that fails to
  load is skipped with a message, and the rest still run.
- Fill CREDIT below so your name sits on the chart when people share it.
"""

import csv
import sys

CREDIT = "Atishay Jain | https://github.com/atishayx"  

LANGUAGES = ["English", "Hinglish", "Hindi", "Tamil"]

# The same 10 questions in every language, in the same order.
SENTENCES = {
    "English": [
        "Is cataract surgery covered under my health insurance policy?",
        "How much income tax will I pay under the new tax regime?",
        "My train ticket is on the waiting list. Will it get confirmed?",
        "I sent 500 rupees through UPI, but the money did not reach the shopkeeper.",
        "Please explain the difference between a fixed deposit and a mutual fund in simple words.",
        "What documents do I need to apply for a passport?",
        "My flight is delayed by three hours. Can I get a refund?",
        "Suggest a healthy breakfast that I can make in ten minutes.",
        "My electricity bill is much higher this month. What could be the reason?",
        "Write a polite message to my landlord asking him to fix the water leak.",
    ],
    "Hinglish": [
        "Kya meri health insurance policy mein cataract surgery cover hoti hai?",
        "New tax regime mein mujhe kitna income tax dena hoga?",
        "Mera train ticket waiting list mein hai. Kya yeh confirm ho jayega?",
        "Maine UPI se 500 rupaye bheje, lekin paise dukaandaar tak nahi pahunche.",
        "Please simple words mein fixed deposit aur mutual fund ka difference samjhaiye.",
        "Passport ke liye apply karne ke liye mujhe kaun se documents chahiye?",
        "Meri flight teen ghante late hai. Kya mujhe refund mil sakta hai?",
        "Koi aisa healthy breakfast batao jo main das minute mein bana sakun.",
        "Is mahine mera bijli ka bill bahut zyada aaya hai. Iski kya wajah ho sakti hai?",
        "Landlord ko water leakage theek karwane ke liye ek polite message likho.",
    ],
    "Hindi": [
        "क्या मेरी स्वास्थ्य बीमा पॉलिसी में मोतियाबिंद की सर्जरी कवर होती है?",
        "नई कर व्यवस्था में मुझे कितना आयकर देना होगा?",
        "मेरा ट्रेन टिकट वेटिंग लिस्ट में है। क्या यह कन्फर्म हो जाएगा?",
        "मैंने UPI से 500 रुपये भेजे, लेकिन पैसे दुकानदार तक नहीं पहुंचे।",
        "कृपया आसान शब्दों में फिक्स्ड डिपॉज़िट और म्यूचुअल फंड का अंतर समझाइए।",
        "पासपोर्ट के लिए आवेदन करने के लिए मुझे कौन से दस्तावेज़ चाहिए?",
        "मेरी फ्लाइट तीन घंटे लेट है। क्या मुझे रिफंड मिल सकता है?",
        "कोई ऐसा सेहतमंद नाश्ता बताइए जो मैं दस मिनट में बना सकूं।",
        "इस महीने मेरा बिजली का बिल बहुत ज़्यादा आया है। इसकी क्या वजह हो सकती है?",
        "मकान मालिक को पानी का रिसाव ठीक करवाने के लिए एक विनम्र संदेश लिखिए।",
    ],
    "Tamil": [
        "என் மருத்துவக் காப்பீட்டுத் திட்டத்தில் கண்புரை அறுவை சிகிச்சை அடங்குமா?",
        "புதிய வரி முறையில் நான் எவ்வளவு வருமான வரி செலுத்த வேண்டும்?",
        "என் ரயில் டிக்கெட் காத்திருப்புப் பட்டியலில் உள்ளது. அது உறுதியாகுமா?",
        "நான் UPI மூலம் 500 ரூபாய் அனுப்பினேன், ஆனால் பணம் கடைக்காரருக்குச் சென்று சேரவில்லை.",
        "நிலை வைப்புக்கும் பரஸ்பர நிதிக்கும் உள்ள வேறுபாட்டை எளிய சொற்களில் விளக்குங்கள்.",
        "கடவுச்சீட்டுக்கு விண்ணப்பிக்க எனக்கு என்னென்ன ஆவணங்கள் தேவை?",
        "என் விமானம் மூன்று மணி நேரம் தாமதமாகிறது. எனக்குப் பணம் திரும்பக் கிடைக்குமா?",
        "பத்து நிமிடத்தில் செய்யக்கூடிய ஆரோக்கியமான காலை உணவைப் பரிந்துரைக்கவும்.",
        "இந்த மாதம் என் மின்சாரக் கட்டணம் மிக அதிகமாக வந்துள்ளது. இதற்கு என்ன காரணமாக இருக்கலாம்?",
        "தண்ணீர் கசிவைச் சரிசெய்யுமாறு என் வீட்டு உரிமையாளருக்கு ஒரு மரியாதையான செய்தி எழுதுங்கள்.",
    ],
}

# Single words, to show how one word gets split (good for a screenshot).
WORDS = [
    ("health", "स्वास्थ्य", "ஆரோக்கியம்"),
    ("electricity", "बिजली", "மின்சாரம்"),
    ("documents", "दस्तावेज़", "ஆவணங்கள்"),
]

# (label on chart, source, name). Order = order on the chart.
TOKENIZERS = [
    ("GPT-4 (cl100k)", "tiktoken", "cl100k_base"),
    ("GPT-4o (o200k)", "tiktoken", "o200k_base"),
    ("Qwen3", "hf", "Qwen/Qwen3-8B"),
    ("Mistral 7B", "hf", "mistralai/Mistral-7B-Instruct-v0.3"),
    ("Sarvam-1 (Indian)", "hf", "sarvamai/sarvam-1"),
    ("Llama 3.1", "hf", "meta-llama/Llama-3.1-8B-Instruct"),  # gated
    ("Gemma 3", "hf", "google/gemma-3-4b-it"),               # gated
]

# Older vs newer tokenizer from the same company, for the "newer is better" line.
OLDER_NEWER = ("GPT-4 (cl100k)", "GPT-4o (o200k)")

# Chart colors: one fixed color per language.
COLORS = {"English": "#257de0", "Hinglish": "#f47230", "Hindi": "#00b894", "Tamil": "#f2a600"}


def load_counter(source, name):
    """Return a function text -> number of tokens."""
    if source == "tiktoken":
        import tiktoken
        enc = tiktoken.get_encoding(name)
        return lambda text: len(enc.encode(text))
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(name)
    return lambda text: len(tok.encode(text, add_special_tokens=False))


def check_sentences():
    counts = {lang: len(s) for lang, s in SENTENCES.items()}
    if len(set(counts.values())) != 1:
        sys.exit(f"Every language needs the same number of sentences: {counts}")


def count_all():
    """Returns {tokenizer label: counter} for the ones that loaded."""
    counters = {}
    for label, source, name in TOKENIZERS:
        try:
            counters[label] = load_counter(source, name)
            print(f"  loaded   {label}")
        except Exception as ex:  # gated, offline, missing package...
            print(f"  skipped  {label}  ({type(ex).__name__}: {str(ex).splitlines()[0][:90]})")
    if not counters:
        sys.exit("No tokenizer loaded. Check your internet connection and the pip install line.")
    return counters


def main():
    check_sentences()
    print("Loading tokenizers...")
    counters = count_all()
    labels = list(counters)

    # per_sentence[label][lang] = [tokens for each sentence]
    per_sentence = {
        label: {lang: [count(s) for s in SENTENCES[lang]] for lang in LANGUAGES}
        for label, count in counters.items()
    }
    totals = {label: {lang: sum(v) for lang, v in d.items()} for label, d in per_sentence.items()}

    # ---- Table in the console ----
    print("\nTotal tokens for the 10 sentences (ratio vs English in brackets)\n")
    width = max(len(l) for l in labels) + 2
    print("Tokenizer".ljust(width) + "".join(lang.rjust(16) for lang in LANGUAGES))
    for label in labels:
        en = totals[label]["English"]
        row = label.ljust(width)
        for lang in LANGUAGES:
            t = totals[label][lang]
            row += (f"{t}" if lang == "English" else f"{t} ({t / en:.1f}x)").rjust(16)
        print(row)

    # ---- How single words get split ----
    print("\nTokens for one word (English / Hindi / Tamil)")
    for a, b, t in WORDS:
        print(f"\n  {a} / {b} / {t}")
        for label in labels:
            c = counters[label]
            print(f"    {label.ljust(width)}{c(a)} / {c(b)} / {c(t)}")

    # ---- Numbers for the post ----
    avg = {lang: sum(totals[l][lang] for l in labels) / len(labels) for lang in LANGUAGES}
    print("\nNUMBERS FOR YOUR POST")
    print(f"  Tokenizers that ran: {len(labels)}")
    for lang in LANGUAGES:
        print(f"  {lang:9s} average: {avg[lang]:.0f} tokens  ({avg[lang] / avg['English']:.1f}x English)")
    hindi_ratio = {l: totals[l]["Hindi"] / totals[l]["English"] for l in labels}
    best, worst = min(hindi_ratio, key=hindi_ratio.get), max(hindi_ratio, key=hindi_ratio.get)
    print(f"  Hindi vs English: best {best} ({hindi_ratio[best]:.1f}x), worst {worst} ({hindi_ratio[worst]:.1f}x)")
    old, new = OLDER_NEWER
    if old in totals and new in totals:
        drop = 1 - totals[new]["Hindi"] / totals[old]["Hindi"]
        print(f"  {new} used {drop:.0%} fewer tokens on Hindi than {old}")

    # ---- CSV files ----
    with open("token_results_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tokenizer", "language", "total_tokens", "ratio_vs_english"])
        for label in labels:
            for lang in LANGUAGES:
                t = totals[label][lang]
                w.writerow([label, lang, t, round(t / totals[label]["English"], 2)])
    with open("token_results_by_sentence.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tokenizer", "sentence_no", "language", "sentence", "tokens"])
        for label in labels:
            for lang in LANGUAGES:
                for i, (s, t) in enumerate(zip(SENTENCES[lang], per_sentence[label][lang]), 1):
                    w.writerow([label, i, lang, s, t])

    make_chart(labels, totals)
    print("\nSaved: token_chart.png, token_results_summary.csv, token_results_by_sentence.csv")


def make_chart(labels, totals):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    text, muted, grid = "#191919", "#666666", "#e6e6e6"
    fig = plt.figure(figsize=(10.8, 13.5), dpi=100)  # 1080 x 1350, LinkedIn portrait
    ax = fig.add_axes([0.26, 0.10, 0.66, 0.745])

    n_lang = len(LANGUAGES)
    bar_h, group_gap = 0.8 / n_lang, 0.35
    y_ticks, y = [], 0.0
    max_val = max(totals[l][lang] for l in labels for lang in LANGUAGES)

    for label in labels:
        en = totals[label]["English"]
        group_top = y
        for lang in LANGUAGES:
            v = totals[label][lang]
            ax.barh(y, v, height=bar_h, color=COLORS[lang], edgecolor="white", linewidth=2)
            tag = f"{v}" if lang == "English" else f"{v}  ({v / en:.1f}x)"
            ax.text(v + max_val * 0.012, y, tag, va="center", fontsize=12, color=text)
            y += bar_h
        y_ticks.append((group_top + y - bar_h) / 2)
        y += group_gap

    ax.set_yticks(y_ticks)
    ax.set_yticklabels(labels, fontsize=14, color=text)
    ax.invert_yaxis()
    ax.set_xlim(0, max_val * 1.22)
    ax.tick_params(axis="x", colors=muted, labelsize=11)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=grid, linewidth=1)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(grid)
    ax.set_xlabel("Total tokens for 10 everyday questions (lower = cheaper and faster)",
                  fontsize=12, color=muted, labelpad=12)

    fig.text(0.06, 0.945, "Same question. Different language.", fontsize=30, weight="bold", color=text)
    fig.text(0.06, 0.912, "How many tokens AI models use for the same 10 questions",
             fontsize=16, color=muted)

    handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[lang]) for lang in LANGUAGES]
    fig.legend(handles, LANGUAGES, loc="upper left", bbox_to_anchor=(0.055, 0.895), ncol=n_lang,
               frameon=False, fontsize=14, handlelength=1.2, handleheight=1.2, columnspacing=2)

    fig.text(0.06, 0.035, "Numbers in brackets = tokens compared with English.", fontsize=11, color=muted)
    if CREDIT:
        fig.text(0.94, 0.035, CREDIT, fontsize=11, color=muted, ha="right")

    fig.savefig("token_chart.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
