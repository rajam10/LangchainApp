
import { useCallback, useEffect, useState } from "react";

import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Stack,
  Typography,
} from "@mui/material";

import {
  getPendingApprovals,
  approveRequest,
  rejectRequest,
} from "../api/knowledgeApi";


export default function Approvals() {
  const [approvals, setApprovals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionId, setActionId] = useState(null);
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");

  const loadApprovals = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const result = await getPendingApprovals();
      setApprovals(result.approvals || []);
    } catch (err) {
      console.error("Failed to load approvals:", err);

      setError(
        err.response?.data?.detail ||
          "Unable to load pending approvals."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadApprovals();
  }, [loadApprovals]);

  const handleDecision = async (approvalId, decision) => {
    if (actionId) return;

    setActionId(approvalId);
    setError("");
    setFeedback("");

    try {
      if (decision === "approve") {
        await approveRequest(approvalId);
        setFeedback("Approval successful. The action was executed.");
      } else {
        await rejectRequest(approvalId);
        setFeedback("Request rejected. No action was executed.");
      }

      setApprovals((previous) =>
        previous.filter(
          (item) => item.approval_id !== approvalId
        )
      );
    } catch (err) {
      console.error("Approval action failed:", err);

      setError(
        err.response?.data?.detail ||
          "Unable to process this approval request."
      );

      // Refresh in case the server completed the action
      // but the response was interrupted.
      await loadApprovals();
    } finally {
      setActionId(null);
    }
  };

  return (
    <Box sx={{ maxWidth: 1000, mx: "auto", p: 3 }}>
      <Typography variant="h4" fontWeight="bold" gutterBottom>
        Approval Center
      </Typography>

      <Typography color="text.secondary" sx={{ mb: 3 }}>
        Review and manage actions that require your approval.
      </Typography>

      <Stack
        direction="row"
        justifyContent="space-between"
        alignItems="center"
        sx={{ mb: 3 }}
      >
        <Chip
          color={approvals.length > 0 ? "warning" : "success"}
          label={`${approvals.length} pending`}
        />

        <Button
          variant="outlined"
          onClick={loadApprovals}
          disabled={loading || Boolean(actionId)}
        >
          Refresh
        </Button>
      </Stack>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      {feedback && (
        <Alert severity="success" sx={{ mb: 2 }}>
          {feedback}
        </Alert>
      )}

      {loading ? (
        <Box sx={{ display: "flex", justifyContent: "center", p: 5 }}>
          <CircularProgress />
        </Box>
      ) : approvals.length === 0 ? (
        <Card variant="outlined">
          <CardContent sx={{ textAlign: "center", py: 5 }}>
            <Typography variant="h6">
              No pending approvals
            </Typography>

            <Typography color="text.secondary">
              You're all caught up. New approval requests will appear here.
            </Typography>
          </CardContent>
        </Card>
      ) : (
        <Stack spacing={2}>
          {approvals.map((approval) => (
            <Card key={approval.approval_id} variant="outlined">
              <CardContent>
                <Stack
                  direction={{ xs: "column", sm: "row" }}
                  justifyContent="space-between"
                  alignItems={{ xs: "flex-start", sm: "center" }}
                  spacing={2}
                >
                  <Box sx={{ flex: 1 }}>
                    <Stack
                      direction="row"
                      alignItems="center"
                      spacing={1}
                      sx={{ mb: 1 }}
                    >
                      <Typography variant="h6">
                        {approval.description}
                      </Typography>

                      <Chip
                        size="small"
                        color="warning"
                        label={approval.status}
                      />
                    </Stack>

                    <Typography
                      variant="body2"
                      color="text.secondary"
                    >
                      Action: {approval.action_type}
                    </Typography>

                    <Typography
                      variant="caption"
                      color="text.secondary"
                    >
                      Requested:{" "}
                      {new Date(
                        approval.created_at
                      ).toLocaleString()}
                    </Typography>
                  </Box>

                  <Stack
                    direction="row"
                    spacing={1}
                    sx={{ width: { xs: "100%", sm: "auto" } }}
                  >
                    <Button
                      variant="contained"
                      color="success"
                      disabled={Boolean(actionId)}
                      onClick={() =>
                        handleDecision(
                          approval.approval_id,
                          "approve"
                        )
                      }
                    >
                      {actionId === approval.approval_id ? (
                        <CircularProgress size={20} color="inherit" />
                      ) : (
                        "Approve"
                      )}
                    </Button>

                    <Button
                      variant="outlined"
                      color="error"
                      disabled={Boolean(actionId)}
                      onClick={() =>
                        handleDecision(
                          approval.approval_id,
                          "reject"
                        )
                      }
                    >
                      Reject
                    </Button>
                  </Stack>
                </Stack>
              </CardContent>
            </Card>
          ))}
        </Stack>
      )}
    </Box>
  );
}
