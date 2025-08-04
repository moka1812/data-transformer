#!/bin/bash

# Data Transformer API Environment Setup Script

echo "🚀 Setting up Data Transformer API environment..."

# Check if .env already exists
if [ -f ".env" ]; then
    echo "⚠️  .env file already exists. Do you want to overwrite it? (y/N)"
    read -r response
    if [[ ! "$response" =~ ^[Yy]$ ]]; then
        echo "❌ Setup cancelled."
        exit 1
    fi
fi

# Create .env file
cat > .env << EOF
# Data Transformer API Environment Variables

# Redis Configuration
REDIS_URL=redis://localhost:6379/0
REDIS_PORT=6379

# API Configuration
API_PORT=8000
API_KEY=your-secret-api-key-here

# Rate Limiting
DISABLE_RATE_LIMIT=false

# Development/Testing
# TEST_API_KEY=test-api-key-12345
EOF

echo "✅ .env file created successfully!"
echo ""
echo "📝 Next steps:"
echo "1. Edit .env file to set your API_KEY"
echo "2. Run 'docker-compose up --build' to start services"
echo "3. Or run 'uvicorn app.main:app --reload' for local development"
echo ""
echo "🔐 Security reminder: Change the API_KEY in production!" 