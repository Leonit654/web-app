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
echo "2. Deploy each service separately:"
echo "   You'll need to create 3-4 separate Railway projects:"
echo "   📦 Database (PostgreSQL)"
echo "   🔧 Backend Service (backend/ directory)"
echo "   🎨 Frontend Service (frontend/ directory)" 
echo "   🤖 Scraper Service (scraper/ directory) - optional"

echo ""
echo "3. Your Railway configuration files are ready:"
echo "   ✅ Individual railway.json files for each service"
echo "   ✅ Dockerfiles optimized for production"
echo "   ✅ CORS and environment variables configured"
echo "   ✅ Root railway.json removed (not needed)"

echo ""
echo "4. For EACH service, set Root Directory in Railway:"
echo "   🔧 Backend: Set Root Directory to 'backend/'"
echo "   🎨 Frontend: Set Root Directory to 'frontend/'"
echo "   🤖 Scraper: Set Root Directory to 'scraper/'"
echo ""
echo "5. Environment Variables to set in Railway dashboard:"
echo ""
echo "📦 DATABASE SERVICE:"
echo "   - Auto-created PostgreSQL database"
echo "   - Copy the DATABASE_URL for other services"
echo ""
echo "🔧 BACKEND SERVICE (Root Directory: backend/):"
echo "   DATABASE_URL=<from PostgreSQL service>"
echo "   RAILWAY_ENVIRONMENT=production"
echo "   PORT=8000"
echo ""
echo "🎨 FRONTEND SERVICE (Root Directory: frontend/):"
echo "   REACT_APP_API_URL=<backend service URL>"
echo ""
echo "🤖 SCRAPER SERVICE (Root Directory: scraper/):"
echo "   DATABASE_URL=<from PostgreSQL service>"
echo "   SCRAPER_ENABLED=true"
echo "   SCRAPER_INTERVAL=3600"

echo ""
echo "6. After deployment:"
echo "   - Update REACT_APP_API_URL with your actual backend URL"
echo "   - Check health: https://your-backend-url.railway.app/health"

echo ""
echo "📖 For detailed instructions, see: RAILWAY_DEPLOYMENT.md"
echo ""
echo "🎉 Ready to deploy! Visit https://railway.app/dashboard"
