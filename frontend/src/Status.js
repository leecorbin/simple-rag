import React, { useState, useEffect } from "react";
import { chatAPI } from "./api";
import "./Status.css";

const Status = ({ isOpen, onClose }) => {
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState(null);
  const [searchLoading, setSearchLoading] = useState(false);

  useEffect(() => {
    if (isOpen) {
      loadStatus();
    }
  }, [isOpen]);

  const loadStatus = async () => {
    try {
      setLoading(true);
      const response = await chatAPI.getStatus();
      setStatus(response);
    } catch (error) {
      console.error("Error loading status:", error);
      setStatus({ error: "Failed to load status information" });
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;

    try {
      setSearchLoading(true);
      const results = await chatAPI.searchDocuments(searchQuery);
      setSearchResults(results);
    } catch (error) {
      console.error("Error searching:", error);
      setSearchResults({ error: "Search failed" });
    } finally {
      setSearchLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="status-overlay">
        <div className="status-modal">
          <div className="status-header">
            <h2>System Status</h2>
            <button onClick={onClose} className="close-button">
              ×
            </button>
          </div>
          <div className="loading">Loading status information...</div>
        </div>
      </div>
    );
  }

  if (!isOpen) {
    return null;
  }

  return (
    <div className="status-overlay">
      <div className="status-modal">
        <div className="status-header">
          <h2>System Status & Diagnostics</h2>
          <button onClick={onClose} className="close-button">
            ×
          </button>
        </div>

        <div className="status-content">
          {status?.error ? (
            <div className="error-section">
              <h3>❌ Error</h3>
              <p>{status.error}</p>
            </div>
          ) : (
            <>
              {/* Overall Status */}
              <div className="status-section">
                <h3>📊 Overall Status</h3>
                <div className="status-grid">
                  <div className="status-item">
                    <span className="label">Status:</span>
                    <span
                      className={`value ${
                        status?.status === "operational" ? "success" : "error"
                      }`}
                    >
                      {status?.status || "Unknown"}
                    </span>
                  </div>
                </div>
              </div>

              {/* Document Information */}
              <div className="status-section">
                <h3>📄 Document Information</h3>
                <div className="status-grid">
                  <div className="status-item">
                    <span className="label">PDF Files:</span>
                    <span className="value">
                      {status?.pdf_files_found || 0}
                    </span>
                  </div>
                  <div className="status-item">
                    <span className="label">Text Files:</span>
                    <span className="value">
                      {status?.txt_files_found || 0}
                    </span>
                  </div>
                </div>

                {status?.pdf_files && status.pdf_files.length > 0 && (
                  <div className="file-list">
                    <h4>PDF Files:</h4>
                    <ul>
                      {status.pdf_files.map((file, index) => (
                        <li key={index}>{file}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>

              {/* Vector Store Information */}
              <div className="status-section">
                <h3>🔍 Vector Database</h3>
                {status?.vector_store?.error ? (
                  <p className="error">{status.vector_store.error}</p>
                ) : (
                  <div className="status-grid">
                    <div className="status-item">
                      <span className="label">Total Documents:</span>
                      <span className="value">
                        {status?.vector_store?.total_documents || 0}
                      </span>
                    </div>
                    <div className="status-item">
                      <span className="label">Collection:</span>
                      <span className="value">
                        {status?.vector_store?.collection_name || "N/A"}
                      </span>
                    </div>
                    <div className="status-item full-width">
                      <span className="label">Database Path:</span>
                      <span className="value small">
                        {status?.vector_store?.vector_db_path || "N/A"}
                      </span>
                    </div>
                  </div>
                )}

                {/* Sample Documents */}
                {status?.vector_store?.sample_documents &&
                  status.vector_store.sample_documents.length > 0 && (
                    <div className="sample-docs">
                      <h4>Sample Stored Documents:</h4>
                      {status.vector_store.sample_documents.map(
                        (doc, index) => (
                          <div key={index} className="sample-doc">
                            <div className="doc-content">
                              {doc.content_preview}
                            </div>
                            <div className="doc-metadata">
                              Source: {doc.metadata?.source || "Unknown"} |
                              Page: {doc.metadata?.page || "N/A"}
                            </div>
                          </div>
                        )
                      )}
                    </div>
                  )}
              </div>

              {/* Search Test */}
              <div className="status-section">
                <h3>🔍 Test Document Search</h3>
                <div className="search-test">
                  <div className="search-input-group">
                    <input
                      type="text"
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      placeholder="Test search query (e.g., 'paternity leave')"
                      onKeyPress={(e) => e.key === "Enter" && handleSearch()}
                    />
                    <button onClick={handleSearch} disabled={searchLoading}>
                      {searchLoading ? "Searching..." : "Search"}
                    </button>
                  </div>

                  {searchResults && (
                    <div className="search-results">
                      {searchResults.error ? (
                        <p className="error">{searchResults.error}</p>
                      ) : (
                        <>
                          <h4>
                            Search Results ({searchResults.total_results} found)
                          </h4>
                          {searchResults.results?.map((result, index) => (
                            <div key={index} className="search-result">
                              <div className="result-score">
                                Similarity:{" "}
                                {result.similarity_score?.toFixed(3)}
                              </div>
                              <div className="result-content">
                                {result.content}
                              </div>
                              <div className="result-metadata">
                                Source: {result.metadata?.source || "Unknown"} |
                                Page: {result.metadata?.page || "N/A"}
                              </div>
                            </div>
                          ))}
                        </>
                      )}
                    </div>
                  )}
                </div>
              </div>
            </>
          )}
        </div>

        <div className="status-footer">
          <button onClick={loadStatus} className="refresh-btn">
            Refresh Status
          </button>
          <button onClick={onClose} className="close-btn">
            Close
          </button>
        </div>
      </div>
    </div>
  );
};

export default Status;
