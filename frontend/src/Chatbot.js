import React, { useState, useEffect, useRef } from "react";
import { chatAPI } from "./api";
import MessageBubble from "./MessageBubble";
import Status from "./Status";
import "./Chatbot.css";

const Chatbot = () => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const [showStatus, setShowStatus] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    checkConnection();
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const checkConnection = async () => {
    try {
      await chatAPI.getHealth();
      setIsConnected(true);
      setMessages([
        {
          text: "Hello! I'm your PDF chatbot. I can answer questions based on the PDF documents in your collection. What would you like to know?",
          isUser: false,
          sources: [],
        },
      ]);
    } catch (error) {
      setIsConnected(false);
      setMessages([
        {
          text: "Sorry, I can't connect to the backend server. Please make sure the server is running.",
          isUser: false,
          sources: [],
        },
      ]);
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading || !isConnected) return;

    const userMessage = inputMessage.trim();
    setInputMessage("");
    setIsLoading(true);

    // Add user message to chat
    setMessages((prev) => [
      ...prev,
      {
        text: userMessage,
        isUser: true,
        sources: [],
      },
    ]);

    try {
      const response = await chatAPI.sendMessage(userMessage);

      // Add bot response to chat
      setMessages((prev) => [
        ...prev,
        {
          text: response.answer,
          isUser: false,
          sources: response.sources || [],
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          text: "Sorry, I encountered an error processing your message. Please try again.",
          isUser: false,
          sources: [],
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const clearHistory = async () => {
    try {
      await chatAPI.clearHistory();
      setMessages([
        {
          text: "Conversation history cleared. How can I help you?",
          isUser: false,
          sources: [],
        },
      ]);
    } catch (error) {
      console.error("Error clearing history:", error);
    }
  };

  const refreshDocuments = async () => {
    try {
      setIsLoading(true);
      await chatAPI.refreshDocuments();
      setMessages((prev) => [
        ...prev,
        {
          text: "Documents have been refreshed! I now have access to the latest PDF files.",
          isUser: false,
          sources: [],
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          text: "Error refreshing documents. Please check the server logs.",
          isUser: false,
          sources: [],
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="chatbot-container">
      <div className="chatbot-header">
        <h1>PDF RAG Chatbot</h1>
        <div className="connection-status">
          <span
            className={`status-indicator ${
              isConnected ? "connected" : "disconnected"
            }`}
          ></span>
          {isConnected ? "Connected" : "Disconnected"}
        </div>
        <div className="header-actions">
          <button
            onClick={() => setShowStatus(true)}
            disabled={isLoading || !isConnected}
            className="status-button"
          >
            📊 Status
          </button>
          <button
            onClick={refreshDocuments}
            disabled={isLoading || !isConnected}
          >
            Refresh Documents
          </button>
          <button onClick={clearHistory} disabled={isLoading || !isConnected}>
            Clear History
          </button>
        </div>
      </div>

      <div className="messages-container">
        {messages.map((message, index) => (
          <MessageBubble
            key={index}
            message={message.text}
            isUser={message.isUser}
            sources={message.sources}
          />
        ))}
        {isLoading && (
          <div className="loading-indicator">
            <div className="typing-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="input-container">
        <textarea
          value={inputMessage}
          onChange={(e) => setInputMessage(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask a question about your PDF documents..."
          disabled={isLoading || !isConnected}
          rows="2"
        />
        <button
          onClick={sendMessage}
          disabled={isLoading || !inputMessage.trim() || !isConnected}
          className="send-button"
        >
          {isLoading ? "Sending..." : "Send"}
        </button>
      </div>

      {showStatus && (
        <Status isOpen={showStatus} onClose={() => setShowStatus(false)} />
      )}
    </div>
  );
};

export default Chatbot;
