# 🚂 Railway Deployment Guide

This guide will help you deploy your Valhalla Vikings web application to Railway using [Railpack](https://railpack.com/getting-started).

## 📋 Prerequisites

1. **Railway Account**: Sign up at [railway.app](https://railway.app)
2. **GitHub Repository**: Your code should be in a GitHub repository
3. **Railway CLI** (optional): `npm install -g @railway/cli`

## 🚀 Deployment Steps

### 1. **Create New Project**
1. Go to [railway.app](https://railway.app)
2. Click **"New Project"**
3. Select **"Deploy from GitHub repo"**
4. Connect your GitHub account and select this repository

### 2. **Add Services**

Railway will detect your services automatically thanks to the `railway.json` files. You'll need to deploy these services:

#### **Database (PostgreSQL)**
1. Click **"+ New"** → **"Database"** → **"PostgreSQL"**
2. Railway will automatically create the database
3. Note the connection details from the **"Connect"** tab

#### **Backend Service**
1. Railway should auto-detect the `backend/` directory
2. Set environment variables in the **"Variables"** tab:
   ```
   DATABASE_URL=<from PostgreSQL service>
   RAILWAY_ENVIRONMENT=production
   PORT=8000
   ```

#### **Frontend Service**
1. Railway should auto-detect the `frontend/` directory  
2. Set environment variables:
   ```
   REACT_APP_API_URL=<backend service URL>
   ```

#### **Scraper Service** (Optional)
1. Railway should auto-detect the `scraper/` directory
2. Set environment variables:
   ```
   DATABASE_URL=<from PostgreSQL service>
   SCRAPER_ENABLED=true
   SCRAPER_INTERVAL=3600
   ```

### 3. **Configure Service URLs**

After deployment, you'll get URLs like:
- Backend: `https://backend-production-xxxx.up.railway.app`
- Frontend: `https://frontend-production-xxxx.up.railway.app`

**Update the frontend environment variable:**
```
REACT_APP_API_URL=https://backend-production-xxxx.up.railway.app
```

### 4. **Database Initialization**

The database will auto-initialize using the `database/init.sql` file when the container starts.

## 🔧 Configuration Files Created

- `railway.json` - Railway configuration for each service
- `frontend/nginx.conf` - Production web server configuration  
- `railway.env.example` - Environment variables template
- Optimized Dockerfiles for production

## 🌐 Environment Variables

Set these in Railway's dashboard under each service's **"Variables"** tab:

### Backend Service
```bash
DATABASE_URL=postgresql://username:password@host:port/database
RAILWAY_ENVIRONMENT=production
PORT=8000
FRONTEND_URL=https://your-frontend-url.railway.app
```

### Frontend Service
```bash
REACT_APP_API_URL=https://your-backend-url.railway.app
```

### Scraper Service
```bash
DATABASE_URL=postgresql://username:password@host:port/database
SCRAPER_ENABLED=true
SCRAPER_INTERVAL=3600
```

## 📱 Custom Domain (Optional)

1. Go to your frontend service → **"Settings"** → **"Domains"**
2. Add your custom domain
3. Update CORS origins in `backend/main.py` if needed

## 🔍 Monitoring

- Check logs in Railway dashboard under **"Deployments"**
- Monitor service health at: `https://your-backend-url.railway.app/health`

## 💡 Tips

- **Free Tier**: Railway provides $5/month credit (sufficient for small apps)
- **Sleep Policy**: Services may sleep after inactivity (upgrade to prevent)
- **Database**: Free PostgreSQL has usage limits
- **Logs**: Check Railway dashboard for debugging

## 🚨 Troubleshooting

### Common Issues

1. **CORS Errors**: Ensure frontend URL is added to CORS origins
2. **Database Connection**: Verify DATABASE_URL format
3. **Build Failures**: Check Dockerfile and dependencies
4. **Environment Variables**: Ensure all required vars are set

### Health Check
Visit your backend URL + `/health` to verify the API is running:
```
https://your-backend-url.railway.app/health
```

## 🎉 Success!

Once deployed, your application will be live at your Railway URLs. The [Railpack](https://railpack.com/getting-started) system ensures optimal builds and deployment.

---

**Need Help?** Check Railway's documentation or the Railpack guides for more details.
