# 🚀 Deploy to Render - Step by Step Guide

Deploy your Qatar Foundation Admin Portal Backend to Render in 10 minutes!

---

## ✅ **Prerequisites**

- ✅ GitHub account (you have this)
- ✅ Code pushed to GitHub (done!)
- ✅ Render account (free - we'll create this)

---

## 📋 **Step-by-Step Deployment**

### Step 1: Create Render Account

1. Go to: **https://render.com/**
2. Click **"Get Started"**
3. Click **"Sign up with GitHub"**
4. Authorize Render to access your GitHub account
5. ✅ **Done!** You're logged in

### Step 2: Create New Web Service

1. Click **"New +"** button (top right)
2. Select **"Web Service"**
3. Click **"Connect account"** if prompted
4. Find your repository: **`qatar-foundation-admin-backend`**
5. Click **"Connect"**

### Step 3: Configure Web Service

Render will show a configuration form. Fill it in:

**Basic Settings:**
- **Name**: `qatar-admin-backend` (or any name you like)
- **Region**: Choose closest to you (e.g., Oregon, Frankfurt)
- **Branch**: `main`
- **Root Directory**: `backend`
- **Runtime**: `Python 3`

**Build & Deploy:**
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `gunicorn app:app`

**Instance Type:**
- Select: **Free** (0$/month)

### Step 4: Add Environment Variables

Click **"Advanced"** → **"Add Environment Variable"**

Add these variables:

1. **FLASK_ENV**
   - Value: `production`

2. **SECRET_KEY**
   - Click "Generate" button (Render will create a secure random key)
   - Or use your own: `your-super-secret-key-change-this-in-production`

3. **FRONTEND_URL**
   - Value: `*` (allows all origins)
   - Or specific URL: `https://your-frontend-domain.com`

### Step 5: Create PostgreSQL Database

1. Click **"New +"** → **"PostgreSQL"**
2. **Name**: `qatar-admin-db`
3. **Database**: `qatar_admin`
4. **User**: `qatar_admin`
5. **Region**: Same as your web service
6. **Plan**: **Free** (0$/month)
7. Click **"Create Database"**

### Step 6: Connect Database to Web Service

1. Go back to your **Web Service** settings
2. Click **"Environment"** tab
3. Click **"Add Environment Variable"**
4. **Key**: `DATABASE_URL`
5. **Value**: Click **"Add from Database"** → Select `qatar-admin-db` → Select **"Internal Database URL"**
6. Click **"Save Changes"**

### Step 7: Deploy!

1. Click **"Create Web Service"** button at the bottom
2. Render will start building your app
3. **Wait 5-10 minutes** for deployment to complete
4. Watch the logs in real-time

### Step 8: Get Your Published URL

Once deployment is complete:

1. You'll see: **"Your service is live 🎉"**
2. Your URL will be: `https://qatar-admin-backend-XXXX.onrender.com`
3. Click the URL to open your API

### Step 9: Test Your Deployed API

Open your browser or use curl:

**Health Check:**
```
https://qatar-admin-backend-XXXX.onrender.com/health
```

Should return: `{"status": "healthy"}`

**Register Admin:**
```bash
curl -X POST https://qatar-admin-backend-XXXX.onrender.com/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"full_name":"Test Admin","email":"admin@test.com","password":"password123"}'
```

**Login:**
```bash
curl -X POST https://qatar-admin-backend-XXXX.onrender.com/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@test.com","password":"password123"}'
```

---

## ✅ **Deployment Complete!**

Your backend is now live at:
```
https://qatar-admin-backend-XXXX.onrender.com
```

### API Endpoints Available:

- `GET /health` - Health check
- `POST /api/auth/register` - Register admin
- `POST /api/auth/login` - Login
- `POST /api/auth/logout` - Logout
- `POST /api/auth/password-reset/request` - Request password reset
- `POST /api/auth/password-reset/confirm` - Confirm password reset
- `POST /api/opportunities` - Create opportunity
- `GET /api/opportunities` - Get all opportunities
- `GET /api/opportunities/:id` - Get specific opportunity
- `PUT /api/opportunities/:id` - Update opportunity
- `DELETE /api/opportunities/:id` - Delete opportunity

---

## 🔧 **Troubleshooting**

### Build Failed?

**Check logs** in Render dashboard:
- Look for error messages
- Common issues:
  - Missing dependencies → Check `requirements.txt`
  - Python version → Check `runtime.txt`
  - Import errors → Check file paths

### Database Connection Error?

1. Verify `DATABASE_URL` is set correctly
2. Check database is in same region as web service
3. Use **Internal Database URL** (not External)

### App Not Starting?

1. Check **Start Command**: `gunicorn app:app`
2. Verify `gunicorn` is in `requirements.txt`
3. Check logs for error messages

### 502 Bad Gateway?

- Wait a few minutes (app might still be starting)
- Check if free tier is sleeping (wakes up on first request)
- Verify environment variables are set

---

## 💡 **Important Notes**

### Free Tier Limitations:

- ✅ **Free forever**
- ⚠️ **Sleeps after 15 minutes of inactivity**
- ⚠️ **Takes 30-60 seconds to wake up**
- ✅ **750 hours/month** (enough for testing)
- ✅ **PostgreSQL database included**

### For Production:

If you need 24/7 uptime:
- Upgrade to **Starter plan** ($7/month)
- No sleep, faster performance
- More resources

---

## 📝 **What to Submit**

For **Submission 1**, use this format:

```
Published Link: https://qatar-admin-backend-XXXX.onrender.com
Platform: Render
Status: Live and Functional
```

---

## 🎉 **Success!**

Your backend is now:
- ✅ Deployed to the cloud
- ✅ Publicly accessible
- ✅ Using PostgreSQL database
- ✅ Production-ready
- ✅ Free to use

**Next Steps:**
1. Test all endpoints
2. Update frontend to use this URL
3. Complete other submissions

---

## 📞 **Need Help?**

- **Render Docs**: https://render.com/docs
- **Render Community**: https://community.render.com/
- **Your Logs**: Check Render dashboard → Your service → Logs tab

Good luck! 🚀
