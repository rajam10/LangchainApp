
import { useEffect, useState } from "react";

import {
  Box,
  Paper,
  Typography,
  Button,
  Stack,
  CircularProgress,
  Alert,
} from "@mui/material";

import {
  Description,
  DataObject,
  CloudUpload,
  Chat,
  ArrowForward,
} from "@mui/icons-material";

import { useNavigate } from "react-router";

import { getDocuments } from "../api/knowledgeApi";


function StatCard({
  title,
  value,
  icon,
  description,
}) {

  return (

    <Paper
      variant="outlined"
      sx={{
        p: 3,
        height: "100%",
      }}
    >

      <Stack
        direction="row"
        justifyContent="space-between"
        alignItems="center"
      >

        <Typography
          color="text.secondary"
          variant="body2"
        >
          {title}
        </Typography>

        {icon}

      </Stack>

      <Typography
        variant="h4"
        fontWeight={800}
        sx={{ mt: 2 }}
      >
        {value}
      </Typography>

      <Typography
        variant="caption"
        color="text.secondary"
      >
        {description}
      </Typography>

    </Paper>

  );

}


export default function Dashboard() {

  const navigate = useNavigate();

  const [data, setData] = useState(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");


  useEffect(() => {

    getDocuments()

      .then((response) => {
        setData(response.data);
      })

      .catch((error) => {
        setError(
          error.response?.data?.detail ||
          "Unable to load dashboard data."
        );
      })

      .finally(() => {
        setLoading(false);
      });

  }, []);


  if (loading) {

    return (
      <Box
        display="flex"
        justifyContent="center"
        p={5}
      >
        <CircularProgress />
      </Box>
    );

  }


  return (

    <Box>

      <Box sx={{ mb: 4 }}>

        <Typography
          variant="h4"
          fontWeight={800}
        >
          Welcome to Knowly AI
        </Typography>

        <Typography
          color="text.secondary"
          sx={{ mt: 1 }}
        >
          Your personal AI-powered knowledge workspace.
        </Typography>

      </Box>


      {error && (

        <Alert
          severity="warning"
          sx={{ mb: 3 }}
        >
          {error}
        </Alert>

      )}


      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: {
            xs: "1fr",
            sm: "repeat(2, 1fr)",
          },
          gap: 2,
          mb: 4,
        }}
      >

        <StatCard
          title="Indexed Documents"
          value={data?.total_documents ?? "—"}
          icon={<Description color="primary" />}
          description="Documents in your knowledge base"
        />

        <StatCard
          title="Total Chunks"
          value={data?.total_chunks ?? "—"}
          icon={<DataObject color="primary" />}
          description="Text chunks stored in ChromaDB"
        />

      </Box>


      <Typography
        variant="h6"
        fontWeight={700}
        sx={{ mb: 2 }}
      >
        Quick Actions
      </Typography>


      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: {
            xs: "1fr",
            md: "repeat(2, 1fr)",
          },
          gap: 2,
        }}
      >

        <Paper
          variant="outlined"
          sx={{ p: 3 }}
        >

          <CloudUpload
            color="primary"
            fontSize="large"
          />

          <Typography
            variant="h6"
            fontWeight={700}
            sx={{ mt: 2 }}
          >
            Upload Documents
          </Typography>

          <Typography
            color="text.secondary"
            variant="body2"
            sx={{ my: 2 }}
          >
            Add PDF, DOCX or TXT files to your knowledge base.
          </Typography>

          <Button
            variant="contained"
            endIcon={<ArrowForward />}
            onClick={() => navigate("/knowledge")}
          >
            Open Knowledge Base
          </Button>

        </Paper>


        <Paper
          variant="outlined"
          sx={{ p: 3 }}
        >

          <Chat
            color="primary"
            fontSize="large"
          />

          <Typography
            variant="h6"
            fontWeight={700}
            sx={{ mt: 2 }}
          >
            Ask Your Documents
          </Typography>

          <Typography
            color="text.secondary"
            variant="body2"
            sx={{ my: 2 }}
          >
            Ask questions and receive answers based on your uploaded files.
          </Typography>

          <Button
            variant="contained"
            endIcon={<ArrowForward />}
            onClick={() => navigate("/chat")}
          >
            Start Chatting
          </Button>

        </Paper>

      </Box>


      <Typography
        variant="h6"
        fontWeight={700}
        sx={{ mt: 4, mb: 2 }}
      >
        Recent Documents
      </Typography>


      <Paper
        variant="outlined"
        sx={{ p: 2 }}
      >

        {data?.documents?.length > 0 ? (

          <Stack spacing={2}>

            {data.documents.slice(0, 5).map((document) => (

              <Stack
                key={document.document_id}
                direction="row"
                alignItems="center"
                spacing={2}
              >

                <Description color="primary" />

                <Box sx={{ flexGrow: 1, minWidth: 0 }}>

                  <Typography
                    fontWeight={600}
                    noWrap
                  >
                    {document.filename}
                  </Typography>

                  <Typography
                    variant="caption"
                    color="text.secondary"
                  >
                    {document.total_chunks} chunks
                  </Typography>

                </Box>

              </Stack>

            ))}

          </Stack>

        ) : (

          <Typography color="text.secondary">
            No documents uploaded yet.
          </Typography>

        )}

      </Paper>

    </Box>

  );

}
