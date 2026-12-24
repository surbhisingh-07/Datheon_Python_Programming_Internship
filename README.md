# TASK 1

## Hangman Word Guessing Game (Console)

[![Play Online](https://img.shields.io/badge/Play%20Online-Launch%20Game-2ea44f?style=for-the-badge)](https://surbhisingh-07.github.io/Hangman_Word_Guessing_Game/)

**[Play the game directly in your browser → https://surbhisingh-07.github.io/Hangman_Word_Guessing_Game/](https://surbhisingh-07.github.io/Hangman_Word_Guessing_Game/)**

A clean, modular, beginner-friendly terminal-based **Hangman Word Guessing Game** written in Python 3 using only the standard library (plus a lightweight browser console via GitHub Pages so anyone can click and play instantly).

## Description

In this interactive console game, the computer randomly selects a secret English word from the supplied `words.txt` dictionary. Your goal is to uncover the hidden word one letter at a time before running out of your 6 incorrect attempts. After every wrong guess, the ASCII gallows illustration progresses toward completion.

## Features

- Loads and validates words from the supplied `words.txt` file
  - Strips whitespace, blank lines, and Markdown code fences (```` ``` ```` / `~~~`)
  - Normalizes words to lowercase
  - Keeps only alphabetic ASCII English words with at least 3 characters
  - Removes duplicate entries automatically
  - Handles missing, unreadable, or empty word files gracefully with a built-in fallback list
- Seven progressive ASCII art gallows stages (0 to 6 wrong guesses)
- Real-time display of hidden word progress, guessed letters, and remaining attempts
- Robust input validation (rejects numbers, symbols, blank inputs, and multi-letter guesses without crashing)
- Duplicate guesses are detected and do not deduct an attempt
- Clear victory and defeat banners (reveals the secret word on defeat)
- Session scoreboard tracking wins and losses
- Replay prompt so you can start another round immediately
- Graceful handling of `Ctrl+C` / EOF exit
- Zero external dependencies

## Technologies Used

- **Python 3** (standard library only: `pathlib`, `random`)
- **Terminal / Console UI** with ASCII art

## Project Folder Structure

```text
Hangman_Word_Guessing_Game/
├── hangman.py
├── index.html
├── words.txt
├── README.md
└── .gitignore
```

## Installation Instructions

1. Ensure **Python 3.8+** is installed on your machine. Verify with:
   ```bash
   python --version
   ```
   *(On some systems, use `python3 --version`.)*
2. Download or clone this repository:
   ```bash
   git clone https://github.com/surbhisingh-07/Hangman_Word_Guessing_Game.git
   cd Hangman_Word_Guessing_Game
   ```
3. No additional packages need to be installed.

## How to Run the Game

From inside the `Hangman_Word_Guessing_Game` directory, run:

```bash
python hangman.py
```

*(Or `python3 hangman.py` depending on your Python setup.)*

## Game Rules

1. A secret English word (3 or more letters) is chosen at random from `words.txt`.
2. Each hidden letter is displayed as an underscore (`_`).
3. You may guess **one alphabetic letter (`a`–`z`)** per turn.
4. Correct guesses reveal all matching positions of that letter in the word.
5. Incorrect guesses draw the next part of the hangman figure and deduct **1 attempt**.
6. You have a maximum of **6 incorrect attempts** per round:
   - `0` wrong: empty gallows
   - `1` wrong: head
   - `2` wrong: body
   - `3` wrong: one arm
   - `4` wrong: second arm
   - `5` wrong: one leg
   - `6` wrong: second leg (game over)
7. Duplicate guesses and invalid entries (numbers, symbols, or multiple letters) are rejected without losing an attempt.
8. Guess all letters in the word to win, or see the secret word revealed if you run out of attempts.
9. After each round, choose `y` to play again or `n` to exit.

## Example Gameplay

```text
================================================
     WELCOME TO HANGMAN WORD GUESSING GAME
================================================
Instructions:
- Guess the hidden English word one letter at a time.
- You have a maximum of 6 incorrect attempts.
- Only single letters (a-z) are accepted.
- Repeated guesses do not cost an attempt.
- Type Ctrl+C at any time to exit the game.
================================================
Loaded 9474 valid English words.

================================================
A new word has been selected (6 letters)!
================================================

      +-------+
      |       |
      |
      |
      |
      |
    ===========

Word: _ _ _ _ _ _
Guessed letters    : None
Remaining attempts : 6 / 6

Enter a letter: p
Good job! 'p' is in the word.

      +-------+
      |       |
      |
      |
      |
      |
    ===========

Word: p _ _ _ _ _
Guessed letters    : p
Remaining attempts : 6 / 6

Enter a letter: z
Sorry, 'z' is not in the word.

      +-------+
      |       |
      |       O
      |
      |
      |
    ===========

Word: p _ _ _ _ _
Guessed letters    : p, z
Remaining attempts : 5 / 6

Enter a letter: p
You already guessed 'p'. Try a different letter (no attempt lost).
Enter a letter: 12
Invalid input: Please enter a single letter (a-z).
...
************************************************
CONGRATULATIONS! YOU WON!
You guessed the word: PYTHON
Wrong guesses used  : 1 / 6
************************************************

Scoreboard -> Wins: 1 | Losses: 0
Play another round? (y/n): n

Thanks for playing Hangman! Goodbye.
```

---

# TASK 2

## Stock Portfolio Performance Tracker (Python CLI + Live Web App)

[![Live on Vercel](https://img.shields.io/badge/Live%20Demo-Vercel-000000?style=for-the-badge&logo=vercel)](https://stock-portfolio-performance-tracker.vercel.app)

- **Open Live Web App (Vercel):** [stock-portfolio-performance-tracker.vercel.app](https://stock-portfolio-performance-tracker.vercel.app)
- **Task 2 Folder in This Repo:** [Task_2_Stock_Portfolio_Performance_Tracker](./Task_2_Stock_Portfolio_Performance_Tracker)
- **Standalone Task 2 Repository:** [surbhisingh-07/Stock-Portfolio-Performance-Tracker](https://github.com/surbhisingh-07/Stock-Portfolio-Performance-Tracker)

Includes the modular Python 3 CLI (`portfolio.py`), the full 503-company S&P 500 metadata dataset (`sp500_companies.csv`), timestamped CSV export (`portfolio_summary.csv`), and the responsive browser web tracker (`index.html`, `styles.css`, `app.js`) with `localStorage` persistence, charts, and CSV/JSON backup & restore. See [Task_2_Stock_Portfolio_Performance_Tracker/README.md](./Task_2_Stock_Portfolio_Performance_Tracker/README.md) for full documentation.

---

# TASK 3

## Automated File Organizer & Cleanup Utility (Python CLI + Live Web App)

[![Live on Vercel](https://img.shields.io/badge/Live%20Demo-Vercel-000000?style=for-the-badge&logo=vercel)](https://automated-file-organizer-cleanup-ut.vercel.app)

- **Open Live Web App (Vercel):** [automated-file-organizer-cleanup-ut.vercel.app](https://automated-file-organizer-cleanup-ut.vercel.app)
- **Task 3 Folder in This Repo:** [Task_3_Automated_File_Organizer_Cleanup_Utility](./Task_3_Automated_File_Organizer_Cleanup_Utility)
- **Standalone Task 3 Repository:** [surbhisingh-07/Automated-File-Organizer-Cleanup-Utility](https://github.com/surbhisingh-07/Automated-File-Organizer-Cleanup-Utility)

Includes the modular Python 3 CLI (`organizer.py`), isolated `unittest` suite (`tests/test_organizer.py`), dependency notes (`requirements.txt`), and the interactive browser preview web app (`web/index.html`, `web/styles.css`, `web/app.js`) with dry-run preview, duplicate renaming, hidden/log file protection, simulated `PermissionError` handling, and downloadable `organizer.log`. See [Task_3_Automated_File_Organizer_Cleanup_Utility/README.md](./Task_3_Automated_File_Organizer_Cleanup_Utility/README.md) for full documentation.

---

# TASK 4

## Rule-Based Interactive Terminal Assistant / Chatbot (Python CLI + Live Web App)

[![Live on Vercel](https://img.shields.io/badge/Live%20Demo-Vercel-000000?style=for-the-badge&logo=vercel)](https://student-support-chatbot-surbhi.vercel.app)

- **Open Live Web App (Vercel):** [student-support-chatbot-surbhi.vercel.app](https://student-support-chatbot-surbhi.vercel.app)
- **Task 4 Folder in This Repo:** [Task_4_Rule_Based_Interactive_Terminal_Assistant_Chatbot](./Task_4_Rule_Based_Interactive_Terminal_Assistant_Chatbot)
- **Standalone Task 4 Repository:** [surbhisingh-07/Rule-Based-Interactive-Terminal-Assistant-Chatbot](https://github.com/surbhisingh-07/Rule-Based-Interactive-Terminal-Assistant-Chatbot)

Includes the modular Python 3 CLI chatbot (`chatbot.py`), the exact supplied JSON FAQ & greetings dataset (`faq_dataset.json`), zero-dependency Python serverless API (`api/chat.py`), Vercel configuration (`vercel.json`), and the responsive terminal-styled web interface (`public/index.html`, `public/styles.css`, `public/app.js`) supporting regex intent matching, multi-intent queries, contextual follow-ups, exit commands, and full error handling. See [Task_4_Rule_Based_Interactive_Terminal_Assistant_Chatbot/README.md](./Task_4_Rule_Based_Interactive_Terminal_Assistant_Chatbot/README.md) for full documentation.

---

## Author

- **[Surbhi kumari]** — GitHub: [surbhisingh-07](https://github.com/surbhisingh-07)
