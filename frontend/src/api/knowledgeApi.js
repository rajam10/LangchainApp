
import api from "./client";

export const uploadDocument = (
  file,
  onProgress
) => {
  const formData = new FormData();

  formData.append("file", file);

  return api.post(
    "/documents/upload",
    formData,
    {
      onUploadProgress: (event) => {
        if (event.total && onProgress) {
          const percentage = Math.round(
            (event.loaded * 100) / event.total
          );

          onProgress(percentage);
        }
      },
    }
  );
};


export const getDocuments = () => {
  return api.get("/documents");
};


export const askQuestion = (question) => {
  return api.post("/rag/query", {
    question,
  });
};

// export const runAgent = (message) => {
//   return api.post("/agent/run", {
//     message,
//   });
// };

export const runAgent = async (message) => {
  const response = await api.post("/agent/run", {
    message,
  });

  return response.data;
};


export const streamAgent = async (
  message,
  conversationId,
  onChunk
) => {
  const response = await fetch(
    `${import.meta.env.VITE_API_BASE_URL}/agent/stream`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message,
        conversation_id: conversationId,
      }),
    }
  );

  if (!response.ok) {
    throw new Error("Unable to connect to the AI Agent.");
  }

  if (!response.body) {
    throw new Error("Streaming is not supported.");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();

  try {
    while (true) {
      const { done, value } = await reader.read();

      if (done) break;

      const chunk = decoder.decode(value, {
        stream: true,
      });

      if (chunk) onChunk(chunk);
    }

    const remaining = decoder.decode();

    if (remaining) onChunk(remaining);
  } finally {
    reader.releaseLock();
  }
};




export const getPendingApprovals = async () => {
  const response = await api.get("/approvals/pending");
  return response.data;
};

export const approveRequest = async (approvalId) => {
  const response = await api.post(
    `/approvals/${approvalId}/approve`
  );

  return response.data;
};

export const rejectRequest = async (approvalId) => {
  const response = await api.post(
    `/approvals/${approvalId}/reject`
  );

  return response.data;
};



export const createConversation = async (title = "New conversation") => {
  const response = await api.post("/conversations", { title });
  return response.data;
};

export const getConversations = async () => {
  const response = await api.get("/conversations");
  return response.data;
};

export const getConversation = async (conversationId) => {
  const response = await api.get(
    `/conversations/${conversationId}`
  );
  return response.data;
};

export const deleteConversation = async (conversationId) => {
  const response = await api.delete(
    `/conversations/${conversationId}`
  );
  return response.data;
};



// export const streamAgent = async (message, onChunk) => {
//   const response = await fetch(
//     `${import.meta.env.VITE_API_BASE_URL}/agent/stream`,
//     {
//       method: "POST",
//       headers: {
//         "Content-Type": "application/json",
//       },
//       body: JSON.stringify({ message }),
//     }
//   );

//   if (!response.ok) {
//     throw new Error("Unable to connect to the AI Agent.");
//   }

//   if (!response.body) {
//     throw new Error("Streaming is not supported by this response.");
//   }

//   const reader = response.body.getReader();
//   const decoder = new TextDecoder();

//   try {
//     while (true) {
//       const { done, value } = await reader.read();

//       if (done) break;

//       const chunk = decoder.decode(value, {
//         stream: true,
//       });

//       if (chunk) {
//         onChunk(chunk);
//       }
//     }

//     const remaining = decoder.decode();

//     if (remaining) {
//       onChunk(remaining);
//     }
//   } finally {
//     reader.releaseLock();
//   }
// };
