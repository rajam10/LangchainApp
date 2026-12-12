
import { useEffect, useRef, useState } from "react";

import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Divider,
  IconButton,
  List,
  ListItemButton,
  ListItemText,
  Paper,
  Stack,
  TextField,
  Tooltip,
  Typography,
} from "@mui/material";

import DeleteOutlineIcon from "@mui/icons-material/DeleteOutlined";

import {
  createConversation,
  getConversations,
  getConversation,
  deleteConversation,
  streamAgent,
} from "../api/knowledgeApi";

const WELCOME_MESSAGE = {
  role: "assistant",
  content:
    "Hello! I'm Knowly AI Agent. I can search your documents, perform calculations, and manage tasks. How can I help you?",
};

export default function Agent() {
  const [messages, setMessages] = useState([WELCOME_MESSAGE]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [conversations, setConversations] = useState([]);
  const [conversationId, setConversationId] = useState(null);
  const [loadingConversations, setLoadingConversations] = useState(true);

  const initialized = useRef(false);

  // Load conversations from MySQL when the page opens.
  useEffect(() => {
    if (initialized.current) return;

    initialized.current = true;

    const initializeConversations = async () => {
      try {
        setLoadingConversations(true);

        const result = await getConversations();

        // Supports either a direct array or an object containing conversations.
        const conversationList = Array.isArray(result)
          ? result
          : result.conversations || [];

        setConversations(conversationList);

        const savedId = localStorage.getItem("knowly_active_conversation");

        const savedConversation = conversationList.find(
          (item) => item.id === savedId
        );

        const selectedConversation =
          savedConversation || conversationList[0];

        if (selectedConversation) {
          await selectConversation(selectedConversation.id);
        } else {
          await startNewConversation();
        }
      } catch (err) {
        console.error("Failed to load conversations:", err);
        setError("Unable to load conversations. Please refresh the page.");
      } finally {
        setLoadingConversations(false);
      }
    };

    initializeConversations();
  }, []);

  // Fetch a conversation and restore its messages.
  const selectConversation = async (id) => {
    try {
      setError("");

      const result = await getConversation(id);

      const conversation = result.conversation || result;

      setConversationId(conversation.id);
      localStorage.setItem("knowly_active_conversation", conversation.id);

      const savedMessages = (conversation.messages || []).map((item) => ({
        role: item.role,
        content: item.content,
      }));

      setMessages(
        savedMessages.length > 0 ? savedMessages : [WELCOME_MESSAGE]
      );
    } catch (err) {
      console.error("Failed to open conversation:", err);
      setError("Unable to open this conversation.");
    }
  };

  // Create a new conversation in MySQL.
  const startNewConversation = async () => {
    try {
      setError("");

      const result = await createConversation("New conversation");
      const newConversation = result.conversation || result;

      setConversationId(newConversation.id);
      localStorage.setItem(
        "knowly_active_conversation",
        newConversation.id
      );

      setMessages([WELCOME_MESSAGE]);

      setConversations((previous) => [
        newConversation,
        ...previous,
      ]);
    } catch (err) {
      console.error("Failed to create conversation:", err);
      setError("Unable to create a new conversation.");
    }
  };

  // Send a message and stream the response.
  const handleSubmit = async (event) => {
    event.preventDefault();

    const message = input.trim();

    if (!message || loading) return;

    setError("");

    let activeId = conversationId;

    try {
      // Create a conversation if one does not exist.
      if (!activeId) {
        const result = await createConversation();
        const newConversation = result.conversation || result;

        activeId = newConversation.id;

        setConversationId(activeId);
        localStorage.setItem("knowly_active_conversation", activeId);

        setConversations((previous) => [
          newConversation,
          ...previous,
        ]);
      }

      setInput("");

      const assistantMessage = {
        role: "assistant",
        content: "",
        streaming: true,
      };

      setMessages((previous) => [
        ...previous,
        { role: "user", content: message },
        assistantMessage,
      ]);

      setLoading(true);

      await streamAgent(message, activeId, (chunk) => {
        setMessages((previous) => {
          const updated = [...previous];
          const streamingIndex = updated.findIndex(
            (item) => item.streaming
          );

          if (streamingIndex !== -1) {
            updated[streamingIndex] = {
              ...updated[streamingIndex],
              content: updated[streamingIndex].content + chunk,
            };
          }

          return updated;
        });
      });

      setMessages((previous) =>
        previous.map((item) =>
          item.streaming ? { ...item, streaming: false } : item
        )
      );

      // Refresh the conversation list so it reflects the latest activity.
      const result = await getConversations();

      setConversations(
        Array.isArray(result) ? result : result.conversations || []
      );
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

    const handleDeleteConversation = async (id) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this conversation?"
    );

    if (!confirmed) return;

    try {
      await deleteConversation(id);

      const remainingConversations = conversations.filter(
        (conversation) => conversation.id !== id
      );

      setConversations(remainingConversations);

      if (conversationId === id) {
        if (remainingConversations.length > 0) {
          await selectConversation(remainingConversations[0].id);
        } else {
          await startNewConversation();
        }
      }
    } catch (err) {
      console.error("Failed to delete conversation:", err);
      setError("Unable to delete this conversation.");
    }
  };

  return (
    <Box sx={{ maxWidth: 1400, mx: "auto", p: 3 }}>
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
          display: "flex",
          height: "70vh",
          minHeight: 500,
          overflow: "hidden",
        }}
      >
        {/* Conversation sidebar */}
        <Box
          sx={{
            width: 260,
            minWidth: 220,
            borderRight: 1,
            borderColor: "divider",
            display: "flex",
            flexDirection: "column",
          }}
        >
          <Box sx={{ p: 2 }}>
            <Button
              fullWidth
              variant="contained"
              onClick={startNewConversation}
              disabled={loading || loadingConversations}
            >
              + New conversation
            </Button>
          </Box>

          <Divider />

          <Typography
            variant="subtitle2"
            color="text.secondary"
            sx={{ px: 2, py: 1 }}
          >
            Recent conversations
          </Typography>

          <List sx={{ flex: 1, overflowY: "auto", p: 1 }}>
            {conversations.map((conversation) => (
              <Box
                key={conversation.id}
                sx={{
                  display: "flex",
                  alignItems: "center",
                  borderRadius: 1,
                  mb: 0.5,
                  bgcolor:
                    conversation.id === conversationId
                      ? "action.selected"
                      : "transparent",
                }}
              >
                <ListItemButton
                  selected={conversation.id === conversationId}
                  disabled={loading}
                  onClick={() => selectConversation(conversation.id)}
                  sx={{
                    flex: 1,
                    minWidth: 0,
                    borderRadius: 1,
                  }}
                >
                  <ListItemText
                    primary={conversation.title || "New conversation"}
                    primaryTypographyProps={{
                      noWrap: true,
                      fontSize: 14,
                    }}
                  />
                </ListItemButton>

                <Tooltip title="Delete conversation">
                  <span>
                    <IconButton
                      size="small"
                      color="error"
                      disabled={loading}
                      onClick={() =>
                        handleDeleteConversation(conversation.id)
                      }
                      sx={{ mr: 0.5 }}
                    >
                      <DeleteOutlineIcon fontSize="small" />
                    </IconButton>
                  </span>
                </Tooltip>
              </Box>
            ))}

            {!loadingConversations && conversations.length === 0 && (
              <Typography
                variant="body2"
                color="text.secondary"
                sx={{ p: 2 }}
              >
                No conversations yet.
              </Typography>
            )}
          </List>
        </Box>

        {/* Chat area */}
        <Box
          sx={{
            flex: 1,
            minWidth: 0,
            display: "flex",
            flexDirection: "column",
            p: 2,
          }}
        >
          {loadingConversations ? (
            <Stack
              alignItems="center"
              justifyContent="center"
              sx={{ flex: 1 }}
            >
              <CircularProgress />
              <Typography color="text.secondary" sx={{ mt: 2 }}>
                Loading conversations...
              </Typography>
            </Stack>
          ) : (
            <>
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

                          {message.streaming && (
                            <CircularProgress
                              size={14}
                              sx={{ mt: 1 }}
                            />
                          )}
                        </Paper>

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
                </Stack>
              </Box>

              {error && (
                <Alert severity="error" sx={{ mb: 2 }}>
                  {error}
                </Alert>
              )}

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
            </>
          )}
        </Box>
      </Paper>
    </Box>
  );
}
