"""
Hangman Word Guessing Game (Console)

A terminal-based English word guessing game built with Python 3 standard library.
Players guess a hidden word one letter at a time with up to 6 incorrect attempts.
"""

from pathlib import Path
import random

# Maximum number of wrong guesses allowed before losing the round.
MAX_ATTEMPTS = 6

# Default word list path relative to this script's directory.
WORDS_FILE = Path(__file__).resolve().parent / "words.txt"

# Fallback words used if words.txt is missing, unreadable, or has no valid words.
FALLBACK_WORDS = [
    "python",
    "developer",
    "hangman",
    "terminal",
    "keyboard",
    "function",
    "variable",
    "algorithm",
    "database",
    "computer",
    "internet",
    "software",
    "program",
    "library",
    "project",
]

# Seven ASCII art stages corresponding to 0 through 6 incorrect guesses.
HANGMAN_STAGES = [
    """
      +-------+
      |       |
      |
      |
      |
      |
    ===========""",
    """
      +-------+
      |       |
      |       O
      |
      |
      |
    ===========""",
    """
      +-------+
      |       |
      |       O
      |       |
      |
      |
    ===========""",
    """
      +-------+
      |       |
      |       O
      |      /|
      |
      |
    ===========""",
    """
      +-------+
      |       |
      |       O
      |      /|\\
      |
      |
    ===========""",
    """
      +-------+
      |       |
      |       O
      |      /|\\
      |      /
      |
    ===========""",
    """
      +-------+
      |       |
      |       O
      |      /|\\
      |      / \\
      |
    ===========""",
]


def load_words(file_path=WORDS_FILE):
    """
    Load and validate English words from a text file.

    Filters out blank lines, Markdown code fences, non-alphabetic entries,
    words shorter than 3 characters, and duplicate words. Falls back to
    FALLBACK_WORDS if the file cannot be read or contains no valid words.
    """
    path = Path(file_path)
    unique_words = set()

    try:
        with path.open("r", encoding="utf-8") as file:
            for raw_line in file:
                word = raw_line.strip()

                # Skip empty lines and Markdown code fence markers (e.g., ``` or ~~~).
                if not word or word.startswith("```") or word.startswith("~~~"):
                    continue

                # Normalize to lowercase and keep only alphabetic ASCII English words.
                word = word.lower()
                if len(word) >= 3 and word.isascii() and word.isalpha():
                    unique_words.add(word)
    except FileNotFoundError:
        print(
            f"[Notice] Word list '{path.name}' was not found. "
            "Using the built-in fallback word list."
        )
        return list(FALLBACK_WORDS)
    except (OSError, UnicodeDecodeError) as error:
        print(
            f"[Notice] Could not read '{path.name}' ({error}). "
            "Using the built-in fallback word list."
        )
        return list(FALLBACK_WORDS)

    if not unique_words:
        print(
            f"[Notice] '{path.name}' contained no valid English words. "
            "Using the built-in fallback word list."
        )
        return list(FALLBACK_WORDS)

    return sorted(unique_words)


def choose_word(words):
    """Randomly select and return a secret word from the provided word list."""
    if not words:
        return random.choice(FALLBACK_WORDS)
    return random.choice(words)


def display_hangman(wrong_guesses):
    """Display and return the ASCII gallows stage for the current wrong guess count."""
    stage_index = max(0, min(wrong_guesses, len(HANGMAN_STAGES) - 1))
    stage_art = HANGMAN_STAGES[stage_index]
    print(stage_art)
    return stage_art


def display_word(secret_word, guessed_letters):
    """
    Build, display, and return the hidden word with underscores for unguessed letters.
    """
    formatted_word = " ".join(
        letter if letter in guessed_letters else "_" for letter in secret_word
    )
    print(f"\nWord: {formatted_word}")
    return formatted_word


def get_guess(guessed_letters):
    """
    Prompt the player for a single alphabetic English letter.

    Rejects empty entries, numbers, symbols, multi-letter strings, and already
    guessed letters without penalizing the player's remaining attempts.
    """
    while True:
        raw_input = input("Enter a letter: ").strip().lower()

        if len(raw_input) != 1:
            print("Invalid input: Please enter a single letter (a-z).")
            continue

        if not (raw_input.isascii() and raw_input.isalpha()):
            print("Invalid input: Numbers, spaces, and symbols are not allowed.")
            continue

        if raw_input in guessed_letters:
            print(
                f"You already guessed '{raw_input}'. "
                "Try a different letter (no attempt lost)."
            )
            continue

        return raw_input


def play_game(words):
    """
    Play a single round of Hangman.

    Returns True if the player wins the round, or False if they run out of attempts.
    """
    secret_word = choose_word(words)
    guessed_letters = set()
    wrong_guesses = 0

    print("\n" + "=" * 48)
    print(f"A new word has been selected ({len(secret_word)} letters)!")
    print("=" * 48)

    while wrong_guesses < MAX_ATTEMPTS:
        remaining_attempts = MAX_ATTEMPTS - wrong_guesses

        display_hangman(wrong_guesses)
        display_word(secret_word, guessed_letters)

        guessed_display = (
            ", ".join(sorted(guessed_letters)) if guessed_letters else "None"
        )
        print(f"Guessed letters    : {guessed_display}")
        print(f"Remaining attempts : {remaining_attempts} / {MAX_ATTEMPTS}\n")

        guess = get_guess(guessed_letters)
        guessed_letters.add(guess)

        if guess in secret_word:
            print(f"Good job! '{guess}' is in the word.")
        else:
            wrong_guesses += 1
            print(f"Sorry, '{guess}' is not in the word.")

        # Victory check: every letter in the secret word has been guessed.
        if all(letter in guessed_letters for letter in secret_word):
            display_hangman(wrong_guesses)
            display_word(secret_word, guessed_letters)
            print("\n" + "*" * 48)
            print("CONGRATULATIONS! YOU WON!")
            print(f"You guessed the word: {secret_word.upper()}")
            print(f"Wrong guesses used  : {wrong_guesses} / {MAX_ATTEMPTS}")
            print("*" * 48)
            return True

    # Defeat state: player reached the maximum number of wrong guesses.
    display_hangman(wrong_guesses)
    display_word(secret_word, guessed_letters)
    print("\n" + "-" * 48)
    print("GAME OVER! YOU RAN OUT OF ATTEMPTS.")
    print(f"The correct word was: {secret_word.upper()}")
    print("-" * 48)
    return False


def main():
    """Display the welcome screen, load words, and manage game replay."""
    print("=" * 48)
    print("     WELCOME TO HANGMAN WORD GUESSING GAME")
    print("=" * 48)
    print("Instructions:")
    print("- Guess the hidden English word one letter at a time.")
    print(f"- You have a maximum of {MAX_ATTEMPTS} incorrect attempts.")
    print("- Only single letters (a-z) are accepted.")
    print("- Repeated guesses do not cost an attempt.")
    print("- Type Ctrl+C at any time to exit the game.")
    print("=" * 48)

    words = load_words()
    print(f"Loaded {len(words)} valid English words.")

    wins = 0
    losses = 0

    try:
        while True:
            won = play_game(words)
            if won:
                wins += 1
            else:
                losses += 1

            print(f"\nScoreboard -> Wins: {wins} | Losses: {losses}")

            while True:
                replay = input("Play another round? (y/n): ").strip().lower()
                if replay in ("y", "yes"):
                    break
                if replay in ("n", "no"):
                    print("\nThanks for playing Hangman! Goodbye.")
                    return
                print("Please enter 'y' for yes or 'n' for no.")
    except (KeyboardInterrupt, EOFError):
        print("\n\nGame interrupted. Thanks for playing Hangman! Goodbye.")


if __name__ == "__main__":
    main()
