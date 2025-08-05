#!/bin/bash

# Simple startup script for the RAG chatbot

echo "🚀 Starting RAG PDF Chatbot..."

# Check if we're in the right directory
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo "❌ Error: Please run this script from the simple-rag directory"
    exit 1
fi

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "🔍 Checking prerequisites..."

if ! command_exists python3; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

if ! command_exists npm; then
    echo "❌ Node.js and npm are required but not installed"
    exit 1
fi

# Check for .env file
if [ ! -f "backend/.env" ]; then
    echo "⚠️  Warning: No .env file found in backend/"
    echo "   Please copy backend/.env.example to backend/.env and add your OpenAI API key"
    read -p "   Continue anyway? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Start backend
echo "🔧 Starting backend server..."
cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment and install dependencies
source venv/bin/activate
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt > /dev/null 2>&1

# Start backend in background
echo "🚀 Starting FastAPI server..."
python main.py &
BACKEND_PID=$!

cd ../frontend

# Install frontend dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "📦 Installing Node.js dependencies..."
    npm install > /dev/null 2>&1
fi

# Start frontend
echo "🚀 Starting React frontend..."
PORT=3001 npm start &
FRONTEND_PID=$!

# Function to cleanup processes on exit
cleanup() {
    echo "🛑 Shutting down services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM

echo "✅ Services started!"
echo "   Backend:  http://localhost:8001"
echo "   Frontend: http://localhost:3001"
echo ""
echo "💡 Tips:"
echo "   - Add PDF files to the 'pdfs/' directory"
echo "   - The chatbot will automatically process them"
echo "   - Press Ctrl+C to stop all services"
echo ""

# Wait for both processes
wait
