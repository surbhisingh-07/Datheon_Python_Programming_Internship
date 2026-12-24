(() => {
  const messagesEl = document.getElementById("messages");
  const formEl = document.getElementById("chat-form");
  const inputEl = document.getElementById("user-input");
  const sendBtn = document.getElementById("send-btn");
  const resetBtn = document.getElementById("reset-btn");
  const statusPill = document.getElementById("status-pill");
  const turnCountEl = document.getElementById("turn-count");
  const greetedStateEl = document.getElementById("greeted-state");
  const lastIntentEl = document.getElementById("last-intent");
  const topicsListEl = document.getElementById("topics-list");
  const chips = Array.from(document.querySelectorAll(".chip"));

  const createInitialContext = () => ({
    has_greeted: false,
    last_intent: null,
    last_faq_question: null,
    turn_count: 0,
  });

  let context = createInitialContext();
  let sessionEnded = false;
  let isSending = false;

  function formatTime() {
    return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function updateStatePanel() {
    turnCountEl.textContent = String(context.turn_count || 0);
    greetedStateEl.textContent = context.has_greeted ? "Yes" : "No";
    lastIntentEl.textContent = context.last_intent || "none";

    if (sessionEnded) {
      statusPill.textContent = "Ended";
      statusPill.className = "pill pill-ended";
    } else {
      statusPill.textContent = "Online";
      statusPill.className = "pill pill-online";
    }
  }

  function setControlsDisabled(disabled) {
    inputEl.disabled = disabled;
    sendBtn.disabled = disabled;
    chips.forEach((chip) => {
      chip.disabled = disabled;
    });
  }

  function scrollToBottom() {
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function appendBanner() {
    const banner = document.createElement("div");
    banner.className = "banner";
    banner.textContent = [
      "========================================",
      "       STUDENT SUPPORT CHATBOT",
      "========================================",
    ].join("\n");
    messagesEl.appendChild(banner);
  }

  function appendMessage(role, text, options = {}) {
    const { intents = [], isError = false } = options;

    const wrapper = document.createElement("div");
    wrapper.className = `message message-${role}${isError ? " message-error" : ""}`;

    const meta = document.createElement("div");
    meta.className = "message-meta";
    const sender = document.createElement("span");
    sender.textContent = role === "user" ? "You" : "Bot";
    const time = document.createElement("span");
    time.textContent = formatTime();
    meta.append(sender, time);

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = text;

    wrapper.append(meta, bubble);

    if (role === "bot" && intents.length > 0) {
      const tagRow = document.createElement("div");
      tagRow.className = "intent-tags";
      intents.forEach((intent) => {
        const tag = document.createElement("span");
        const modifier =
          intent === "fallback" ? " tag-fallback" : intent === "exit" ? " tag-exit" : "";
        tag.className = `intent-tag${modifier}`;
        tag.textContent = `intent: ${intent}`;
        tagRow.appendChild(tag);
      });
      wrapper.appendChild(tagRow);
    }

    messagesEl.appendChild(wrapper);
    scrollToBottom();
  }

  function initSession() {
    context = createInitialContext();
    sessionEnded = false;
    isSending = false;
    messagesEl.innerHTML = "";
    appendBanner();
    appendMessage(
      "bot",
      "Hello! Welcome to Student Support.\nHow can I assist you today?"
    );
    setControlsDisabled(false);
    inputEl.placeholder = "Ask about business hours, project submission, or certificates...";
    updateStatePanel();
    inputEl.focus();
  }

  async function sendMessage(rawText) {
    if (isSending || sessionEnded) return;

    isSending = true;
    setControlsDisabled(true);

    if (rawText.trim().length > 0) {
      appendMessage("user", rawText);
    } else {
      appendMessage("user", "(empty message)");
    }

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: rawText, context }),
      });

      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(data.error || `Request failed with status ${res.status}`);
      }

      if (data.context && typeof data.context === "object") {
        context = data.context;
      }

      appendMessage("bot", data.response || "No response received.", {
        intents: Array.isArray(data.matched_intents) ? data.matched_intents : [],
      });

      if (data.should_exit) {
        sessionEnded = true;
        inputEl.placeholder = "Session ended. Click 'New Chat' to start again.";
      }
    } catch (err) {
      appendMessage(
        "bot",
        `Unable to reach the chatbot API: ${err.message}. Please try again.`,
        { isError: true }
      );
    } finally {
      isSending = false;
      setControlsDisabled(sessionEnded);
      updateStatePanel();
      if (!sessionEnded) {
        inputEl.focus();
      }
    }
  }

  async function loadMetadata() {
    try {
      const res = await fetch("/api/chat");
      if (!res.ok) return;
      const data = await res.json();
      if (Array.isArray(data.topics) && data.topics.length > 0) {
        topicsListEl.innerHTML = "";
        data.topics.forEach((topic) => {
          const li = document.createElement("li");
          li.textContent = topic;
          topicsListEl.appendChild(li);
        });
      }
    } catch {
      // Keep default topic labels if metadata fetch fails.
    }
  }

  formEl.addEventListener("submit", (event) => {
    event.preventDefault();
    const text = inputEl.value;
    inputEl.value = "";
    sendMessage(text);
  });

  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const prompt = chip.getAttribute("data-prompt") || "";
      inputEl.value = "";
      sendMessage(prompt);
    });
  });

  resetBtn.addEventListener("click", initSession);

  initSession();
  loadMetadata();
})();
