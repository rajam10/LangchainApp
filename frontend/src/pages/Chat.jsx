
import { useEffect, useRef, useState } from "react";

import {
  Box,
  Paper,
  Typography,
  TextField,
  Button,
  Stack,
  CircularProgress,
  Alert,
  Chip,
  Divider,
} from "@mui/material";

import {
  Send,
  Psychology,
  Person,
  Description,
} from "@mui/icons-material";

import { askQuestion } from "../api/knowledgeApi";


export default function Chat() {

  const [question, setQuestion] = useState("");

  const [messages, setMessages] = useState([]);

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");

  const bottomRef = useRef(null);


  useEffect(() => {

    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });

  }, [messages, loading]);


  const handleSend = async () => {

    const trimmedQuestion = question.trim();

    if (!trimmedQuestion || loading) return;


    setError("");

    setQuestion("");

    setMessages((previous) => [

      ...previous,

      {
        role: "user",
        content: trimmedQuestion,
      },

    ]);


    setLoading(true);


    try {

      const response = await askQuestion(
        trimmedQuestion
      );

      const result = response.data;


      setMessages((previous) => [

        ...previous,

        {
          role: "assistant",
          content: result.answer,
          sources: result.sources || [],
          model: result.model,
        },

      ]);

    } catch (error) {

      setError(
        error.response?.data?.detail ||
        "Unable to get a response from Knowly AI."
      );

    } finally {

      setLoading(false);

    }

  };


  const handleKeyDown = (event) => {

    if (
      event.key === "Enter" &&
      !event.shiftKey
    ) {

      event.preventDefault();

      handleSend();

    }

  };


  return (

    <Box
      sx={{
        height: {
          xs: "calc(100vh - 110px)",
          md: "calc(100vh - 112px)",
        },
        display: "flex",
        flexDirection: "column",
      }}
    >

      <Box sx={{ mb: 2 }}>

        <Typography
          variant="h4"
          fontWeight={800}
        >
          AI Chat
        </Typography>

        <Typography
          color="text.secondary"
          sx={{ mt: 1 }}
        >
          Ask questions about your uploaded documents.
        </Typography>

      </Box>


      {error && (

        <Alert
          severity="error"
          onClose={() => setError("")}
          sx={{ mb: 2 }}
        >
          {error}
        </Alert>

      )}


      <Paper
        variant="outlined"
        sx={{
          flexGrow: 1,
          minHeight: 0,
          overflowY: "auto",
          p: {
            xs: 2,
            md: 3,
          },
          mb: 2,
        }}
      >

        {messages.length === 0 ? (

          <Box
            sx={{
              height: "100%",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              textAlign: "center",
            }}
          >

            <Psychology
              color="primary"
              sx={{ fontSize: 65 }}
            />

            <Typography
              variant="h5"
              fontWeight={700}
              sx={{ mt: 2 }}
            >
              Ask Knowly AI
            </Typography>

            <Typography
              color="text.secondary"
              sx={{ mt: 1, maxWidth: 420 }}
            >
              Ask questions about your knowledge base.
              Knowly AI will search your documents and provide answers with sources.
            </Typography>

            <Stack
              direction="row"
              flexWrap="wrap"
              justifyContent="center"
              gap={1}
              sx={{ mt: 3 }}
            >

              {[
                "Explain RAG",
                "What is React?",
                "Summarize my documents",
              ].map((suggestion) => (

                <Chip

                  key={suggestion}

                  label={suggestion}

                  clickable

                  onClick={() => setQuestion(suggestion)}

                />

              ))}

            </Stack>

          </Box>

        ) : (

          <Stack spacing={3}>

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

                <Box
                  sx={{
                    maxWidth: {
                      xs: "95%",
                      md: "85%",
                    },
                  }}
                >

                  <Stack
                    direction="row"
                    spacing={1}
                    alignItems="center"
                    sx={{ mb: 1 }}
                  >

                    {message.role === "assistant" ? (

                      <Psychology
                        color="primary"
                        fontSize="small"
                      />

                    ) : (

                      <Person
                        color="action"
                        fontSize="small"
                      />

                    )}

                    <Typography
                      variant="caption"
                      fontWeight={700}
                    >
                      {message.role === "assistant"
                        ? "Knowly AI"
                        : "You"}
                    </Typography>

                  </Stack>


                  <Paper
                    elevation={0}
                    sx={{
                      p: 2,
                      bgcolor:
                        message.role === "user"
                          ? "primary.main"
                          : "grey.100",
                      color:
                        message.role === "user"
                          ? "white"
                          : "text.primary",
                      borderRadius: 3,
                    }}
                  >

                    <Typography
                      variant="body1"
                      sx={{
                        whiteSpace: "pre-wrap",
                        overflowWrap: "anywhere",
                      }}
                    >
                      {message.content}
                    </Typography>

                  </Paper>


                  {message.role === "assistant" &&
                    message.sources?.length > 0 && (

                    <Paper
                      variant="outlined"
                      sx={{
                        mt: 1.5,
                        p: 2,
                        borderRadius: 2,
                      }}
                    >

                      <Typography
                        variant="subtitle2"
                        fontWeight={700}
                        sx={{ mb: 1.5 }}
                      >
                        Sources used
                      </Typography>

                      <Stack spacing={1.5}>

                        {message.sources.map(
                          (source, sourceIndex) => (

                          <Box key={sourceIndex}>

                            <Stack
                              direction="row"
                              spacing={1}
                              alignItems="center"
                            >

                              <Description
                                color="primary"
                                fontSize="small"
                              />

                              <Typography
                                variant="body2"
                                fontWeight={600}
                              >
                                {source.filename}
                              </Typography>

                              {source.page != null && (

                                <Chip
                                  size="small"
                                  label={`Page ${source.page}`}
                                />

                              )}

                            </Stack>

                            {source.excerpt && (

                              <Typography
                                variant="caption"
                                color="text.secondary"
                                sx={{
                                  display: "block",
                                  mt: 0.5,
                                }}
                              >
                                {source.excerpt}
                              </Typography>

                            )}

                          </Box>

                        ))}

                      </Stack>

                    </Paper>

                  )}

                </Box>

              </Box>

            ))}


            {loading && (

              <Stack
                direction="row"
                spacing={1.5}
                alignItems="center"
              >

                <CircularProgress size={20} />

                <Typography
                  variant="body2"
                  color="text.secondary"
                >
                  Knowly AI is searching your documents...
                </Typography>

              </Stack>

            )}

            <div ref={bottomRef} />

          </Stack>

        )}

      </Paper>


      <Paper
        variant="outlined"
        sx={{ p: 1.5 }}
      >

        <Stack
          direction="row"
          alignItems="flex-end"
          spacing={1}
        >

          <TextField

            fullWidth

            multiline

            maxRows={4}

            placeholder="Ask something about your documents..."

            value={question}

            onChange={(event) =>
              setQuestion(event.target.value)
            }

            onKeyDown={handleKeyDown}

            disabled={loading}

          />

          <Button

            variant="contained"

            onClick={handleSend}

            disabled={
              loading ||
              !question.trim()
            }

            sx={{
              minWidth: 50,
              height: 48,
            }}

          >

            <Send />

          </Button>

        </Stack>

        <Typography
          variant="caption"
          color="text.secondary"
          sx={{ display: "block", mt: 1, ml: 1 }}
        >
          Enter to send · Shift + Enter for a new line
        </Typography>

      </Paper>

    </Box>

  );

}
