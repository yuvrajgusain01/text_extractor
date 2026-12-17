
import { useState, useEffect } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

function App() {
    const [file, setFile] = useState(null);
    const [documents, setDocuments] = useState([]);
    const [message, setMessage] = useState("");
    const [messageType, setMessageType] = useState("");
    const [loading, setLoading] = useState(false);
    const [uploading, setUploading] = useState(false);


    // Upload Document
    const handleUpload = async () => {
        if (!file) {
            setMessage("Please select a file first");
            setMessageType("error");
            return;
        }

        const formData = new FormData();
        formData.append("file", file);

        try {
            setUploading(true);
            setMessage("");

            const response = await fetch(
                `${API_URL}/documents/upload`,
                {
                    method: "POST",
                    body: formData
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "Document upload failed"
                );
            }

            setMessage(data.message);
            setMessageType("success");

            setFile(null);

            // Reset file input
            document.getElementById("fileInput").value = "";

            // Refresh documents table
            await fetchDocuments();

        } catch (error) {
            setMessage(error.message);
            setMessageType("error");

        } finally {
            setUploading(false);
        }
    };

    //Fetch Document
    const fetchDocuments = async () => {
        try {
            setLoading(true);
            const response = await fetch(`${API_URL}/documents`);

            if (!response.ok) {
                throw new Error("Failed to fetch documents");
            }

            const data = await response.json();
            setDocuments(data.documents);

        } catch (error) {
            console.error(error);
            setMessage(error.message);
            setMessageType("error");

        } finally {
            setLoading(false);
        }
    };

     useEffect(() => {
         fetchDocuments();
     },[]);

    return (
        <div className="container">

            <h1>Document Management</h1>

            {/* File Upload Section */}
            <div className="upload-section">

                <h2>Upload Document</h2>

                <input
                    id="fileInput"
                    type="file"
                    accept=".pdf,.png,.jpg,.jpeg,.doc,.docx,.ppt,.pptx"
                    onChange={(e) => setFile(e.target.files[0] || null)}
                />

                <button
                    onClick={handleUpload}
                    disabled={uploading}
                >
                    {uploading ? "Uploading..." : "Upload Document"}
                </button>

                {message && (
                    <p className={`message ${messageType}`}>
                        {message}
                    </p>
                )}

            </div>

            {/* Documents Table */}
            <div className="documents-section">

                <div className="table-heading">
                    <h2>Uploaded Documents</h2>

                    <button
                        onClick={fetchDocuments}
                        disabled={loading}
                    >
                        {loading ? "Loading..." : "Refresh"}
                    </button>
                </div>

                {loading ? (
                    <p>Loading documents...</p>
                ) : documents.length === 0 ? (
                    <p>No documents found.</p>
                ) : (
                    <table>
                        <thead>
                            <tr>
                                <th>Document ID</th>
                                <th>Filename</th>
                                <th>File Type</th>
                                <th>Upload Date</th>
                                <th>Processing Status</th>
                            </tr>
                        </thead>

                        <tbody>
                            {documents.map((doc) => (
                                <tr>
                                    <td>{doc.id}</td>
                                    <td>{doc.filename}</td>
                                    <td>{doc.file_type}</td>
                                    <td>
                                        {doc.upload_date
                                            ? new Date(doc.upload_date).toLocaleString()
                                            : "N/A"}
                                    </td>
                                    <td>{doc.processing_status}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>

                )}

            </div>

        </div>
    );
}

export default App;
