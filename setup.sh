#!/bin/bash

# Quick setup script for the RAG chatbot

echo "🔧 Setting up RAG PDF Chatbot..."

# Create Python virtual environment
cd backend
echo "📦 Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

echo "⚙️  Setting up environment variables..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "📝 Created .env file - please add your OpenAI API key!"
fi

cd ../frontend
echo "📦 Installing Node.js dependencies..."
npm install

cd ..
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Add your OpenAI API key to backend/.env"
echo "2. Add PDF files to the pdfs/ directory"
echo "3. Run ./start.sh to start the application"
