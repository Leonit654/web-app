#!/bin/bash

# Railway Quick Deployment Script
# This script helps you deploy to Railway quickly

echo "🚂 Railway Deployment Helper"
echo "=============================="

# Check if Railway CLI is installed
if ! command -v railway &> /dev/null; then
    echo "Railway CLI not found. Installing..."
    npm install -g @railway/cli
fi

echo "1. Make sure you're logged in to Railway:"
railway login

echo ""
echo "2. Create a new project (if needed):"
echo "   Visit: https://railway.app/new"
echo "   - Click 'Deploy from GitHub repo'"
echo "   - Select your repository"

echo ""
echo "3. Your Railway configuration files are ready:"
echo "   ✅ railway.json files created"
echo "   ✅ Dockerfiles optimized"
echo "   ✅ CORS and environment variables configured"

echo ""
echo "4. Environment Variables to set in Railway dashboard:"
echo ""
echo "📦 DATABASE SERVICE:"
echo "   - Will be auto-created by Railway"
echo ""
echo "🔧 BACKEND SERVICE:"
echo "   DATABASE_URL=<from PostgreSQL service>"
echo "   RAILWAY_ENVIRONMENT=production"
echo "   PORT=8000"
echo ""
echo "🎨 FRONTEND SERVICE:"
echo "   REACT_APP_API_URL=<backend service URL>"
echo ""
echo "🤖 SCRAPER SERVICE (optional):"
echo "   DATABASE_URL=<from PostgreSQL service>"
echo "   SCRAPER_ENABLED=true"
echo "   SCRAPER_INTERVAL=3600"

echo ""
echo "5. After deployment:"
echo "   - Update REACT_APP_API_URL with your actual backend URL"
echo "   - Check health: https://your-backend-url.railway.app/health"

echo ""
echo "📖 For detailed instructions, see: RAILWAY_DEPLOYMENT.md"
echo ""
echo "🎉 Ready to deploy! Visit https://railway.app/dashboard"
