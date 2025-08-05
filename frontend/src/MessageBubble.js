import React from "react";
import "./MessageBubble.css";

const MessageBubble = ({ message, isUser, sources }) => {
  return (
    <div className={`message-bubble ${isUser ? "user" : "bot"}`}>
      <div className="message-content">{message}</div>
      {sources && sources.length > 0 && (
        <div className="sources">
          <h4>Sources:</h4>
          {sources.map((source, index) => (
            <div key={index} className="source-item">
              <strong>{source.source}</strong> (Page {source.page})
              <p className="source-preview">{source.content}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default MessageBubble;
