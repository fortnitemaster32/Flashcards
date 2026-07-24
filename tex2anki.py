#!/usr/bin/env python3
"""
tex2anki.py -- Extract question/answer pairs from a LaTeX file into a TSV
suitable for Anki import.

Usage:
    python3 tex2anki.py <input.tex>

Output:
    Creates (or reuses) an 'output/' directory and writes
    output/<input_basename>.tsv

The .tex file must contain \\begin{question}...\\end{question} and matching
\\begin{answer}...\\end{answer} environments.  Math delimiters ($...$) are
converted to \\(...\\) for Anki/MathJax compatibility.
"""

import re
import csv
import sys
import os


def _strip_latex_comments(text: str) -> str:
    """
    Remove LaTeX comments (% to end-of-line), preserving escaped \\%.
    This prevents false matches from commented-out \\begin{...} blocks.
    """
    # Protect escaped percent signs, then remove true comments.
    text = text.replace('\\%', '\x00PCT\x00')
    text = re.sub(r'(?m)%.*$', '', text)
    text = text.replace('\x00PCT\x00', '\\%')
    return text


def convert_math(text: str) -> str:
    """
    Convert $...$ to \\(...\\) for Anki's MathJax renderer.
    Escaped \\$ sequences are preserved.
    """
    text = text.replace('\\$', '\x00DOLLAR\x00')
    text = re.sub(r'\$(.+?)\$', lambda m: r'\(' + m.group(1) + r'\)', text)
    text = text.replace('\x00DOLLAR\x00', '\\$')
    return text


def generate_anki_payload(tex_filepath: str, tsv_filepath: str) -> int:
    """
    Read tex_filepath, extract question/answer pairs, and write
    a tab-separated file to tsv_filepath.

    Returns the number of cards written.
    """
    try:
        with open(tex_filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: file not found -- {tex_filepath}")
        sys.exit(1)

    # Strip LaTeX comments so commented-out environments are ignored.
    content = _strip_latex_comments(content)

    # Extract all (question, answer) pairs, supporting multi-line content.
    pattern = re.compile(
        r'\\begin\{question\}(.*?)\\end\{question\}'
        r'.*?'
        r'\\begin\{answer\}(.*?)\\end\{answer\}',
        re.DOTALL,
    )
    matches = pattern.findall(content)

    if not matches:
        print("Error: no \\begin{question}...\\end{answer} pairs found.")
        sys.exit(1)

    # Ensure the output directory exists.
    os.makedirs(os.path.dirname(tsv_filepath) or '.', exist_ok=True)

    with open(tsv_filepath, 'w', newline='', encoding='utf-8') as tsv:
        writer = csv.writer(tsv, delimiter='\t')
        for question, answer in matches:
            writer.writerow([
                convert_math(question.strip()),
                convert_math(answer.strip()),
            ])

    return len(matches)


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python3 tex2anki.py <input.tex>")
        sys.exit(1)

    tex_path = sys.argv[1]

    # Derive output path: output/<basename>.tsv
    basename = os.path.splitext(os.path.basename(tex_path))[0]
    tsv_path = os.path.join('output', basename + '.tsv')

    count = generate_anki_payload(tex_path, tsv_path)
    print(f"Wrote {count} card(s) to {tsv_path}")


if __name__ == '__main__':
    main()
