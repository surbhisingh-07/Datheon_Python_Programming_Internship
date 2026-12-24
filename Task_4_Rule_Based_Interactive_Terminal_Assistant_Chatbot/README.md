# Student Support Chatbot (Rule-Based Assistant)

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://student-support-chatbot-surbhi.vercel.app)

**Live Web App:** [https://student-support-chatbot-surbhi.vercel.app](https://student-support-chatbot-surbhi.vercel.app)

A complete, beginner-friendly, rule-based conversational chatbot built in **Python 3** using only standard libraries (`json`, `re`, and `pathlib`). It loads greetings and FAQs directly from `faq_dataset.json`, matches user queries with keyword and regular expression rules, handles multiple intents and contextual follow-ups, and runs both **interactively in the terminal** and as a **live web application on Vercel**.

## Features

- **Greeting Recognition**: Detects greetings from `faq_dataset.json` (`hello`, `hi`, `hey`, `good morning`, `good afternoon`) using word-boundary regex matching.
- **FAQ Recognition**: Answers questions about operating hours, internship project submission, and certificate issuance/delivery using the exact answers stored in `faq_dataset.json`.
- **Flexible Regex & Keyword Matching**: Normalizes input (lowercase, trimmed whitespace), understands alternative phrasings, and avoids false-positive substring matches (e.g., `"hi"` inside `"which"` or `"quit"` inside `"quite"`).
- **Multiple Intents**: Responds to combined queries such as `"Hi, what are your working hours and when will I receive my certificate?"` in the order asked.
- **Contextual Follow-Ups**: Remembers conversational state so follow-up questions like `"How long does it take?"` after asking about certificates or `"Are you open on weekends?"` after asking about working hours receive the right answer.
- **Fallback Handling**: Politely responds when a question is unrecognized without inventing answers outside the JSON dataset.
- **Exit Commands**: Cleanly exits on `bye`, `exit`, or `quit` (as well as `Ctrl+C` / EOF).
- **Error Handling**: Gracefully handles empty input, missing or invalid JSON files, malformed dataset schemas, and unexpected errors without crashing with tracebacks.

- **Terminal & Web Modes**: Run directly in the CLI (`python chatbot.py`) or try the live browser UI backed by a zero-dependency Python serverless function on Vercel.

## Live Deployment (Vercel)

- **Web App:** [https://student-support-chatbot-surbhi.vercel.app](https://student-support-chatbot-surbhi.vercel.app)
- **Health / Metadata API:** `GET /api/chat`
- **Chat API:** `POST /api/chat` with `{ "message": "...", "context": { ... } }`
- **Auto-Deploy:** Linked directly to the `main` branch on GitHub via Vercel (`vercel.json`).

## Project Structure

```text
.
├── api/
│   └── chat.py         # Vercel Python serverless API reusing chatbot.py
├── public/
│   ├── index.html      # Terminal-styled web chat interface
│   ├── styles.css      # Responsive UI styling
│   └── app.js          # Frontend client managing chat & session state
├── chatbot.py          # Main interactive terminal chatbot engine
├── faq_dataset.json    # Greetings and FAQ dataset (single source of responses)
├── vercel.json         # Vercel function bundling configuration
└── README.md           # Project documentation
```

## Requirements

- Python 3.8 or higher
- No external packages required (uses Python standard library only)

## Installation & Setup

1. Clone or download this project folder so that `chatbot.py` and `faq_dataset.json` remain in the same directory.
2. Verify Python 3 is installed:

   ```bash
   python --version
   ```

   *(On some systems, use `python3` instead of `python`.)*

## Usage

Run the chatbot from the project directory:

```bash
python chatbot.py
```

*(Or `python3 chatbot.py` on macOS/Linux.)*

### Example Session

```text
========================================
       STUDENT SUPPORT CHATBOT
========================================

Bot: Hello! Welcome to Student Support.
Bot: How can I assist you today?

You: Hi

Bot: Hello! Welcome to the Student Support Assistant. How can I help you?

You: What are your working hours?

Bot: We operate Monday through Friday from 9:00 AM to 6:00 PM IST.

You: How do I submit my internship project?

Bot: You can submit your public GitHub repository link through your Student Workspace.

You: When will I receive my certificate?

Bot: Certificates are reviewed and issued within 3-5 business days after your code review.

You: bye

Bot: Thank you for chatting! Have a great day!
```

## Exit Commands

Type any of the following to end the session:

- `bye`
- `exit`
- `quit`

You can also press `Ctrl+C` (or `Ctrl+D` / `Ctrl+Z` + Enter) to exit cleanly.

## Code Overview

- `load_dataset()` — Loads and validates `faq_dataset.json`.
- `normalize_text()` — Lowercases input and removes extra whitespace.
- `build_greeting_pattern()` — Builds a compiled regex from dataset greetings.
- `build_faq_matchers()` — Pairs dataset FAQs with regex intent rules and keyword fallback.
- `match_faqs()` — Matches single/multiple FAQs and contextual follow-ups.
- `recognize_intents()` — Detects empty input, greetings, FAQs, and exit commands.
- `generate_response()` — Composes replies using exact dataset answers and tracks state.
- `display_banner()` — Prints the terminal header and welcome prompt.
- `run_chatbot()` — Manages the interactive terminal conversation loop and error handling.
