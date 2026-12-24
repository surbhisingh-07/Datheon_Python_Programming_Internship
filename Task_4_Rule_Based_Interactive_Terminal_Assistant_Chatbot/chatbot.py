"""Rule-Based Interactive Terminal Assistant / Student Support Chatbot.

Uses keyword matching, regular expressions, and a JSON FAQ dataset
with Python standard libraries only.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Pattern, Tuple

# Default path to the FAQ dataset, resolved relative to this script.
DEFAULT_DATASET_PATH = Path(__file__).resolve().parent / "faq_dataset.json"

# Standard messages used across the chatbot interface.
FALLBACK_MESSAGE = (
    "I'm sorry, I couldn't understand that. You can ask me about "
    "business hours, internship project submission, or certificate issuance."
)
GOODBYE_MESSAGE = "Thank you for chatting! Have a great day!"
EMPTY_INPUT_MESSAGE = "Please enter a question or greeting so I can help you."

# Common English stopwords excluded during generic FAQ keyword fallback.
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "i", "in", "is", "it", "me", "my", "of", "on",
    "or", "our", "should", "tell", "the", "to", "what", "when", "where",
    "which", "who", "will", "with", "you", "your",
}

# Topic-specific regex rules mapped to known FAQ question themes.
# Answers are NEVER hardcoded here; they are always read from faq_dataset.json.
FAQ_TOPIC_RULES: Dict[str, Dict[str, object]] = {
    "hours": {
        "question_identifier": re.compile(
            r"\b(?:hours?|operat(?:e|ion|ing)|open|working|business|timings?)\b",
            re.IGNORECASE,
        ),
        "patterns": [
            re.compile(
                r"\b(?:working|business|office|support|operating|opening|"
                r"work|company|service|operational)\s+hours?\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\bhours?\s+(?:of|for)\s+(?:operation|business|work|support|service)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:what|which)\s+(?:are\s+)?(?:your|the)?\s*hours?\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:when|what\s+time|which\s+days?|what\s+days?)\s+"
                r"(?:are\s+you|do\s+you|is\s+(?:support|the\s+office|it))\s+"
                r"(?:open|closed?|operate|operating|available|work|working)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\bare\s+you\s+(?:open|available|working)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:office|working|business|support|work)\s+timings?\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:your|the)\s+(?:timings?|schedule|availability)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:open|close|closing)\s+time\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:mon(?:day)?|tue(?:sday)?|wed(?:nesday)?|thu(?:rsday)?|"
                r"fri(?:day)?|sat(?:urday)?|sun(?:day)?|weekends?|weekdays?)\b"
                r".*\b(?:open|closed?|hours?|work|working|available|operate)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:open|closed?|hours?|work|working|available|operate)\b"
                r".*\b(?:sat(?:urday)?|sun(?:day)?|weekends?|weekdays?|today)\b",
                re.IGNORECASE,
            ),
        ],
        "exclude_patterns": [
            re.compile(r"\bopen\s+source\b", re.IGNORECASE),
        ],
        "followup_patterns": [
            re.compile(
                r"\b(?:which|what)\s+days?\b|\bweekends?\b|\bsaturday\b|\bsunday\b|"
                r"\bwhat\s+about\s+(?:today|tomorrow|weekends?|sat(?:urday)?|sun(?:day)?)\b|"
                r"\bwhen\s+do\s+you\s+close\b|\bclosing\s+time\b",
                re.IGNORECASE,
            ),
        ],
    },
    "submission": {
        "question_identifier": re.compile(
            r"\b(?:submit|submission|internship|project)\b",
            re.IGNORECASE,
        ),
        "patterns": [
            re.compile(
                r"\b(?:submit|submitting|turn\s+in|hand\s+in|upload|send|share|post)\b"
                r".{0,35}\b(?:internship|project|assignment|work|github|repo(?:sitory)?|link)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:internship|project|assignment|github|repo(?:sitory)?)\b"
                r".{0,35}\b(?:submit|submitting|submission|turn\s+in|upload|send|share|link|portal|workspace)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\b(?:internship\s+)?project\s+submission\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\bwhere\s+(?:do|can|should)\s+i\s+(?:put|paste|add|submit|upload|send|share)\b"
                r".{0,25}\b(?:github|repo(?:sitory)?|project|internship|link)\b",
                re.IGNORECASE,
            ),
            re.compile(
                r"\bstudent\s+workspace\b",
                re.IGNORECASE,
            ),
        ],
        "exclude_patterns": [
            re.compile(
                r"\b(?:complaint|ticket|feedback|refund|resignation|leave\s+request|bug\s+report)\b",
                re.IGNORECASE,
            ),
        ],
        "followup_patterns": [
            re.compile(
                r"\b(?:where|how)\s+(?:do|can|should)\s+i\s+(?:upload|send|share|submit|paste)\s+it\b|"
                r"\bwhat\s+link\b|\bsubmission\s+(?:link|portal|steps?|process)\b|"
                r"\bprivate\s+(?:or\s+)?public\b",
                re.IGNORECASE,
            ),
        ],
    },
    "certificate": {
        "question_identifier": re.compile(
            r"\b(?:certificat(?:e|ion)|receive)\b",
            re.IGNORECASE,
        ),
        "patterns": [
            re.compile(
                r"\bcertificates?\b",
                re.IGNORECASE,
            ),
        ],
        "exclude_patterns": [
            re.compile(
                r"\b(?:ssl|tls|https|x\.?509|digital\s+signing|birth|marriage|"
                r"death|medical|doctor|gift|property|income|caste|domicile)\s+certificates?\b",
                re.IGNORECASE,
            ),
        ],
        "followup_patterns": [
            re.compile(
                r"\bhow\s+long\s+(?:does|will)\s+(?:it|that)\s+take\b|"
                r"\bhow\s+many\s+(?:business\s+)?days\b|"
                r"\bwhen\s+(?:will|do)\s+i\s+(?:get|receive)\s+it\b|"
                r"\bdelivery\s+time\b|\bissuance\s+time\b|\bprocessing\s+time\b",
                re.IGNORECASE,
            ),
        ],
    },
}

# Strict exit pattern prevents false matches like "I am quite confused".
EXIT_EXACT_PATTERN = re.compile(
    r"^(?:(?:ok|okay|alright|well|thanks?|thank\s+you)\s+)*"
    r"(?:bye|exit|quit)"
    r"(?:\s+(?:now|for\s+now|bot|assistant|everyone|thanks?|thank\s+you))*$",
    re.IGNORECASE,
)

# Detects trailing or leading standalone exit words in multi-intent messages.
EXIT_EDGE_PATTERN = re.compile(
    r"(?:^(?:bye|exit|quit)\b|\b(?:bye|exit|quit)$)",
    re.IGNORECASE,
)


def load_dataset(file_path: Path = DEFAULT_DATASET_PATH) -> Dict[str, object]:
    """Load and validate the JSON dataset containing greetings and FAQs.

    Args:
        file_path: Path to the JSON dataset file.

    Returns:
        A validated dictionary with "greetings" (list of strings) and
        "faqs" (list of dicts with "question" and "answer" keys).

    Raises:
        FileNotFoundError: If the dataset file does not exist.
        ValueError: If the JSON content is invalid or missing required fields.
        OSError: If the file cannot be read due to system/permission errors.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Dataset file not found: '{path}'. "
            "Please make sure 'faq_dataset.json' is in the same directory as 'chatbot.py'."
        )

    if not path.is_file():
        raise ValueError(f"Dataset path is not a file: '{path}'.")

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in '{path}' at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc
    except UnicodeDecodeError as exc:
        raise ValueError(
            f"Unable to read '{path}' as UTF-8 text: {exc}"
        ) from exc

    if not isinstance(data, dict):
        raise ValueError("Dataset JSON root must be an object with 'greetings' and 'faqs'.")

    greetings = data.get("greetings")
    if not isinstance(greetings, list) or not all(
        isinstance(item, str) and item.strip() for item in greetings
    ):
        raise ValueError("Dataset 'greetings' must be a list of non-empty strings.")

    faqs = data.get("faqs")
    if not isinstance(faqs, list) or len(faqs) == 0:
        raise ValueError("Dataset 'faqs' must be a non-empty list of FAQ objects.")

    for index, entry in enumerate(faqs, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"FAQ entry #{index} must be an object.")
        question = entry.get("question")
        answer = entry.get("answer")
        if not isinstance(question, str) or not question.strip():
            raise ValueError(f"FAQ entry #{index} is missing a valid 'question' string.")
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError(f"FAQ entry #{index} is missing a valid 'answer' string.")

    return data


def normalize_text(text: str) -> str:
    """Convert text to lowercase and collapse unnecessary whitespace."""
    if not isinstance(text, str):
        return ""
    return re.sub(r"\s+", " ", text.strip().lower())


def strip_edge_punctuation(text: str) -> str:
    """Remove punctuation around text for clean exact-phrase checks."""
    cleaned = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", cleaned).strip()


def build_greeting_pattern(greetings: List[str]) -> Pattern[str]:
    """Compile a word-boundary regex matching any greeting from the dataset."""
    normalized_greetings = [normalize_text(g) for g in greetings if normalize_text(g)]
    # Sort longest phrases first so e.g. "good morning" is checked cleanly.
    normalized_greetings.sort(key=len, reverse=True)
    escaped = [re.escape(greeting) for greeting in normalized_greetings]
    pattern_text = r"\b(?:" + "|".join(escaped) + r")\b"
    return re.compile(pattern_text, re.IGNORECASE)


def _identify_faq_topic(question: str) -> Optional[str]:
    """Determine which predefined rule topic best corresponds to an FAQ question."""
    for topic, rule in FAQ_TOPIC_RULES.items():
        identifier = rule["question_identifier"]
        if identifier.search(question):
            return topic
    return None


def _extract_keywords(text: str) -> List[str]:
    """Extract meaningful alphanumeric keywords excluding common stopwords."""
    words = re.findall(r"\b[a-z0-9]+\b", normalize_text(text))
    return [word for word in words if word not in STOPWORDS and len(word) > 2]


def build_faq_matchers(faqs: List[Dict[str, str]]) -> List[Dict[str, object]]:
    """Build matcher descriptors for each FAQ loaded from the dataset."""
    matchers: List[Dict[str, object]] = []

    for faq in faqs:
        question = faq["question"]
        topic = _identify_faq_topic(question)
        rule = FAQ_TOPIC_RULES.get(topic, {}) if topic else {}

        matchers.append(
            {
                "question": question,
                "answer": faq["answer"],
                "topic": topic,
                "patterns": rule.get("patterns", []),
                "exclude_patterns": rule.get("exclude_patterns", []),
                "followup_patterns": rule.get("followup_patterns", []),
                "keywords": _extract_keywords(question),
                "normalized_question": strip_edge_punctuation(normalize_text(question)),
            }
        )

    return matchers


def match_faqs(
    normalized_text: str,
    faq_matchers: List[Dict[str, object]],
    context: Dict[str, object],
) -> List[Dict[str, object]]:
    """Match user input against FAQ regex rules, keywords, and conversation context.

    Supports multiple FAQs in a single query and preserves the order in which
    each matched topic appears in the user's message.
    """
    if not normalized_text:
        return []

    cleaned_text = strip_edge_punctuation(normalized_text)
    matched_with_positions: List[Tuple[int, Dict[str, object]]] = []

    for matcher in faq_matchers:
        exclude_patterns = matcher["exclude_patterns"]
        if any(pattern.search(normalized_text) for pattern in exclude_patterns):
            continue

        earliest_pos: Optional[int] = None

        # 1. Exact normalized question match.
        if cleaned_text and cleaned_text == matcher["normalized_question"]:
            earliest_pos = 0

        # 2. Topic-specific regex pattern matches.
        if earliest_pos is None:
            for pattern in matcher["patterns"]:
                match = pattern.search(normalized_text)
                if match:
                    if earliest_pos is None or match.start() < earliest_pos:
                        earliest_pos = match.start()

        # 3. Generic keyword-overlap fallback for custom FAQs without topic rules.
        if earliest_pos is None and matcher["topic"] is None:
            keywords = matcher["keywords"]
            if keywords:
                user_words = set(_extract_keywords(normalized_text))
                overlap = [kw for kw in keywords if kw in user_words]
                if len(overlap) >= max(1, (len(keywords) + 1) // 2):
                    first_kw_pos = min(
                        normalized_text.find(kw)
                        for kw in overlap
                        if normalized_text.find(kw) != -1
                    )
                    earliest_pos = first_kw_pos

        if earliest_pos is not None:
            matched_with_positions.append((earliest_pos, matcher))

    # 4. Contextual follow-up match if no explicit FAQ intent was found.
    if not matched_with_positions and context.get("last_faq_question"):
        last_question = context["last_faq_question"]
        for matcher in faq_matchers:
            if matcher["question"] != last_question:
                continue
            for pattern in matcher["followup_patterns"]:
                match = pattern.search(normalized_text)
                if match:
                    matched_with_positions.append((match.start(), matcher))
                    break

    matched_with_positions.sort(key=lambda item: item[0])
    return [matcher for _, matcher in matched_with_positions]


def is_exit_intent(normalized_text: str, has_faq_match: bool) -> bool:
    """Detect whether the user wants to exit the chatbot."""
    cleaned_text = strip_edge_punctuation(normalized_text)
    if not cleaned_text:
        return False

    if EXIT_EXACT_PATTERN.fullmatch(cleaned_text):
        return True

    # Allow combining a question with a leading or trailing exit word (e.g. "hours? bye").
    if has_faq_match and EXIT_EDGE_PATTERN.search(cleaned_text):
        return True

    return False


def recognize_intents(
    user_input: str,
    greeting_pattern: Pattern[str],
    faq_matchers: List[Dict[str, object]],
    context: Dict[str, object],
) -> Dict[str, object]:
    """Analyze user input and return detected intents."""
    normalized_text = normalize_text(user_input)

    if not normalized_text:
        return {
            "is_empty": True,
            "is_greeting": False,
            "is_exit": False,
            "matched_faqs": [],
        }

    matched_faqs = match_faqs(normalized_text, faq_matchers, context)
    is_greeting = bool(greeting_pattern.search(normalized_text))
    is_exit = is_exit_intent(normalized_text, has_faq_match=bool(matched_faqs))

    return {
        "is_empty": False,
        "is_greeting": is_greeting,
        "is_exit": is_exit,
        "matched_faqs": matched_faqs,
    }


def generate_response(
    intents: Dict[str, object],
    context: Dict[str, object],
) -> Tuple[str, bool]:
    """Build the bot response text from recognized intents and update context.

    Returns:
        A tuple of (response_text, should_exit).
    """
    if intents["is_empty"]:
        return EMPTY_INPUT_MESSAGE, False

    response_parts: List[str] = []
    matched_faqs = intents["matched_faqs"]
    is_greeting = intents["is_greeting"]
    is_exit = intents["is_exit"]

    context["turn_count"] = int(context.get("turn_count", 0)) + 1

    # Add greeting response (adjust phrasing based on conversational state).
    if is_greeting and not is_exit:
        if not context.get("has_greeted"):
            if matched_faqs:
                response_parts.append("Hello! Welcome to the Student Support Assistant.")
            else:
                response_parts.append(
                    "Hello! Welcome to the Student Support Assistant. How can I help you?"
                )
            context["has_greeted"] = True
        else:
            if matched_faqs:
                response_parts.append("Hello again!")
            else:
                response_parts.append("Hello again! How else can I assist you?")
        context["last_intent"] = "greeting"
    elif is_greeting and is_exit and not matched_faqs:
        response_parts.append(GOODBYE_MESSAGE)
        context["last_intent"] = "exit"
        return "\n".join(response_parts), True

    # Add exact answers from faq_dataset.json for all matched FAQs.
    if matched_faqs:
        for faq in matched_faqs:
            response_parts.append(str(faq["answer"]))
        last_faq = matched_faqs[-1]
        context["last_intent"] = last_faq.get("topic") or "faq"
        context["last_faq_question"] = last_faq["question"]

    # Add goodbye message if an exit command was recognized.
    if is_exit:
        response_parts.append(GOODBYE_MESSAGE)
        context["last_intent"] = "exit"
        return "\n".join(response_parts), True

    # If nothing matched, return the polite fallback response.
    if not response_parts:
        context["last_intent"] = "fallback"
        return FALLBACK_MESSAGE, False

    return "\n".join(response_parts), False


def display_banner() -> None:
    """Print the terminal welcome banner."""
    print("=" * 40)
    print("       STUDENT SUPPORT CHATBOT")
    print("=" * 40)
    print()
    print("Bot: Hello! Welcome to Student Support.")
    print("Bot: How can I assist you today?")
    print()


def create_initial_context() -> Dict[str, object]:
    """Create a fresh conversation state dictionary."""
    return {
        "has_greeted": False,
        "last_intent": None,
        "last_faq_question": None,
        "turn_count": 0,
    }


def run_chatbot(dataset_path: Path = DEFAULT_DATASET_PATH) -> int:
    """Initialize the chatbot and run the interactive terminal loop.

    Returns:
        Exit code (0 for normal exit, 1 for dataset/startup errors).
    """
    try:
        dataset = load_dataset(dataset_path)
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Error: {exc}")
        return 1

    greeting_pattern = build_greeting_pattern(dataset["greetings"])
    faq_matchers = build_faq_matchers(dataset["faqs"])
    context = create_initial_context()

    display_banner()

    while True:
        try:
            user_input = input("You: ")
        except (KeyboardInterrupt, EOFError):
            print(f"\n\nBot: {GOODBYE_MESSAGE}")
            return 0

        try:
            intents = recognize_intents(user_input, greeting_pattern, faq_matchers, context)
            response, should_exit = generate_response(intents, context)
        except Exception as exc:
            print(f"\nBot: An unexpected error occurred while processing your message: {exc}\n")
            continue

        print(f"\nBot: {response}\n")

        if should_exit:
            return 0


def main() -> None:
    """Application entry point."""
    raise SystemExit(run_chatbot())


if __name__ == "__main__":
    main()
