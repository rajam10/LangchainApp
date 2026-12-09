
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
