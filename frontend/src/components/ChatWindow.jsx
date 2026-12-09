import { useState } from "react";
import { sendMessage } from "../services/api";

function ChatWindow() {

  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);

  const handleSend = async () => {

    if (!message.trim()) return;

    const userMessage = message;

    setMessages(prev => [
      ...prev,
      { role: "user", content: userMessage }
    ]);

    setMessage("");

    try {
      const response = await sendMessage({
        conversation_id: "conversation-1",
        message: userMessage
      });

      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          content: response.data.response.answer
        }
      ]);

    } catch (error) {
      console.error(error);
    }
  };

  return (
    <div>
      <div>
        {messages.map((msg, index) => (
          <div key={index}>
            <strong>{msg.role}</strong>
            <p>{msg.content}</p>
          </div>
        ))}
      </div>

      <input
        value={message}
        onChange={e => setMessage(e.target.value)}
        placeholder="Ask Knowly AI..."
      />

      <button onClick={handleSend}>
        Send
      </button>
    </div>
  );
}

export default ChatWindow;