# Classical Cipher Analyzer

A Python command-line tool for analyzing and attacking classical ciphers. It uses the Index of Coincidence (IoC) to suggest what kind of cipher produced a piece of ciphertext, then offers tools to attack the simple ones.

Built by Tariq Peach for the CNT290 Practical Programming final project (Fall 2026, College of Eastern Idaho).

## Features

Run the script and pick an option from the menu:

1. **Index of Coincidence calculator.** Cleans the input (keeps A-Z only), computes the IoC, and suggests which cipher families fit the value. Warns when the input is under 100 letters, since the result is unreliable on short text.
2. **Caesar cipher brute force.** Prints all 26 possible shifts so you can spot the readable one.
3. **Frequency analysis.** Ranks the letters by frequency and matches them to English letter order to produce a quick best-guess substitution. Works on long text and is rough on short text.
4. **Hill climbing solver.** Solves monoalphabetic substitution ciphers. Starting from a frequency-ranked key (then random keys on restarts), it swaps two letters in the key, scores the decrypted text with English quadgram statistics, and keeps the swap if the score doesn't get worse.

## Setup

Requires Python 3. It uses the standard library only, so there is nothing to `pip install`.

The hill climbing option needs an English quadgram file that is **not included in this repo**. Download `english-quadgrams.txt` from [gibsjose/statistical-attack](https://github.com/gibsjose/statistical-attack) and put it in the same folder as `final_project.py`. Each line should look like `TION 13168375`. Options 1 to 3 work without it.

## Usage

```
python final_project.py
```

Choose an option, paste your ciphertext when prompted, and type `Done` at the menu to exit.

## What IoC can and can't tell you

English text has an IoC of about 0.066, and random letters sit near 0.038. In my testing on roughly 200-letter samples:

| Sample | IoC | Suggested family |
|---|---|---|
| Caesar | 0.0639 | Monoalphabetic substitution or transposition |
| Simple substitution | 0.0639 | Monoalphabetic substitution or transposition |
| Vigenere (key length 7) | 0.042 to 0.045 | Polyalphabetic or polygraphic |
| Enigma | 0.0393 | Long-key polyalphabetic, rotor machine, or random |

Limitations worth knowing:

- IoC narrows down cipher **families**. It can't identify the exact algorithm, and Caesar and full substitution give identical values.
- It is noisy on short text, and Vigenere samples with the same key length varied by about 0.003.
- The hill climber needs a few hundred letters to work reliably. On very short text (around 40 letters) the output is mostly gibberish.
- It only solves monoalphabetic substitution. It does not break Vigenere, Enigma, or transposition ciphers.

## Credits

English quadgram data from [gibsjose/statistical-attack](https://github.com/gibsjose/statistical-attack).
