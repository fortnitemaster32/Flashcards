# Flashcards

Generate Anki-compatible TSV decks from LaTeX source files.

## Files

- `tex2anki.py` — script that extracts `question`/`answer` environments from a `.tex` file and writes a tab-separated file ready for Anki import.
- `FlashCardsTemplates.tex` — template showing the required LaTeX structure. Copy and adapt this for new decks.
- `Trigonometric_Identities.tex` — deck of ~100 trigonometric identity cards.

## Usage

```bash
python3 tex2anki.py Trigonometric_Identities.tex
```

Output goes to `output/Trigonometric_Identities.tsv`. Import the TSV into Anki (tab-separated, no header, field 1 = question, field 2 = answer).

## Requirements

- Python 3.7+
- pdflatex (optional — for previewing `.tex` before generating cards)
