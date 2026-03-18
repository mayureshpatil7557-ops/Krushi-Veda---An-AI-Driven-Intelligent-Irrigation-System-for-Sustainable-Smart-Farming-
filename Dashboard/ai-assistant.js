document.addEventListener("DOMContentLoaded", () => {

  const chatWindow = document.getElementById("chatWindow");
  const userInput = document.getElementById("userInput");
  const sendBtn = document.getElementById("sendBtn");
  const typingIndicator = document.getElementById("typingIndicator");

  const CHAT_API = "/api/chat"; // backend endpoint (future-ready)

  /* ======================
     UI HELPERS
update it full for me  
  ====================== */
  function addMessage(text, sender) {
  const msg = document.createElement("div");
  msg.className = `message ${sender}`;
  msg.textContent = text;   // 👈 IMPORTANT
  chatWindow.appendChild(msg);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

  function addMessage(text, sender) {
    const msg = document.createElement("div");
    msg.className = `message ${sender}`;
    msg.textContent = text;

    chatWindow.appendChild(msg);
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }

  function showTyping(show = true) {
    typingIndicator.style.display = show ? "block" : "none";
  }

  function disableInput(disabled = true) {
    userInput.disabled = disabled;
    sendBtn.disabled = disabled;
  }

  /* ======================
     SEND MESSAGE
  ====================== */

  async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;

    // Show user message
    addMessage(text, "user");
    userInput.value = "";

    showTyping(true);
    disableInput(true);

    try {
      const response = await fetch(CHAT_API, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: text
        })
      });

      if (!response.ok) {
        throw new Error("Server error");
      }

      const data = await response.json();

      /*
        Expected backend response (future):
        {
          status: "success",
          reply: "text or HTML",
          intent: "soil | crop | fertilizer | disease"
        }
      */

      const reply =
        data.reply ||
        "I received your question. Backend logic will provide a detailed answer here.";

      addMessage(reply, "assistant");

    } catch (err) {
      // Fallback if backend not ready
      addMessage(
        "I’m currently running in offline mode.<br><br>" +
        "Once the backend is connected, I will answer using soil, crop, fertilizer, and disease data.",
        "assistant"
      );
    } finally {
      showTyping(false);
      disableInput(false);
      userInput.focus();
    }
  }

  /* ======================
     EVENTS
  ====================== */

  sendBtn.addEventListener("click", sendMessage);

  userInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      sendMessage();
    }
  });

});
