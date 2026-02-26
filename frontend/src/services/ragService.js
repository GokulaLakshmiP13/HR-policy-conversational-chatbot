import apiClient from "./apiClient";

const ragService = {
  /**
   * Send a question to RAG / LLM backend
   * @param {string} question - user question
   * @returns {Promise<{answer: string, sources?: Array}>}
   */
  async query(question) {
    try {
      // Get or create session ID to maintain conversation state
      let sessionId = sessionStorage.getItem("chat_session_id");
      if (!sessionId) {
        sessionId = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
        sessionStorage.setItem("chat_session_id", sessionId);
      }

      const response = await apiClient.post("/chat/", {
        session_id: sessionId,
        message: question
      });

      return {
        answer: response?.reply ?? "I'm not sure how to answer that.",
        sources: [response?.source || "HR Policy Document"]
      };
    } catch (error) {
      console.error("RAG query failed. Details:", error);

      let errorMessage = "Sorry, I couldn't get an answer right now.";

      if (error.response) {
        // Backend returned an error response
        errorMessage = `Backend Error (${error.response.status}): ${JSON.stringify(error.response.data)}`;
      } else if (error.request) {
        // Request made but no response
        errorMessage = "Network Error: Could not connect to Chat Backend (Port 8000). Is it running?";
      } else {
        errorMessage = `Error: ${error.message}`;
      }

      // Safe fallback response with actual error
      return {
        answer: errorMessage,
        sources: []
      };
    }
  }
};

export default ragService;
