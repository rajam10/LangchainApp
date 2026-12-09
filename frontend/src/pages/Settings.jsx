
import { useEffect, useState } from "react";

import {
  Box,
  Paper,
  Typography,
  Stack,
  Chip,
  CircularProgress,
  Alert,
} from "@mui/material";

import CheckCircle from "@mui/icons-material/CheckCircle";
import ErrorOutline from "@mui/icons-material/ErrorOutlineOutlined";
import SettingsIcon from "@mui/icons-material/Settings";

import axios from "axios";


const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  "http://localhost:8000/api/v1";


const BACKEND_URL = API_BASE_URL.replace(
  /\/api\/v1\/?$/,
  ""
);


export default function Settings() {

  const [status, setStatus] = useState("checking");

  const [error, setError] = useState("");


  useEffect(() => {

    axios.get(`${BACKEND_URL}/health`, {
      timeout: 5000,
    })

      .then(() => {
        setStatus("connected");
      })

      .catch(() => {
        setStatus("disconnected");
        setError("Unable to connect to the FastAPI backend.");
      });

  }, []);


  return (

    <Box>

      <Typography
        variant="h4"
        fontWeight={800}
      >
        Settings
      </Typography>

      <Typography
        color="text.secondary"
        sx={{ mt: 1, mb: 3 }}
      >
        Application configuration and backend status.
      </Typography>


      <Paper
        variant="outlined"
        sx={{ p: 3, mb: 3 }}
      >

        <Stack
          direction="row"
          alignItems="center"
          spacing={1}
          sx={{ mb: 3 }}
        >

          <SettingsIcon color="primary" />

          <Typography
            variant="h6"
            fontWeight={700}
          >
            Backend Configuration
          </Typography>

        </Stack>


        <Typography
          variant="body2"
          color="text.secondary"
        >
          API Base URL
        </Typography>

        <Typography
          fontWeight={600}
          sx={{ overflowWrap: "anywhere", mb: 3 }}
        >
          {API_BASE_URL}
        </Typography>


        <Typography
          variant="body2"
          color="text.secondary"
        >
          Connection Status
        </Typography>


        <Box sx={{ mt: 1 }}>

          {status === "checking" && (

            <Chip
              icon={<CircularProgress size={14} />}
              label="Checking connection"
            />

          )}


          {status === "connected" && (

            <Chip
              color="success"
              icon={<CheckCircle />}
              label="Backend connected"
            />

          )}


          {status === "disconnected" && (

            <Chip
              color="error"
              icon={<ErrorOutline />}
              label="Backend disconnected"
            />

          )}

        </Box>


        {error && (

          <Alert
            severity="error"
            sx={{ mt: 2 }}
          >
            {error}
          </Alert>

        )}

      </Paper>


      <Paper
        variant="outlined"
        sx={{ p: 3 }}
      >

        <Typography
          variant="h6"
          fontWeight={700}
          sx={{ mb: 2 }}
        >
          Current Application Stack
        </Typography>

        <Stack spacing={2}>

          <Stack direction="row" justifyContent="space-between">
            <Typography color="text.secondary">Frontend</Typography>
            <Typography fontWeight={600}>React + Vite</Typography>
          </Stack>

          <Stack direction="row" justifyContent="space-between">
            <Typography color="text.secondary">UI Framework</Typography>
            <Typography fontWeight={600}>Material UI</Typography>
          </Stack>

          <Stack direction="row" justifyContent="space-between">
            <Typography color="text.secondary">Backend</Typography>
            <Typography fontWeight={600}>FastAPI</Typography>
          </Stack>

          <Stack direction="row" justifyContent="space-between">
            <Typography color="text.secondary">Chat LLM</Typography>
            <Typography fontWeight={600}>Google Gemini</Typography>
          </Stack>

          <Stack direction="row" justifyContent="space-between">
            <Typography color="text.secondary">Embeddings</Typography>
            <Typography fontWeight={600}>Ollama</Typography>
          </Stack>

          <Stack direction="row" justifyContent="space-between">
            <Typography color="text.secondary">Vector Database</Typography>
            <Typography fontWeight={600}>ChromaDB</Typography>
          </Stack>

          <Stack direction="row" justifyContent="space-between">
            <Typography color="text.secondary">Main Database</Typography>
            <Typography fontWeight={600}>MySQL – planned</Typography>
          </Stack>

        </Stack>

      </Paper>

    </Box>

  );

}
