#!/bin/bash

# Setup script to configure OpenAI API key

echo "🔑 RAG Chatbot - OpenAI API Key Setup"
echo "======================================"
echo ""

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
fi

echo "Please enter your OpenAI API Key:"
echo "(You can get this from: https://platform.openai.com/api-keys)"
echo ""
read -p "OpenAI API Key: " api_key

if [ -z "$api_key" ]; then
    echo "❌ No API key provided. Exiting..."
    exit 1
fi

# Update the .env file
sed -i.bak "s/OPENAI_API_KEY=your_openai_api_key_here/OPENAI_API_KEY=$api_key/" .env

echo ""
echo "✅ API key configured successfully!"
echo "📝 The .env file has been updated."
echo ""
echo "You can now restart the backend server to use the new API key."
