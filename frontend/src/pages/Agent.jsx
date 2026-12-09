
import { useState } from "react";

import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Paper,
  Stack,
  TextField,
  Typography,
} from "@mui/material";

import { runAgent } from "../api/knowledgeApi";
import { streamAgent } from "../api/knowledgeApi";

export default function Agent() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Hello! I'm Knowly AI Agent. I can search your documents, perform calculations, and manage tasks. How can I help you?",
    },
  ]);

  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [conversationId] = useState(
  () => crypto.randomUUID()
);

//   const handleSubmit = async (event) => {
//     event.preventDefault();

//     const message = input.trim();

//     if (!message || loading) return;

//     setError("");
//     setInput("");

//     setMessages((previous) => [
//       ...previous,
//       {
//         role: "user",
//         content: message,
//       },
//     ]);

//     setLoading(true);

//     try {
//       const result = await runAgent(message);

//       setMessages((previous) => [
//         ...previous,
//         {
//           role: "assistant",
//           content: result.answer,
//           intent: result.intent,
//           requiresTool: result.requires_tool,
//           toolsUsed: result.tools_used || [],
//         },
//       ]);
//     } catch (err) {
//       console.error("Agent request failed:", err);

//       setError(
//         err.response?.data?.detail ||
//           "Unable to get a response from the AI Agent. Please try again."
//       );
//     } finally {
//       setLoading(false);
//     }
//   };


const handleSubmit = async (event) => {
  event.preventDefault();

  const message = input.trim();

  if (!message || loading) return;

  setError("");
  setInput("");

  const assistantMessage = {
    role: "assistant",
    content: "",
    streaming: true,
  };

  setMessages((previous) => [
    ...previous,
    {
      role: "user",
      content: message,
    },
    assistantMessage,
  ]);

  setLoading(true);

  try {
    await streamAgent(message, conversationId, (chunk) => {
      setMessages((previous) => {
        const updated = [...previous];
        const lastIndex = updated.length - 1;

        updated[lastIndex] = {
          ...updated[lastIndex],
          content: updated[lastIndex].content + chunk,
        };

        return updated;
      });
    });

    setMessages((previous) => {
      const updated = [...previous];
      const lastIndex = updated.length - 1;

      updated[lastIndex] = {
        ...updated[lastIndex],
        streaming: false,
      };

      return updated;
    });
  } catch (err) {
    console.error("Agent streaming failed:", err);

    setError(
      "Unable to get a response from the AI Agent. Please try again."
    );

    setMessages((previous) =>
      previous.filter((item) => !item.streaming)
    );
  } finally {
    setLoading(false);
  }
};


  return (
    <Box sx={{ maxWidth: 1000, mx: "auto", p: 3 }}>
      <Typography variant="h4" fontWeight="bold" gutterBottom>
        AI Agent
      </Typography>

      <Typography color="text.secondary" sx={{ mb: 3 }}>
        Your intelligent assistant for knowledge search,
        calculations, and task management.
      </Typography>

      <Paper
        variant="outlined"
        sx={{
          height: "65vh",
          minHeight: 400,
          display: "flex",
          flexDirection: "column",
          p: 2,
        }}
      >
        {/* Conversation messages */}
        <Box sx={{ flex: 1, overflowY: "auto", p: 1 }}>
          <Stack spacing={2}>
            {messages.map((message, index) => (
              <Box
                key={index}
                sx={{
                  display: "flex",
                  justifyContent:
                    message.role === "user"
                      ? "flex-end"
                      : "flex-start",
                }}
              >
                <Box sx={{ maxWidth: "80%" }}>
                  <Paper
                    elevation={0}
                    sx={{
                      p: 2,
                      borderRadius: 2,
                      bgcolor:
                        message.role === "user"
                          ? "primary.main"
                          : "action.hover",
                      color:
                        message.role === "user"
                          ? "primary.contrastText"
                          : "text.primary",
                    }}
                  >
                    <Typography
                      variant="body1"
                      sx={{ whiteSpace: "pre-wrap" }}
                    >
                      {message.content}
                    </Typography>
                  </Paper>

                  {/* Structured response information */}
                  {message.role === "assistant" &&
                    message.intent && (
                      <Stack
                        direction="row"
                        spacing={1}
                        flexWrap="wrap"
                        sx={{ mt: 1, gap: 1 }}
                      >
                        <Chip
                          size="small"
                          label={message.intent.replaceAll("_", " ")}
                        />

                        {message.toolsUsed?.map((tool) => (
                          <Chip
                            key={tool}
                            size="small"
                            color="success"
                            variant="outlined"
                            label={`Tool: ${tool}`}
                          />
                        ))}
                      </Stack>
                    )}
                </Box>
              </Box>
            ))}

            {loading && (
              <Stack direction="row" spacing={1} alignItems="center">
                <CircularProgress size={18} />
                <Typography color="text.secondary">
                  Knowly AI is thinking...
                </Typography>
              </Stack>
            )}
          </Stack>
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {/* Message input */}
        <Box
          component="form"
          onSubmit={handleSubmit}
          sx={{ display: "flex", gap: 1, pt: 2 }}
        >
          <TextField
            fullWidth
            size="small"
            placeholder="Ask Knowly AI anything..."
            value={input}
            onChange={(event) => setInput(event.target.value)}
            disabled={loading}
          />

          <Button
            type="submit"
            variant="contained"
            disabled={loading || !input.trim()}
          >
            Send
          </Button>
        </Box>
      </Paper>
    </Box>
  );
}
