# RAG PDF Chatbot

A simple Retrieval-Augmented Generation (RAG) chatbot that reads PDF documents and provides intelligent answers using LangChain and OpenAI. The system consists of a Python FastAPI backend and a React frontend.

## Features

- 📄 **PDF Processing**: Automatically reads and processes PDF documents from a directory
- 🔍 **Intelligent Search**: Uses vector embeddings to find relevant document sections
- 💬 **Conversational AI**: Maintains conversation context using LangChain
- 🌐 **Modern UI**: Clean React-based chat interface
- 📚 **Source Citations**: Shows which documents were used to generate answers
- 🔄 **Real-time Updates**: Refresh document collection without restarting

## Architecture

```
simple-rag/
├── backend/           # FastAPI server with LangChain
├── frontend/          # React chatbot interface
├── pdfs/             # Place your PDF documents here
└── vector_db/        # Vector database storage (auto-generated)
```

## Prerequisites

- Python 3.8+
- Node.js 16+
- OpenAI API key

## Setup Instructions

### 1. Clone and Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 2. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install
```

### 3. Add PDF Documents

Place your PDF documents in the `pdfs/` directory. The system will automatically process them when the backend starts.

### 4. Run the Application

#### Start Backend (Terminal 1):

```bash
cd backend
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
python main.py
```

The backend will be available at `http://localhost:8001`

#### Start Frontend (Terminal 2):

```bash
cd frontend
PORT=3001 npm start
```

The frontend will be available at `http://localhost:3001`

## Usage

1. **Add PDFs**: Place PDF files in the `pdfs/` directory
2. **Start Services**: Run both backend and frontend
3. **Chat**: Open the web interface and start asking questions about your documents
4. **Refresh**: Click "Refresh Documents" to reprocess PDFs if you add new ones
5. **Clear History**: Click "Clear History" to start a fresh conversation

## API Endpoints

- `POST /chat` - Send a message to the chatbot
- `GET /history` - Get conversation history
- `POST /clear-history` - Clear conversation history
- `POST /refresh-documents` - Refresh the document collection
- `GET /health` - Check system health

## Configuration

### Backend Configuration (.env)

```env
OPENAI_API_KEY=your_openai_api_key_here
CHUNK_SIZE=1000              # Size of text chunks for processing
CHUNK_OVERLAP=200            # Overlap between chunks
```

### Customization

- **Chunk Size**: Adjust `CHUNK_SIZE` for different document types
- **Model**: Change the OpenAI model in `rag_chatbot.py`
- **UI Theme**: Modify CSS files in `frontend/src/`
- **Vector Store**: Currently uses Chroma, but can be swapped for other vector databases

## Troubleshooting

### Common Issues

1. **"Import errors"**: Make sure all dependencies are installed
2. **"No documents found"**: Check that PDFs are in the `pdfs/` directory
3. **"API key error"**: Verify your OpenAI API key in the `.env` file
4. **"Connection refused"**: Ensure the backend is running on port 8001

### Logs

- Backend logs appear in the terminal where you ran `python main.py`
- Frontend logs appear in the browser developer console

## Development

### Backend Structure

- `main.py` - FastAPI application and routes
- `rag_chatbot.py` - Main chatbot logic and LangChain integration
- `pdf_processor.py` - PDF processing and vector store management

### Frontend Structure

- `Chatbot.js` - Main chat component
- `MessageBubble.js` - Individual message display
- `api.js` - API communication layer

## Dependencies

### Backend

- FastAPI - Web framework
- LangChain - RAG implementation
- OpenAI - Language model and embeddings
- ChromaDB - Vector database
- PyPDF - PDF processing

### Frontend

- React - UI framework
- Axios - HTTP client

## License

MIT License - feel free to use and modify as needed.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues and questions:

1. Check the troubleshooting section
2. Review the logs
3. Open an issue on GitHub
