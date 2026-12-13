document.addEventListener("DOMContentLoaded", () => {
  const messagesContainer = document.getElementById("chat-messages");
  const chatInput = document.getElementById("chat-input");
  const sendBtn = document.getElementById("chat-send-btn");
  const csrfMeta = document.querySelector('meta[name="csrf-token"]');
  const quickPromptButtons = document.querySelectorAll(".quick-prompt-btn");

  if (!messagesContainer || !chatInput || !sendBtn) return;

  const logoUrl = messagesContainer.dataset.logoUrl || "/static/img/mindly-logo.jpg";
  const csrfToken = csrfMeta ? csrfMeta.getAttribute("content") : "";
  let isSending = false;

  function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
  }

  function appendUserBubble(text) {
    const wrapper = document.createElement("div");
    wrapper.className = "flex items-end justify-end gap-2";

    const bubble = document.createElement("div");
    bubble.className =
      "bg-ink-800 text-white px-4 py-3 rounded-2xl rounded-br-sm max-w-[82%] shadow-2xs whitespace-pre-wrap break-words";
    bubble.textContent = text;

    const badge = document.createElement("div");
    badge.className =
      "w-7 h-7 rounded-full bg-sage-600 text-white text-[10px] font-bold flex items-center justify-center shrink-0";
    badge.textContent = "Mhs";

    wrapper.appendChild(bubble);
    wrapper.appendChild(badge);
    messagesContainer.appendChild(wrapper);
    scrollToBottom();
  }

  function appendLoadingBubble() {
    const wrapper = document.createElement("div");
    wrapper.id = "chat-loading-bubble";
    wrapper.className = "flex items-start gap-2.5";

    const avatar = document.createElement("img");
    avatar.src = logoUrl;
    avatar.alt = "Mindly";
    avatar.className =
      "w-7 h-7 rounded-full object-cover border border-cream-200 shrink-0 mt-0.5";

    const bubble = document.createElement("div");
    bubble.className =
      "bg-cream-100 border border-cream-200 text-ink-500 px-4 py-3 rounded-2xl rounded-tl-sm text-xs italic";
    bubble.textContent = "Sedang mencari rujukan layanan...";

    wrapper.appendChild(avatar);
    wrapper.appendChild(bubble);
    messagesContainer.appendChild(wrapper);
    scrollToBottom();
    return wrapper;
  }

  function appendAssistantBubble(answerText, sources = [], isError = false) {
    const wrapper = document.createElement("div");
    wrapper.className = "flex items-start gap-2.5";

    const avatar = document.createElement("img");
    avatar.src = logoUrl;
    avatar.alt = "Mindly";
    avatar.className =
      "w-7 h-7 rounded-full object-cover border border-cream-200 shrink-0 mt-0.5";

    const bubble = document.createElement("div");
    bubble.className = isError
      ? "bg-red-50 border border-red-200 text-red-700 px-4 py-3.5 rounded-2xl rounded-tl-sm max-w-[85%] space-y-2"
      : "bg-cream-100 border border-cream-200 text-ink-800 px-4 py-3.5 rounded-2xl rounded-tl-sm max-w-[85%] space-y-2.5";

    const body = document.createElement("p");
    body.className = "whitespace-pre-wrap break-words";
    body.textContent = answerText;
    bubble.appendChild(body);

    if (Array.isArray(sources) && sources.length > 0) {
      const sourceBox = document.createElement("div");
      sourceBox.className =
        "pt-2 border-t border-cream-200/80 flex flex-wrap items-center gap-1.5 text-[11px] text-ink-500";

      const label = document.createElement("span");
      label.className = "font-semibold";
      label.textContent = "Rujukan:";
      sourceBox.appendChild(label);

      sources.forEach((src) => {
        if (!src || !src.url) return;
        const link = document.createElement("a");
        link.href = src.url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.className =
          "inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-white border border-cream-200 text-sage-700 hover:bg-sage-50 font-medium transition";
        link.textContent = `[${src.id || "Ref"}] ${src.title || src.url}`;
        sourceBox.appendChild(link);
      });

      bubble.appendChild(sourceBox);
    }

    wrapper.appendChild(avatar);
    wrapper.appendChild(bubble);
    messagesContainer.appendChild(wrapper);
    scrollToBottom();
  }

  function setControlsDisabled(disabled) {
    chatInput.disabled = disabled;
    sendBtn.disabled = disabled;
    quickPromptButtons.forEach((btn) => {
      btn.disabled = disabled;
    });
  }

  async function sendMessage(presetQuestion = null) {
    if (isSending) return;
    const question =
      typeof presetQuestion === "string" ? presetQuestion.trim() : chatInput.value.trim();
    if (!question) return;

    isSending = true;
    if (typeof presetQuestion !== "string") {
      chatInput.value = "";
    }
    setControlsDisabled(true);

    appendUserBubble(question);
    const loadingEl = appendLoadingBubble();

    try {
      const response = await fetch("/api/chatbot", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify({ question }),
      });

      const data = await response.json().catch(() => ({}));
      loadingEl.remove();

      if (!response.ok) {
        appendAssistantBubble(
          data.error || "Terjadi kendala saat memproses pertanyaan.",
          [],
          true
        );
      } else {
        appendAssistantBubble(
          data.answer || "Maaf, tidak ada respons yang dapat ditampilkan.",
          data.sources || []
        );
      }
    } catch (err) {
      loadingEl.remove();
      appendAssistantBubble(
        "Koneksi ke server lokal terputus. Pastikan Flask sedang berjalan.",
        [],
        true
      );
    } finally {
      isSending = false;
      setControlsDisabled(false);
      chatInput.focus();
    }
  }

  quickPromptButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const promptText = btn.dataset.prompt || btn.textContent;
      sendMessage(promptText);
    });
  });

  sendBtn.addEventListener("click", () => sendMessage());
  chatInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  });
});