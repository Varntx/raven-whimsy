# Raven's Suspicions 🪶

A whimsical noir logic puzzle game built on the principles of Raven's Progressive Matrices — the non-verbal reasoning test originally developed by **John C. Raven** and **Lionel Penrose** in 1936.

The game's two mascots are a direct tribute to its origins: **Inspector Raven** (J.C. Raven) and **Professor Lionel** (Lionel Penrose) — a distinguished lion with round spectacles, a quill pen, and a rose tucked into his mane. The pen and rose together spell Penrose. If you caught that without reading this, congratulations on knowing your psychometrics history.

---

## What it is

A 3x3 matrix puzzle game in the style of Raven's Progressive Matrices, wrapped in a whimsical noir detective aesthetic. Each round presents an incomplete 3x3 grid of abstract tiles. Your job is to identify the missing tile by recognising the pattern across rows and columns.

Four categories of attributes vary across tiles:

- **Count** — how many shapes appear (1, 2, or 3)
- **Shape** — line, dot, or triangle
- **Line style** — straight or wavy
- **Border** — none, square, or circle

Four difficulty levels control how many categories are active and what kind of transformation rule applies. At hard+ difficulty, one witness character goes silent in round 3 — forcing you to carry forward what you learned in earlier rounds rather than reading it directly from clues.

---

## Why it exists

Raven's Progressive Matrices measure fluid intelligence — the capacity to identify abstract patterns without relying on language or prior knowledge. It is one of the few cognitive assessments that strips away verbal reasoning entirely and asks: can you see the rule?

That question connects to a broader research interest of mine: why do humans learn from so much less experience than current AI systems, and whether the answer has anything to do with the qualitative diversity of the signals we learn from rather than the quantity of data we process. Non-verbal pattern recognition is one concrete corner of that question. This game was a way of building something that lives in that space.

It also gave me a reason to learn Python properly, which is a good enough justification on its own.

---

## Architecture

The project is structured as a Streamlit application with clean module separation:

```
raven-whimsy/
├── app.py                  # Main Streamlit entry point
├── data/
│   ├── characters.json     # Witness character definitions
│   ├── clue_lexicon.json   # Whimsical clue text by category and value
│   └── round_templates.json
└── src/
    ├── config.py           # Categories and difficulty mappings
    ├── logic_engine.py     # Pattern inference and tile completion logic
    ├── models.py           # Pydantic data models (TileSpec, RoundState, etc.)
    ├── narrative.py        # Clue generation from tile attributes
    ├── notepad.py          # Suspicion Ledger UI panel
    ├── renderer.py         # SVG rendering for tiles and mascots
    ├── round_builder.py    # Affine pattern generation and round construction
    ├── scoring.py          # Difficulty scoring per round
    ├── state.py            # Streamlit session state initialisation
    ├── ui_components.py    # Grid and character row rendering
    └── validators.py       # Guess validation
```

Pattern generation uses an affine system that keeps row and column transformations coherent — the same mathematical structure that makes real Raven's matrices solvable through rule inference rather than guessing.

---

## Features

- 3-round blocks at four difficulty levels: Easy, Medium, Hard, Hard+
- Coherent affine pattern generation across all tile attributes
- Character-to-category witness mapping randomised per block
- Click-to-reveal comic speech bubble clues per tile
- Silent character mechanic at Hard+ (round 3 witness goes dark)
- Suspicion Ledger — a freeform notepad for tracking category hypotheses
- SVG-rendered tile grid with real geometric shapes
- Mascot duo with mood-responsive expressions and pose variants
- Reaction animations on correct and incorrect submissions
- Presentation Mode for cleaner demos
- Demo Script with curated multi-round showcase flow

---

## How to run

```bash
pip install -r requirements.txt
streamlit run app.py
```

Opens at `http://localhost:8501`

---

## Mascot tribute

**Inspector Raven** — sleek, sharp-eyed, noir detective energy. Named for John C. Raven (1902–1970), British psychologist who developed the Progressive Matrices test in 1936 while working under Charles Spearman at University College London.

**Professor Lionel** — distinguished academic lion with round spectacles, a quill pen, and a red rose. Named for Lionel Penrose (1898–1972), geneticist and polymath who co-developed the original matrices with Raven. The quill is for Penrose the writer. The rose is the second half of his name. The spectacles are because he was that kind of person.

---

## Status

Alpha. The logic engine and game loop are complete. Visual polish and animation triggers are ongoing.

---

*Built by Nikil Damodaran — github.com/Varntx*
