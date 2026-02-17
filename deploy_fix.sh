#!/bin/bash

echo "🔧 Fixing deployment issues..."

# Check if Dockerfile exists
if [ ! -f "Dockerfile" ]; then
    echo "❌ Dockerfile not found! Creating..."
    
    cat > Dockerfile << 'EOF'
FROM python:3.11-slim

RUN apt-get update && apt-get install -y gcc && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN touch error.log && chmod 666 error.log

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--timeout", "120", "main:app"]
EOF
    
    echo "✅ Dockerfile created!"
else
    echo "✅ Dockerfile exists"
fi

# Check requirements.txt
if [ ! -f "requirements.txt" ]; then
    echo "❌ requirements.txt not found! Creating..."
    
    cat > requirements.txt << 'EOF'
python-telegram-bot==13.15
openai==0.28.0
langdetect==1.0.9
Flask==2.3.3
gunicorn==21.2.0
Pillow==10.0.1
requests==2.31.0
EOF
    
    echo "✅ requirements.txt created!"
fi

# Git push
echo "📤 Pushing to GitHub..."
git add .
git commit -m "Fixed Dockerfile and deployment"
git push origin main

echo "🚀 Deploy fix complete! Check Render dashboard in 2-3 minutes."