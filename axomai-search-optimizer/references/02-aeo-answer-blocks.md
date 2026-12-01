# Pillar 2: AEO (Answer Engine Optimization)

AEO optimizes content to win **Featured Snippets**, **People Also Ask (PAA)**,
and **Voice Search** answers.

## 1. The 40–60 Word Direct Answer Rule
- Immediately after any question-style heading (`<h2>` or `<h3>` like *"What is ...?"*, *"How does ... work?"*), write a **self-contained 40–60 word paragraph** that answers the question directly in plain language.
- Start with the subject and definition (e.g., *"[Topic] is..."*), not throat-clearing (*"In today's fast-paced world..."*).
- Keep deeper nuances, edge cases, and examples in the *subsequent* paragraphs.

## 2. Snippet-Friendly Formatting
- **Definition Snippets:** Concise 2–3 sentence "X is Y that does Z" block.
- **List / Process Snippets:** Numbered `<ol>` steps (5–8 steps max) for *"How to..."* queries, with bold action verbs at the start of each step.
- **Table Snippets:** Clean HTML/Markdown `<table>` for comparisons, pricing, specs, or timelines (3–5 columns, concise cell values).

## 3. Question Coverage & Schema
- Map `<h2>` / `<h3>` headings to real user questions (*What, Why, How, Cost, Best, vs*).
- Include a dedicated **FAQ section** at the bottom of commercial/informational pages with 3–6 high-intent Q&As.
- Pair visible Q&As with valid **`FAQPage`** JSON-LD (or **`HowTo`** for step-by-step guides), ensuring schema text matches visible page text.
