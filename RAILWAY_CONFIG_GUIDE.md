# 🚂 Railway Config-as-Code Setup Guide

This guide explains how to deploy your **Valhalla Vikings Web App** using Railway's Config-as-Code approach.

## 📋 **Config Files Created**

I've created multiple Railway configuration formats for maximum compatibility:

1. **`railway.yaml`** - Main config-as-code file (recommended)
2. **`railway.toml`** - Alternative TOML format  
3. **`.railway/railway.json`** - JSON format for advanced users
4. **`RAILWAY_ENV_VARIABLES.md`** - Complete environment variables guide

## 🚀 **Deployment Steps**

### **Step 1: Push Config Files**
```bash
git add .
git commit -m "Add Railway config-as-code files"
git push origin main
```

### **Step 2: Deploy with Railway CLI**
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login to Railway
railway login

# Deploy the entire project
railway up
```

### **Step 3: Alternative - Railway Dashboard**
1. Go to [railway.app/new](https://railway.app/new)
2. Click **"Deploy from GitHub repo"**
3. Select your repository
4. Railway will automatically detect the config files

## ⚙️ **What the Config Does**

The `railway.yaml` file defines:

### 🏗️ **Infrastructure**
- ✅ **PostgreSQL Database** with initialization script
- ✅ **Backend Service** (FastAPI, port 8000)
- ✅ **Frontend Service** (React + Nginx, port 80) 
- ✅ **Scraper Service** (Python worker)

### 🔗 **Service Dependencies**
- Backend depends on Database
- Frontend depends on Backend  
- Scraper depends on Database

### 🌐 **Auto-Configuration**
- **Environment Variables** automatically linked between services
- **Health Checks** configured for web services
- **Restart Policies** set for reliability
- **Resource Allocation** optimized for each service type

## 📊 **Service Overview**

```mermaid
graph TB
    DB[🗄️ PostgreSQL Database<br/>Auto-managed]
    BE[🔧 Backend Service<br/>FastAPI Python<br/>Port 8000]
    FE[🎨 Frontend Service<br/>React + Nginx<br/>Port 80]
    SC[🤖 Scraper Service<br/>Python Worker<br/>Background Job]
    
    DB --> BE
    DB --> SC
    BE --> FE
    
    BE -.->|Health Check| HC1["/health"]
    FE -.->|Health Check| HC2["/"]
```

## 🔧 **Environment Variables**

The config automatically handles variable references:

| Service | Variables | Source |
|---------|-----------|--------|
| **Backend** | `DATABASE_URL` | `${{database.DATABASE_URL}}` |
|  | `FRONTEND_URL` | `${{frontend.url}}` |
| **Frontend** | `REACT_APP_API_URL` | `${{backend.url}}` |
| **Scraper** | `DATABASE_URL` | `${{database.DATABASE_URL}}` |

## 🎛️ **Manual Variable Setup**

If you prefer to set variables manually, see **`RAILWAY_ENV_VARIABLES.md`** for the complete list.

## 🚨 **Troubleshooting**

### **Config Not Detected**
```bash
# Verify config file exists
ls railway.yaml

# Check YAML syntax
railway validate railway.yaml
```

### **Service Dependencies**
- Database must deploy first
- Backend needs database URL
- Frontend needs backend URL

### **Port Conflicts**
- Backend: Port 8000 (configurable via PORT env var)
- Frontend: Port 80 (Nginx default)
- Database: Port 5432 (managed by Railway)

## 📈 **Monitoring**

Each service includes monitoring configuration:

### **Health Checks**
- **Backend**: `/health` endpoint (100s timeout)
- **Frontend**: `/` root path (100s timeout)
- **Scraper**: Process-based monitoring

### **Restart Policies**
- **All Services**: Restart on failure
- **Sleep Prevention**: Services won't sleep during inactivity

## 🎯 **Next Steps**

1. **Deploy**: Use `railway up` or Railway dashboard
2. **Monitor**: Check Railway dashboard for deployment status
3. **Configure**: Set any additional environment variables
4. **Test**: Visit your deployed URLs to verify functionality

## 💡 **Benefits of Config-as-Code**

✅ **Version Control** - Infrastructure changes tracked in git
✅ **Reproducible** - Same config works across environments  
✅ **Automated** - No manual clicking in dashboards
✅ **Scalable** - Easy to modify resource allocation
✅ **Collaborative** - Team can review infrastructure changes

---

**Your entire application is now Railway-ready with config-as-code! 🎉**
