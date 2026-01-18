#!/bin/bash

echo "🚀 Starting LaTeX Resume Booster..."
echo "=================================="
echo ""

# Install dependencies if not already installed
echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "🌐 Starting the web application..."
echo "The app will be available at: http://localhost:5000"
echo ""
echo "🔗 In GitHub Codespaces, click the 'Open in Browser' button when it appears"
echo "   or look for the 'Ports' tab and click the globe icon next to port 5000"
echo ""

# Start the Flask application
python app.py