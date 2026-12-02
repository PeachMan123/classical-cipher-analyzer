# Tariq Peach
# Practical Programming Fall 2026
# Final Project
import math
import os
import random

# The quadgram data file must be in the same folder as this script
QUADGRAM_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'english-quadgrams.txt')

alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
english_order = 'ETAOINSHRDLCUMWFGYPBVKJXQZ'
# Cleaning Cipher Text 
# Remove non-letters 
# Text Cleaner Prepares and Formats Text to be plugged into equation
# Removes all non A-Z characters
def text_cleaner(cipher_text):

    cipher_text = cipher_text.upper()
    clean_text = ""
    # Compare characters in cipher text to alphabet
    # Fill clean_text with only letters
    for char in cipher_text:
        if char in alphabet:
            clean_text = clean_text + char


    return clean_text

def ioc_calc():
    cipher_text = input('Type/paste your ciphertext here: ')

    clean_text = text_cleaner(cipher_text)

    # Not enough letters to calculate, so go back to the menu
    if len(clean_text) < 2:
        print('Need at least 2 letters.')
        return

    # Index of Coincidence (IoC) Calculator

    numerator = 0
    for letter in alphabet:
        lcount = clean_text.count(letter)

        numerator_calc = lcount * (lcount - 1)

        numerator = numerator + numerator_calc

    ioc = numerator / (len(clean_text) * (len(clean_text) - 1))
    print('The Index of Coincidence Is:', ioc)

    print('\n Potential Cipher Family:')

    if ioc >= 0.060:
        print('Monoalphabetic Substitution or Transposition')
    elif ioc >= 0.041:
        print('Polyalphabetic or Polygraphic Substitution')
    else:
        print('Long-key Polyalphabetic, rotor machine or Random')

    if len(clean_text) < 100:
        print('Warning: under 100 letters, so this result is unreliable.')

def cc_decryption():
    cipher_text = input('Type/paste your Caesar Cipher encrypted text here: ')
    clean_text = text_cleaner(cipher_text)
    for n in range(26):
        iteration = ''
        for l in clean_text:
            pos = alphabet.index(l)
            iteration = iteration + alphabet[(pos + n) % len(alphabet)]
        print(n, iteration)
    
def frequency_analysis():

    cipher_text = input('Type/paste your encrypted text here: ')

    clean_text = text_cleaner(cipher_text)
    total = len(clean_text)

    freq_dictionary = {}

    if total == 0:
        print('Need at least 1 letter.')
        return
    for l in alphabet:
        number = 0
        number = clean_text.count(l)
        freq_dictionary[l] = number / total
 #       print(l, number, number / total)

    sorted_freq_dictionary = dict(sorted(freq_dictionary.items(), key=lambda item: item[1], reverse=True))

    for letter, fraction in sorted_freq_dictionary.items():
        print(f"'{letter}': {fraction}")


    mapping = {}
    for cipher_letter, english_letter in zip(sorted_freq_dictionary, english_order):
        mapping[cipher_letter] = english_letter

   
    best_effort_text = ''
    for char in clean_text:
        best_effort_text = best_effort_text + mapping[char]

    print(best_effort_text)


# Hill Climbing (quadgram scoring)
# The key is a mapping: cipher letter -> guessed plaintext letter.
# Plan:
# 1. Start with a mapping (rank-matched first, random shuffles on later restarts).
# 2. Decrypt the text with the mapping and score it. The score adds up how common
#    every 4-letter chunk is in English, so more English-looking text scores higher.
# 3. Swap the guesses for two random cipher letters and score again.
#    If the score is the same or higher, keep the swap. If lower, undo it.
# 4. Repeat many times, restart from a new mapping, and keep the best result overall.

# Loads the quadgram file and turns each count into a log probability
def load_quadgrams(filename):
    counts = {}
    total = 0
    with open(filename) as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2 and parts[1].isdigit():
                counts[parts[0].upper()] = int(parts[1])
                total = total + int(parts[1])
    scores = {}
    for quad in counts:
        scores[quad] = math.log10(counts[quad] / total)
    # Score for any quadgram that is not in the file (very unlikely)
    floor = math.log10(0.01 / total)
    return scores, floor

# Slides a 4-letter window across the text and adds up each window's score
# Scores are negative, and higher (closer to zero) means more English-like
def quadgram_score(text, scores, floor):
    score = 0
    for i in range(len(text) - 3):
        score = score + scores.get(text[i:i+4], floor)
    return score

# Replaces every cipher letter with its guessed plaintext letter
def decrypt(clean_text, mapping):
    decrypted = ''
    for char in clean_text:
        decrypted = decrypted + mapping[char]
    return decrypted

# Most common cipher letter -> E, next -> T, and so on (same idea as option 3)
def make_ranked_mapping(clean_text):
    ranked = sorted(alphabet, key=lambda l: clean_text.count(l), reverse=True)
    mapping = {}
    for cipher_letter, plain_letter in zip(ranked, english_order):
        mapping[cipher_letter] = plain_letter
    return mapping

# A completely random mapping
def make_random_mapping():
    shuffled = list(alphabet)
    random.shuffle(shuffled)
    mapping = {}
    for cipher_letter, plain_letter in zip(alphabet, shuffled):
        mapping[cipher_letter] = plain_letter
    return mapping

def hill_climbing_decryption():

    cipher_text = input('Type/paste your substitution cipher text here: ')
    clean_text = text_cleaner(cipher_text)
    if len(clean_text) < 4:
        print('Need at least 4 letters.')
        return
    if len(clean_text) < 100:
        print('Warning: under 100 letters, so the result will probably be wrong.')

    try:
        scores, floor = load_quadgrams(QUADGRAM_FILE)
    except FileNotFoundError:
        print('Could not find english-quadgrams.txt. Put it in the same folder as this script.')
        return

    restarts = 10
    swaps_per_restart = 3000
    best_overall = float('-inf')
    best_mapping = None

    print('Working...')
    for restart in range(restarts):
        # First run starts from the rank-matched guess, the rest start random
        if restart == 0:
            mapping = make_ranked_mapping(clean_text)
        else:
            mapping = make_random_mapping()
        score = quadgram_score(decrypt(clean_text, mapping), scores, floor)

        for attempt in range(swaps_per_restart):
            a, b = random.sample(alphabet, 2)
            mapping[a], mapping[b] = mapping[b], mapping[a]
            new_score = quadgram_score(decrypt(clean_text, mapping), scores, floor)
            if new_score >= score:
                score = new_score
            else:
                # Worse, so undo the swap
                mapping[a], mapping[b] = mapping[b], mapping[a]

        # Keep the best run so far (dict() makes a copy so later runs don't change it)
        if score > best_overall:
            best_overall = score
            best_mapping = dict(mapping)

    cipher_row = ''
    plain_row = ''
    for l in alphabet:
        cipher_row = cipher_row + l
        plain_row = plain_row + best_mapping[l]
    print('\nBest score:', round(best_overall, 1))
    print('Cipher letters:', cipher_row)
    print('Guessed plain: ', plain_row)
    print('\nBest guess:')
    print(decrypt(clean_text, best_mapping))


while True:
    user_input = input('\n1 For Index of Coincidence Calculator\n2 For Caesar Cipher Decryption\n3 For Frequency Analysis\n4 For Hill Climbing\nDone to End Process\n>>> ')
    if user_input == '1':
        ioc_calc()
    elif user_input =='Done':
        break
    elif user_input == '2':
        cc_decryption()
    elif user_input == '3':
        frequency_analysis()
    elif user_input == '4':
        hill_climbing_decryption()
    else:
        print('Invalid Input')
