"""Vercel Python serverless function exposing the rule-based chatbot over HTTP.

Reuses chatbot.py and faq_dataset.json directly with Python standard libraries only.
"""

import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Ensure project root is importable when running inside Vercel's Python runtime.
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import chatbot  # noqa: E402

DATASET_PATH = ROOT_DIR / "faq_dataset.json"
MAX_BODY_BYTES = 16 * 1024  # 16 KB cap to guard against oversized payloads.

# Load dataset and compile matchers once per warm function instance.
_DATASET = chatbot.load_dataset(DATASET_PATH)
_GREETING_PATTERN = chatbot.build_greeting_pattern(_DATASET["greetings"])
_FAQ_MATCHERS = chatbot.build_faq_matchers(_DATASET["faqs"])
_VALID_FAQ_QUESTIONS = {item["question"] for item in _DATASET["faqs"]}
_VALID_TOPICS = {"greeting", "hours", "submission", "certificate", "faq", "exit", "fallback"}


def _sanitize_context(raw_context: Any) -> Dict[str, object]:
    """Validate and normalize client-supplied conversation state."""
    ctx = chatbot.create_initial_context()
    if not isinstance(raw_context, dict):
        return ctx

    has_greeted = raw_context.get("has_greeted")
    if isinstance(has_greeted, bool):
        ctx["has_greeted"] = has_greeted

    last_intent = raw_context.get("last_intent")
    if isinstance(last_intent, str) and last_intent in _VALID_TOPICS:
        ctx["last_intent"] = last_intent

    last_faq_question = raw_context.get("last_faq_question")
    if isinstance(last_faq_question, str) and last_faq_question in _VALID_FAQ_QUESTIONS:
        ctx["last_faq_question"] = last_faq_question

    turn_count = raw_context.get("turn_count")
    if isinstance(turn_count, int) and not isinstance(turn_count, bool) and turn_count >= 0:
        ctx["turn_count"] = min(turn_count, 10000)

    return ctx


def _extract_intent_labels(intents: Dict[str, object]) -> Tuple[List[str], List[str]]:
    """Return human-readable intent tags and matched FAQ questions."""
    labels: List[str] = []
    questions: List[str] = []

    if intents["is_empty"]:
        return ["empty"], []

    if intents["is_greeting"] and not intents["is_exit"]:
        labels.append("greeting")

    for faq in intents["matched_faqs"]:
        topic = str(faq.get("topic") or "faq")
        if topic not in labels:
            labels.append(topic)
        questions.append(str(faq["question"]))

    if intents["is_exit"]:
        labels.append("exit")

    if not labels:
        labels.append("fallback")

    return labels, questions


def process_chat_message(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Run one conversational turn through the rule-based chatbot engine."""
    raw_message = payload.get("message", "")
    if not isinstance(raw_message, str):
        raise ValueError("Field 'message' must be a string.")

    context = _sanitize_context(payload.get("context"))
    intents = chatbot.recognize_intents(
        raw_message,
        _GREETING_PATTERN,
        _FAQ_MATCHERS,
        context,
    )
    response_text, should_exit = chatbot.generate_response(intents, context)
    matched_intents, matched_questions = _extract_intent_labels(intents)

    return {
        "response": response_text,
        "should_exit": should_exit,
        "context": context,
        "matched_intents": matched_intents,
        "matched_questions": matched_questions,
    }


class handler(BaseHTTPRequestHandler):
    """Vercel serverless HTTP handler for /api/chat."""

    def _send_json(self, status_code: int, body: Dict[str, Any]) -> None:
        encoded = json.dumps(body).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(encoded)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Allow", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self) -> None:
        """Health and metadata endpoint for the chatbot API."""
        self._send_json(
            200,
            {
                "status": "ok",
                "assistant": "Student Support Chatbot",
                "mode": "rule-based",
                "greetings": _DATASET["greetings"],
                "topics": [item["question"] for item in _DATASET["faqs"]],
                "exit_commands": ["bye", "exit", "quit"],
            },
        )

    def do_POST(self) -> None:
        """Process a user message and return the chatbot's reply."""
        content_length_raw = self.headers.get("Content-Length", "0")
        try:
            content_length = int(content_length_raw)
        except ValueError:
            self._send_json(400, {"error": "Invalid Content-Length header."})
            return

        if content_length < 0 or content_length > MAX_BODY_BYTES:
            self._send_json(413, {"error": "Request body exceeds maximum allowed size (16 KB)."})
            return

        raw_body = self.rfile.read(content_length)
        if not raw_body:
            payload: Dict[str, Any] = {"message": ""}
        else:
            try:
                parsed = json.loads(raw_body.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._send_json(400, {"error": "Request body must be valid UTF-8 JSON."})
                return

            if not isinstance(parsed, dict):
                self._send_json(400, {"error": "JSON payload must be an object."})
                return
            payload = parsed

        try:
            result = process_chat_message(payload)
        except ValueError as exc:
            self._send_json(400, {"error": str(exc)})
            return
        except Exception as exc:
            print(f"Unhandled error in /api/chat: {exc}", file=sys.stderr)
            self._send_json(500, {"error": "Internal server error while processing message."})
            return

        self._send_json(200, result)

    def log_message(self, format: str, *args: Any) -> None:
        """Suppress noisy default HTTP server access logs."""
        return
