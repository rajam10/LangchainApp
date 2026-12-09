
import { useEffect, useRef, useState } from "react";

import {
  Box,
  Paper,
  Typography,
  Button,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  LinearProgress,
  Alert,
  CircularProgress,
  Chip,
} from "@mui/material";

import {
  CloudUpload,
  Description,
  Refresh,
} from "@mui/icons-material";

import {
  getDocuments,
  uploadDocument,
} from "../api/knowledgeApi";


const MAX_FILE_SIZE = 20 * 1024 * 1024;

const ALLOWED_TYPES = [
  ".pdf",
  ".docx",
  ".txt",
];


export default function KnowledgeBase() {

  const fileInputRef = useRef(null);

  const [documents, setDocuments] = useState([]);

  const [loading, setLoading] = useState(true);

  const [uploading, setUploading] = useState(false);

  const [progress, setProgress] = useState(0);

  const [message, setMessage] = useState("");

  const [error, setError] = useState("");


  const loadDocuments = async () => {

    try {

      setLoading(true);

      const response = await getDocuments();

      setDocuments(
        response.data.documents || []
      );

    } catch (error) {

      setError(
        error.response?.data?.detail ||
        "Unable to load documents."
      );

    } finally {

      setLoading(false);

    }

  };


  useEffect(() => {

    loadDocuments();

  }, []);


  const handleFileChange = async (event) => {

    const file = event.target.files?.[0];

    // Allow selecting the same file again
    event.target.value = "";

    if (!file) return;

    setError("");
    setMessage("");
    setProgress(0);


    const extension = file.name
      .slice(file.name.lastIndexOf("."))
      .toLowerCase();


    if (!ALLOWED_TYPES.includes(extension)) {

      setError(
        "Only PDF, DOCX and TXT files are supported."
      );

      return;

    }


    if (file.size === 0) {

      setError("The selected file is empty.");

      return;

    }


    if (file.size > MAX_FILE_SIZE) {

      setError("File size cannot exceed 20 MB.");

      return;

    }


    try {

      setUploading(true);

      await uploadDocument(
        file,
        setProgress
      );

      setMessage(
        `${file.name} uploaded and indexed successfully.`
      );

      await loadDocuments();

    } catch (error) {

      setError(
        error.response?.data?.detail ||
        "Document upload failed."
      );

    } finally {

      setUploading(false);

    }

  };


  return (

    <Box>

      <Box sx={{ mb: 3 }}>

        <Typography
          variant="h4"
          fontWeight={800}
        >
          Knowledge Base
        </Typography>

        <Typography
          color="text.secondary"
          sx={{ mt: 1 }}
        >
          Upload and manage the documents your AI assistant can search.
        </Typography>

      </Box>


      {message && (
        <Alert
          severity="success"
          onClose={() => setMessage("")}
          sx={{ mb: 2 }}
        >
          {message}
        </Alert>
      )}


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
          p: {
            xs: 3,
            md: 5,
          },
          textAlign: "center",
          mb: 4,
          borderStyle: "dashed",
        }}
      >

        <CloudUpload
          color="primary"
          sx={{ fontSize: 55 }}
        />

        <Typography
          variant="h6"
          fontWeight={700}
          sx={{ mt: 2 }}
        >
          Upload your documents
        </Typography>

        <Typography
          color="text.secondary"
          sx={{ my: 1 }}
        >
          Supported formats: PDF, DOCX and TXT
        </Typography>

        <Typography
          variant="caption"
          color="text.secondary"
        >
          Maximum file size: 20 MB
        </Typography>


        <Box sx={{ mt: 3 }}>

          <input

            ref={fileInputRef}

            type="file"

            hidden

            accept=".pdf,.docx,.txt"

            onChange={handleFileChange}

          />

          <Button

            variant="contained"

            startIcon={<CloudUpload />}

            disabled={uploading}

            onClick={() =>
              fileInputRef.current?.click()
            }

          >
            Select Document

          </Button>

        </Box>


        {uploading && (

          <Box sx={{ mt: 3, maxWidth: 400, mx: "auto" }}>

            <Typography
              variant="body2"
              sx={{ mb: 1 }}
            >
              Uploading: {progress}%
            </Typography>

            <LinearProgress
              variant="determinate"
              value={progress}
            />

            <Typography
              variant="caption"
              color="text.secondary"
              sx={{ display: "block", mt: 1 }}
            >
              The backend will extract, chunk and index your document after upload.
            </Typography>

          </Box>

        )}

      </Paper>


      <Stack
        direction="row"
        justifyContent="space-between"
        alignItems="center"
        sx={{ mb: 2 }}
      >

        <Typography
          variant="h6"
          fontWeight={700}
        >
          Uploaded Documents
        </Typography>

        <Button
          startIcon={<Refresh />}
          onClick={loadDocuments}
          disabled={loading || uploading}
        >
          Refresh
        </Button>

      </Stack>


      <Paper
        variant="outlined"
        sx={{ overflow: "hidden" }}
      >

        {loading ? (

          <Box
            display="flex"
            justifyContent="center"
            p={4}
          >
            <CircularProgress />
          </Box>

        ) : documents.length === 0 ? (

          <Box sx={{ p: 4, textAlign: "center" }}>

            <Description
              color="disabled"
              sx={{ fontSize: 45 }}
            />

            <Typography sx={{ mt: 1 }}>
              No documents found.
            </Typography>

            <Typography
              variant="body2"
              color="text.secondary"
            >
              Upload your first document to get started.
            </Typography>

          </Box>

        ) : (

          <Box sx={{ overflowX: "auto" }}>

            <Table>

              <TableHead>

                <TableRow>

                  <TableCell>
                    Document
                  </TableCell>

                  <TableCell>
                    Type
                  </TableCell>

                  <TableCell align="right">
                    Chunks
                  </TableCell>

                </TableRow>

              </TableHead>


              <TableBody>

                {documents.map((document) => (

                  <TableRow key={document.document_id}>

                    <TableCell>

                      <Stack
                        direction="row"
                        alignItems="center"
                        spacing={1.5}
                      >

                        <Description color="primary" />

                        <Typography fontWeight={600}>
                          {document.filename}
                        </Typography>

                      </Stack>

                    </TableCell>


                    <TableCell>

                      <Chip
                        size="small"
                        label={
                          document.filename
                            .split(".")
                            .pop()
                            .toUpperCase()
                        }
                      />

                    </TableCell>


                    <TableCell align="right">
                      {document.total_chunks}
                    </TableCell>

                  </TableRow>

                ))}

              </TableBody>

            </Table>

          </Box>

        )}

      </Paper>

    </Box>

  );

}
