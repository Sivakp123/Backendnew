# Dokploy Deployment Troubleshooting Guide

## Bad Gateway Error - Common Causes & Fixes

### 1. CHECK CONTAINER LOGS (Most Important)

In Dokploy dashboard, go to your application → Logs

Look for these errors:

```
ERROR: Failed to import app
ERROR: Model files not found
ERROR: Address already in use
ERROR: Permission denied
```

### 2. VERIFY FILES ARE COPIED

Make sure these files are in your Git repository root:

```
├── Dockerfile
├── docker-compose.yml (optional for Dokploy)
├── app.py
├── diabetes_model.pkl
├── scaler.pkl
├── requirements.txt
└── .gitignore
```

**Common Issue:** `.pkl` files might be in `.gitignore`

**Fix:** Remove these lines from `.gitignore` if present:
```
# *.pkl
# *.joblib
```

### 3. CHECK PORT CONFIGURATION

**Dokploy Settings:**
- Port: `8000`
- Protocol: `HTTP`
- Expose Port: `8000`

**In Dockerfile, ensure:**
```dockerfile
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 4. HEALTH CHECK FAILING

If health check fails, container gets marked as unhealthy.

**Test locally:**
```bash
docker build -t diabetes-api .
docker run -p 8000:8000 diabetes-api

# In another terminal:
curl http://localhost:8000/
```

### 5. MODEL FILE SIZE

If `diabetes_model.pkl` or `scaler.pkl` are too large (>50MB):

- Git LFS might be needed
- Or upload files separately via Dokploy's volume mount

### 6. MEMORY ISSUES

If container crashes on startup:

**Add to Dokploy Environment Variables:**
```
PYTHONUNBUFFERED=1
WORKERS=1
```

### 7. QUICK DEBUG STEPS

#### Step 1: Test Build Locally
```bash
docker build -t diabetes-test .
docker run -p 8000:8000 diabetes-test
curl http://localhost:8000/
```

#### Step 2: Check File Permissions
Add this to Dockerfile temporarily to debug:
```dockerfile
RUN ls -la /app
```

#### Step 3: Simplified Dockerfile (for testing)
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 8. DOKPLOY-SPECIFIC SETTINGS

**In Dokploy Dashboard:**

| Setting | Value |
|---------|-------|
| Build Type | Dockerfile |
| Port | 8000 |
| Health Check Path | `/` |
| Health Check Port | 8000 |
| Restart Policy | Always |

### 9. ENVIRONMENT VARIABLES (Optional)

Add these in Dokploy → Environment Variables:

```bash
PYTHONUNBUFFERED=1
PYTHONDONTWRITEBYTECODE=1
UVICORN_WORKERS=1
UVICORN_HOST=0.0.0.0
UVICORN_PORT=8000
```

### 10. COMMON ERROR MESSAGES & FIXES

| Error | Fix |
|-------|-----|
| `502 Bad Gateway` | Container not starting or wrong port |
| `503 Service Unavailable` | Health check failing |
| `404 Not Found` | Wrong URL path, try `/` or `/docs` |
| `Connection Refused` | App not binding to 0.0.0.0 |
| `ModuleNotFoundError` | requirements.txt issue |
| `FileNotFoundError` | Model files missing |

### 11. ALTERNATIVE: Use docker-compose in Dokploy

If direct Dockerfile doesn't work, use docker-compose:

**dokploy-compose.yml:**
```yaml
version: '3.8'
services:
  web:
    build: .
    ports:
      - "8000:8000"
    environment:
      - PYTHONUNBUFFERED=1
```

### 12. VERIFY DEPLOYMENT

After deployment, test these URLs:

```
https://your-app.dokploy.app/
https://your-app.dokploy.app/docs
https://your-app.dokploy.app/predict (POST)
```

### 13. LOGS TO CHECK

```bash
# Dokploy Dashboard → Logs

# Or via SSH if available:
docker logs diabetes-prediction-api
docker inspect diabetes-prediction-api
```

### 14. FINAL CHECKLIST

- [ ] All files committed to Git (including .pkl files)
- [ ] `.gitignore` doesn't block model files
- [ ] Dockerfile has `EXPOSE 8000`
- [ ] CMD binds to `0.0.0.0:8000`
- [ ] requirements.txt has correct versions
- [ ] Health check endpoint `/` works
- [ ] Port 8000 exposed in Dokploy settings
- [ ] Container shows "Running" status
- [ ] No errors in container logs

### 15. CONTACT SUPPORT

If nothing works, provide:
1. Full Docker build logs
2. Container runtime logs
3. Your Dockerfile
4. Dokploy configuration screenshot
