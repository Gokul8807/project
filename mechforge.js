function toggleChat() {
  const chat = document.getElementById("chatBody");
  chat.style.display = chat.style.display === "block" ? "none" : "block";
}

function handleKey(e) {
  if (e.key === "Enter") sendMessage();
}

function sendMessage() {
  const input = document.getElementById("userInput");
  const message = input.value.trim();
  if (message === "") return;

  const messages = document.getElementById("messages");

  // Create and show user message
  const userMsg = document.createElement("div");
  userMsg.className = "user-msg";
  userMsg.textContent = message;
  messages.appendChild(userMsg);

  // Dummy bot reply
  const botMsg = document.createElement("div");
  botMsg.className = "bot-msg";
  botMsg.textContent = "Thanks for your message! We'll get back to you shortly.";
  messages.appendChild(botMsg);

  input.value = "";
  messages.scrollTop = messages.scrollHeight;
}
