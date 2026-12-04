const form = document.getElementById("chatForm");
const input = document.getElementById("messageInput");
const chatArea = document.getElementById("chatArea");
const sendButton = document.getElementById("sendButton");

function addMessage(text, sender) {
  const row = document.createElement("div");
  row.className = `message ${sender}`;
  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = sender === "user" ? "You" : "AI";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text; // textContent prevents user/AI text being interpreted as HTML.
  row.append(sender === "user" ? bubble : avatar);
  row.append(sender === "user" ? avatar : bubble);
  chatArea.appendChild(row);
  chatArea.scrollTop = chatArea.scrollHeight;
  return bubble;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;

  addMessage(message, "user");
  input.value = "";
  input.focus();
  sendButton.disabled = true;
  sendButton.textContent = "Thinking...";
  const pending = addMessage("Please wait while I find the relevant information...", "assistant");

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message })
    });
    const data = await response.json();
    pending.textContent = response.ok ? data.answer : (data.error || "Something went wrong.");
  } catch (error) {
    pending.textContent = "Unable to connect to the server. Please try again.";
  } finally {
    sendButton.disabled = false;
    sendButton.innerHTML = 'Send <span>➤</span>';
    chatArea.scrollTop = chatArea.scrollHeight;
  }
});
