#!/usr/bin/env python3
"""
Ricks Clips Pre-Production Hook & Idea Poison Scanner (Zero-Dependency CLI)
Catches 2K-view brand-safety tripwires, proper-noun/year homework, Crayon-Test
abstractions, dual-number overload, title spoilers, missing skeptic quotes,
moralizing endings, and >230 WPM speed traps BEFORE 3D production begins.

Usage:
  python3 scripts/diagnose_hook.py path/to/draft.md
  cat draft.md | python3 scripts/diagnose_hook.py
  python3 scripts/diagnose_hook.py path/to/draft.md --json
  python3 scripts/diagnose_hook.py path/to/bundle.md --batch
"""

import argparse
import json
import re
import sys
from pathlib import Path

# 1. Brand-Safety / 2K-View Seed-Pool Throttling Triggers (especially lethal in first 10s / 35 words)
BRAND_SAFETY_CRITICAL = [
    (r"\bsuicid(?:e|al)\b", "Self-harm keyword ('suicide') trips YouTube Shorts automated safety throttling—even in idioms like 'financial suicide'."),
    (r"\bhitler\b|\bnazi(?:s)?\b|\bswastika\b|\bss\s+officer\b", "Hate-figure/symbol ('Hitler'/'Nazi') in Shorts triggers Limited-Distribution seed-pool caps. Use 'the enemy general'."),
    (r"\billegal\s+to\s+sell\s+the\s+drug\b|\bsell(?:ing)?\s+(?:illegal\s+)?drugs\b|\bcocaine\b|\bheroin\b|\bmeth\b|\bfentanyl\b", "Illicit drug-sale phrasing in opening seconds trips brand-safety classifiers. Use 'banned medicine' or 'life-saving pills'."),
    (r"\brape(?:d)?\b|\bsex(?:ual)?\s+assault\b|\bpedophil|\bchild\s+abuse\b", "Severe safety-classifier restriction trigger."),
    (r"\bterrorist(?:s)?\b|\bmass\s+shooting\b|\bschool\s+shooting\b|\bbehead(?:ed|ing)?\b", "Graphic violence/extremism restriction trigger."),
]

BRAND_SAFETY_MODERATE = [
    (r"\bdead\s+man'?s\b|\bdead\s+body\b|\bcorpse\b|\bmurder(?:ed)?\b", "Macabre death term in Sentence 1—safe ONLY if framed clearly as historical burial/mystery without real-world hate/terror figures."),
]

# 2. Abstract / Un-Drawable Nouns that fail the 3-Second Crayon Test when dominating Sentence 1
ABSTRACT_HOOK_NOUNS = {
    "suicide", "membership", "memberships", "economy", "economic", "inflation",
    "policy", "policies", "regulation", "regulations", "industry", "turnover",
    "productivity", "efficiency", "strategy", "corporation", "corporations",
    "algorithm", "statistics", "probability", "phenomenon", "paradox",
    "legislation", "bureaucracy", "philosophy", "psychology", "compensation",
}

# Concrete physical / crayon-drawable cue words (objects, body parts, physical verbs)
CONCRETE_CRAYON_CUES = {
    "spike", "wheel", "car", "tree", "mud", "toilet", "flush", "ship", "tunnel",
    "cell", "vault", "bomb", "camp", "fire", "road", "shotgun", "gold", "wall",
    "mine", "holes", "wood", "cart", "brakes", "bumper", "loop", "hammer", "pink",
    "paint", "gaps", "railroad", "rail", "oil", "sea", "soup", "pot", "horse",
    "mirror", "button", "glass", "gun", "draw", "holster", "memory", "counter",
    "scratch", "cards", "ticket", "bell", "finger", "coffin", "grave", "trash",
    "room", "clock", "desk", "couch", "furniture", "inch", "ball", "dragon",
    "jar", "cannonball", "cannon", "knight", "coin", "spear", "shield", "pill",
    "window", "tokens", "slot", "jackpot", "tower", "wrist", "checks", "plates",
    "steel", "brain", "pod", "patch", "eye", "tail", "rat", "rats", "penny",
    "paper", "gauge", "gauges", "plane", "pig", "bowl", "bleach", "water",
    "watch", "briefcase", "chain", "chains", "pill", "bottle", "plastic",
    "bolted", "cut", "dug", "rolled", "loaded", "fired", "drilled", "slammed",
    "bent", "painted", "poured", "bet", "buried", "scanned", "snuck", "dropped",
    "strapped", "taped", "threw", "shoved", "fed",
}

COMMON_ENGLISH_CAPITALIZED_WORDS = {
    "He", "He's", "He'd", "He'll", "His", "Him", "She", "She's", "She'd", "Her",
    "They", "They're", "They'd", "They've", "Their", "Them", "It", "It's", "Its",
    "We", "We're", "We've", "We'll", "We'd", "Our", "Us", "You", "You're", "You'll",
    "You'd", "You've", "Your", "I", "I'm", "I've", "I'd", "I'll", "My", "Me",
    "If", "When", "Whenever", "While", "Where", "Why", "How", "What", "What's",
    "Who", "Who's", "Which", "A", "An", "The", "There", "There's", "This", "That",
    "That's", "These", "Those", "In", "Inside", "Into", "On", "Once", "One", "Only",
    "Out", "Outside", "Over", "At", "After", "All", "Almost", "Already", "Also",
    "Always", "And", "Around", "As", "Before", "Behind", "Below", "Beside", "Between",
    "Both", "But", "By", "Down", "During", "Each", "Even", "Ever", "Every", "Everyone",
    "Everything", "Except", "Few", "First", "Five", "For", "Four", "From", "Give",
    "Go", "Good", "Got", "Had", "Half", "Has", "Have", "Here", "Here's", "Hold",
    "Hundreds", "Imagine", "Instead", "Just", "Keep", "Kid", "Last", "Later",
    "Leave", "Let", "Let's", "Like", "Look", "Make", "Many", "Maybe", "Meanwhile",
    "Millions", "Months", "More", "Most", "Much", "Near", "Nearly", "Never", "Next",
    "Nine", "No", "Nobody", "Nobody's", "None", "Not", "Nothing", "Nothing's",
    "Now", "Of", "Off", "Okay", "Old", "open", "Or", "Other", "Pal", "Past",
    "People", "Picture", "Plus", "Put", "Right", "Same", "See", "Seven", "Sir",
    "Six", "So", "Some", "Somebody", "Someone", "Something", "Soon", "Sorry",
    "Step", "Still", "Stop", "Story", "Sure", "Take", "Ten", "Three", "Through",
    "Till", "To", "Today", "Tomorrow", "Tonight", "Too", "Trust", "Turn", "Turns",
    "Two", "Under", "Until", "Up", "Upon", "Wait", "Watch", "Way", "Weeks", "Well",
    "With", "Within", "Without", "Worse", "Would", "Wow", "Yeah", "Years", "Yes",
    "Yet", "Gambling", "Apparently", "Eventually", "Fortunately", "Unfortunately",
    "Naturally", "Normally", "Technically", "exhausted", "Exhausted", "Deeper",
    "Steer", "Scrub", "Clean", "Cool", "Easy", "Bro", "Hey", "Congrats", "Barbie's",
}

BANNED_AI_WORDS = {
    "however", "therefore", "moreover", "furthermore", "consequently",
    "additionally", "essentially", "ultimately", "fascinating", "mind-blowing",
    "unbelievable", "shocking", "astonishing", "remarkable", "interestingly",
    "surprisingly", "delve", "tapestry", "testament", "crucial", "vital",
    "pivotal", "phenomenon", "paradox", "ironically", "suddenly", "literally",
    "basically", "simply",
}

WEAK_OUTRO_PATTERNS = [
    (r"\bturns out\b", "Fortune-cookie moral ending ('Turns out, ...'). Hard-cut on the physical action/twist instead!"),
    (r"\bsaved thousands of lives\b|\bchanged history forever\b|\band the rest is history\b", "Documentary cliché summary ending. End on the concrete twist image!"),
    (r"\bfollow for more\b|\bsubscribe\b|\bcomment below\b", "Social CTA outro kills loop retention—cut at 0.0s on the final story word."),
    (r"\bmoral of the story\b|\bin conclusion\b|\bthis teaches us\b", "Essay wrap-up kills rewatch loops."),
]

WEAK_HOOK_STARTERS = [
    (r"^did you know\b", "Never open with 'Did you know'."),
    (r"^have you ever\b", "Never open with 'Have you ever'."),
    (r"^in \d{4}\b", "Never open with a historical year ('In 1943...')."),
    (r"^today we\b|^today i\b|^let'?s talk about\b", "Presenter throat-clearing."),
    (r"^most people think\b", "Generic essay opener."),
]

STOPWORDS_FOR_SPOILER = {
    "the", "and", "for", "that", "this", "with", "from", "into", "over", "under",
    "Why", "how", "what", "when", "who", "where", "why", "his", "her", "their",
    "they", "you", "your", "out", "off", "all", "one", "two", "man", "men",
    "guy", "city", "town", "world", "every", "never", "always", "actually",
    "really", "just", "ever", "made", "make", "makes", "work", "worked",
    "works", "can't", "don't", "didn't", "won't", "would", "could", "entire",
}


def count_syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    g = re.findall(r"[aeiouy]{1,2}", w)
    return max(1, len(g))


def split_sentences(text: str) -> list[str]:
    parts = re.split(r'(?<=[.!?])["\']?\s+(?=[A-Z0-9"\'])', text.strip())
    return [s.strip() for s in parts if s.strip()]


def parse_input(raw: str) -> tuple[str, list[str], str]:
    lines = raw.strip().splitlines()
    title = ""
    body_lines = []
    for line in lines:
        s = line.strip()
        if s.startswith("# ") and not title:
            title = s[2:].strip()
            continue
        if s.startswith("**Channel:**") or s.startswith("**Source:**") or s == "---":
            continue
        body_lines.append(line)
    body = "\n".join(body_lines).strip()
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    return title, paragraphs, body


def find_proper_nouns_and_years(text: str) -> tuple[list[str], list[str]]:
    years = re.findall(r"\b(?:1[5-9]\d{2}|20[0-2]\d)\b", text)
    proper = []
    sents = split_sentences(text)
    for sent in sents:
        clean = re.sub(r'^["\']+', "", sent.strip())
        tokens = clean.split()
        for i, tok in enumerate(tokens):
            word = re.sub(r"^[^A-Za-z0-9]+|[^A-Za-z0-9']+$", "", tok)
            word_base = re.sub(r"'s$", "", word)
            if not word_base:
                continue
            # All-caps acronyms like FDA, FBI, CIA, NASA, USSR (exclude I, A)
            if len(word_base) >= 2 and word_base.isupper() and word_base.isalpha():
                if word_base not in proper:
                    proper.append(word_base)
                continue
            # Capitalized words
            if word_base[0].isupper() and any(c.islower() for c in word_base):
                if word_base in COMMON_ENGLISH_CAPITALIZED_WORDS:
                    continue
                if word_base not in proper:
                    proper.append(word_base)
    return years, proper


def diagnose_single(raw: str) -> dict:
    title, paragraphs, body = parse_input(raw)
    if not body:
        return {"title": title or "Untitled", "score": 0, "verdict": "KILL", "poisons": ["Empty script/hook input."]}

    all_sents = []
    for p in paragraphs:
        all_sents.extend(split_sentences(p))

    s1 = all_sents[0] if all_sents else body
    s2 = all_sents[1] if len(all_sents) > 1 else ""
    opening_two = (s1 + " " + s2).strip()
    opening_with_title = (title + " " + opening_two).strip()
    final_sent = all_sents[-1] if all_sents else ""

    all_words = re.findall(r"[A-Za-z0-9']+", body)
    total_words = len(all_words)
    is_hook_only = len(all_sents) <= 3 or total_words < 65

    s1_words = re.findall(r"[A-Za-z0-9']+", s1)
    s1_alpha = re.findall(r"[A-Za-z]+", s1)
    s1_wc = len(s1_words)
    s1_one_syl_pct = round(sum(1 for w in s1_alpha if count_syllables(w) == 1) / len(s1_alpha) * 100, 1) if s1_alpha else 0.0

    # Count distinct numeric quantities in Sentence 1
    s1_numbers = re.findall(
        r"(?:\$\d[\d,.]*|\b\d[\d,.]*\b|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred|thousand|million|billion)\b)",
        s1,
        flags=re.I,
    )

    score = 100
    critical_poisons = []
    warnings = []
    cures = []

    # 1. Brand-Safety / 2K-Jail Tripwires
    for pat, msg in BRAND_SAFETY_CRITICAL:
        if re.search(pat, opening_with_title, flags=re.I):
            score -= 35
            critical_poisons.append(f"[POISON 1 — 0-10s BRAND-SAFETY 2K-JAIL TRIGGER] {msg}")
            cures.append("Strip sensitive safety-classifier trigger words/symbols from the Title and first 2 sentences immediately.")
        elif re.search(pat, body, flags=re.I):
            score -= 20
            critical_poisons.append(f"[POISON 1 — BODY BRAND-SAFETY TRIGGER] {msg}")
            cures.append("Replace brand-safety trigger word in body with clean neutral phrasing ('the enemy general', 'went broke').")

    for pat, msg in BRAND_SAFETY_MODERATE:
        if re.search(pat, opening_with_title, flags=re.I):
            warnings.append(f"[CAUTION — MACABRE HOOK TERM] {msg}")

    # 2. Proper-Noun & Year Homework in Sentences 1-2
    years_open, proper_open = find_proper_nouns_and_years(opening_two)
    if years_open:
        score -= 18
        critical_poisons.append(f"[POISON 3 — YEAR IN HOOK] Found 4-digit year(s) {years_open} in Sentences 1-2 (0/35 Ricks Clips scripts do this).")
        cures.append(f"Delete year {years_open} from audio; put it silently on a background wall calendar or plaque.")
    if proper_open:
        # Allow Japan / New York / Tokyo / Earth (used in corpus), penalize biography/agency/history names
        allowed_places = {"Japan", "Japan's", "Earth", "New", "York", "Tokyo", "West"}
        bad_proper = [p for p in proper_open if p not in allowed_places]
        if bad_proper:
            penalty = min(22, 8 * len(bad_proper))
            score -= penalty
            critical_poisons.append(f"[POISON 3 — PROPER-NOUN HOMEWORK IN HOOK] Found {bad_proper} in Sentences 1-2.")
            cures.append(f"Anonymize {bad_proper} into 'he', 'this hospital', 'federal agents', 'the enemy general', or 'every rival factory'.")

    # 3. Weak Hook Starter & Hook Length / Syllable / Number Clutter
    for pat, msg in WEAK_HOOK_STARTERS:
        if re.search(pat, s1.lower()):
            score -= 20
            critical_poisons.append(f"[POISON 5 — WEAK HOOK OPENER] {msg}")

    if s1_wc > 23:
        score -= 12
        critical_poisons.append(f"[POISON 5 — HOOK BLOAT] Sentence 1 is {s1_wc} words (target 9-19w, corpus median 15w).")
        cures.append("Trim Sentence 1 down to ~14-16 punchy words.")
    elif s1_wc < 6:
        score -= 10
        warnings.append(f"[HOOK TOO SHORT] Sentence 1 is only {s1_wc} words.")

    if s1_one_syl_pct < 70.0:
        score -= 10
        warnings.append(f"[HEAVY HOOK SYLLABLES] Sentence 1 is only {s1_one_syl_pct}% 1-syllable words (target >=75%).")
        cures.append("Swap multi-syllable Latinate words in Sentence 1 for 1-syllable physical verbs and nouns.")

    if len(s1_numbers) >= 3 or (len(s1_numbers) == 2 and not re.search(r"\b10 and two\b|\bone.*one\b", s1.lower())):
        score -= 8
        warnings.append(f"[POISON 5 — DUAL-NUMBER OVERLOAD] Sentence 1 juggles multiple numbers {s1_numbers} at once.")
        cures.append("Keep ONLY the single most shocking number in Sentence 1 so working memory locks onto it.")

    # 4. 3-Second Crayon Tangibility Check
    s1_lower_set = {w.lower() for w in s1_alpha}
    abstract_hits = sorted(s1_lower_set & ABSTRACT_HOOK_NOUNS)
    crayon_hits = sorted(s1_lower_set & CONCRETE_CRAYON_CUES)
    if abstract_hits and not crayon_hits:
        score -= 18
        critical_poisons.append(f"[POISON 4 — FAILED 3-SECOND CRAYON TEST] Abstract hook words {abstract_hits} with zero tangible physical props.")
        cures.append("Anchor Sentence 1 on a concrete physical object + hand action a 10-year-old can draw in 3 seconds.")
    elif not crayon_hits:
        score -= 10
        warnings.append("[LOW CRAYON TANGIBILITY] Sentence 1 lacks an obvious foreground physical prop—verify Shot 1 at 00:00 won't be two tiny heads talking.")
    elif abstract_hits:
        score -= 6
        warnings.append(f"[ABSTRACT FRICTION IN HOOK] Abstract term(s) {abstract_hits} dilute physical imagery in Sentence 1.")

    # 5. Title Twist-Spoiler Check (when full script + title provided)
    if title and not is_hook_only and len(paragraphs) >= 2:
        act3_text = paragraphs[-1].lower()
        act1_text = paragraphs[0].lower()
        has_mid_mystery = bool(re.search(r"wait,\s*what\?|wait—|but how|how did|how is that possible|nobody knew why", body.lower()))
        title_tokens = [
            w.lower() for w in re.findall(r"[A-Za-z']+", title)
            if len(w) >= 4 and w.lower() not in STOPWORDS_FOR_SPOILER
        ]
        leaked = [t for t in title_tokens if t in act3_text and t not in act1_text]
        if leaked and has_mid_mystery:
            score -= 10
            warnings.append(f"[POISON 6 — TITLE SPOILS ACT-3 TWIST] Title word(s) {leaked} reveal Act-3's secret before the midpoint mystery lands.")
            cures.append(f"Remove {leaked} from the # Title; name the bizarre Act-1 setup instead.")

    # 6. Full-Script Checks (Quotes, Banned AI Words, Moralizing Endings, WPM Clock)
    quotes = re.findall(r'"([^"]+)"', body)
    found_banned = sorted({w.lower() for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)?", body)} & BANNED_AI_WORDS)
    if found_banned:
        score -= min(20, 8 * len(found_banned))
        critical_poisons.append(f"[AI SLOP LEXICON] Hard-banned words found: {found_banned} (0 occurrences in Ricks Clips corpus).")

    if not is_hook_only:
        if len(quotes) == 0:
            score -= 10
            warnings.append("[POISON 7 — ZERO SKEPTIC QUOTES] Script has 0 spoken character quotes—risks sounding like a dry narrator essay (like V1-V3).")
            cures.append("Add a punchy 4-to-9-word mocking skeptic jab in Act 1 ('Are you insane?', 'We're starving and you're feeding them?').")

        for pat, msg in WEAK_OUTRO_PATTERNS:
            if re.search(pat, final_sent.lower()):
                score -= 12
                critical_poisons.append(f"[POISON 8 — WEAK MORAL/DOCUMENTARY ENDING] {msg}")
                cures.append("Delete the final moralizing sentence and cut at 0.0s on the physical climax beat.")

        # Chronological double-action warning (heuristic: 'threw/killed/destroyed' in S1 + 'locks herself/an hour/before' in P2)
        if len(paragraphs) >= 2:
            if re.search(r"\b(?:threw|tossed|blew up|sank)\b", s1.lower()) and re.search(r"\b(?:for an hour|locks herself|locks himself|first he had to|before throwing)\b", paragraphs[1].lower()):
                score -= 8
                warnings.append("[POISON 8 — TIMELINE BACKTRACK RISK] Sentence 1 shows the climax throw/blast, then Paragraph 2 rewinds to preparation—can cause double-action confusion at 00:00 (like V5 Siege Pig).")
                cures.append("Hook on the bizarre preparation ('fed their last sack of wheat to a pig—and shoved it off the wall') so visual action moves strictly forward.")

    score = max(0, min(100, score))
    if score >= 90 and not critical_poisons:
        verdict = "GREENLIGHT FOR PROD"
    elif score >= 65:
        verdict = "QUARANTINE — FIX BEFORE PROD"
    else:
        verdict = "KILL OR MUTATE IDEA"

    target_sec = round(total_words / 3.6, 1)  # 216 WPM
    min_safe_sec = round(total_words / 3.83, 1)  # 230 WPM hard ceiling!
    est_beats = max(4, round(target_sec / 2.06))

    return {
        "title": title or "(No Title Provided)",
        "verdict": verdict,
        "score": score,
        "input_type": "Hook Snippet" if is_hook_only else "Full Script",
        "metrics": {
            "total_words": total_words,
            "target_duration_at_216wpm_sec": target_sec,
            "min_safe_duration_at_230wpm_sec": min_safe_sec,
            "target_visual_beats_at_2_06s": est_beats,
            "hook_sentence": s1,
            "hook_words": s1_wc,
            "hook_1syl_pct": s1_one_syl_pct,
            "hook_numbers": s1_numbers,
            "crayon_props_detected": crayon_hits,
            "abstract_nouns_detected": abstract_hits,
            "opening_years": years_open,
            "opening_proper_nouns": proper_open,
            "quotes_count": len(quotes),
        },
        "critical_poisons": critical_poisons,
        "warnings": warnings,
        "cures": cures,
    }


def format_report(r: dict) -> str:
    badge = {"GREENLIGHT FOR PROD": "🟢", "QUARANTINE — FIX BEFORE PROD": "🟡", "KILL OR MUTATE IDEA": "🔴"}.get(r["verdict"], "⚪")
    m = r.get("metrics", {})
    lines = [
        f"=== {badge} {r['verdict']} ({r['score']}/100) :: {r['title']} ===",
    ]
    if m:
        lines.append(
            f"Hook ({m['hook_words']}w, 1-syl={m['hook_1syl_pct']}%, nums={m['hook_numbers']}): \"{m['hook_sentence']}\""
        )
        lines.append(
            f"Props/Crayon={m['crayon_props_detected']} | Abstractions={m['abstract_nouns_detected']} | "
            f"Opening Years={m['opening_years']} | Proper Nouns={m['opening_proper_nouns']} | Quotes={m['quotes_count']}"
        )
        lines.append(
            f"Prod Clock : {m['total_words']}w -> Target {m['target_duration_at_216wpm_sec']}s @ 216 WPM "
            f"(NEVER compress below {m['min_safe_duration_at_230wpm_sec']}s / 230 WPM!) | ~{m['target_visual_beats_at_2_06s']} visual beats"
        )
    if r.get("critical_poisons"):
        lines.append("CRITICAL POISONS:")
        for p in r["critical_poisons"]:
            lines.append(f"  ❌ {p}")
    if r.get("warnings"):
        lines.append("SYMPTOMS / WARNINGS:")
        for w in r["warnings"]:
            lines.append(f"  ⚠️  {w}")
    if r.get("cures"):
        lines.append("REQUIRED ANTIDOTES:")
        for c in r["cures"]:
            lines.append(f"  💊 {c}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-production Hook & Idea Poison Scanner for Ricks Clips Shorts.")
    parser.add_argument("input_file", nargs="?", help="Markdown/text file containing hook or script (reads stdin if omitted).")
    parser.add_argument("--batch", action="store_true", help="Scan multiple '# Title' scripts in one file.")
    parser.add_argument("--json", action="store_true", help="Output JSON.")
    args = parser.parse_args()

    text = Path(args.input_file).read_text(encoding="utf-8") if args.input_file else sys.stdin.read()

    if args.batch:
        blocks = [b.strip() for b in re.split(r"\n(?=# )", "\n" + text.strip()) if b.strip()]
        results = [diagnose_single(b) for b in blocks]
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            for r in results:
                print(format_report(r))
                print("-" * 76)
        return 0
    else:
        res = diagnose_single(text)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(format_report(res))
        return 0 if res["verdict"] == "GREENLIGHT FOR PROD" else 1


if __name__ == "__main__":
    sys.exit(main())
