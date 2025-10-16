# 🚀 VALBot PRO - Deployment Guide

This guide covers multiple deployment options for VALBot PRO.

---

## 📋 Prerequisites

Before deploying, ensure you have:
- ✅ All API keys ready (Football API, The Odds API, OpenWeather, Telegram)
- ✅ Git repository with your code
- ✅ Account on your chosen deployment platform

---

## 🌐 Deployment Options

### 1️⃣ **Render** (Recommended - Free Tier Available)

**Steps:**
1. Go to [render.com](https://render.com) and create an account
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub repository
4. Render will auto-detect `render.yaml` configuration
5. Add environment variables in the Render dashboard:
   - `FOOTBALL_API_KEY`
   - `THE_ODDS_API_KEY`
   - `OPENWEATHER_API_KEY`
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`
   - `WEATHER_API_KEY`
6. Click **"Create Web Service"**

**Access:**
- Bot will run automatically
- Dashboard: `https://your-service-name.onrender.com`

**Pros:**
- ✅ Free tier available
- ✅ Auto-deploys from Git
- ✅ Easy to use
- ✅ Good uptime

**Cons:**
- ⚠️ Free tier spins down after inactivity (may take 50s to restart)

---

### 2️⃣ **Railway** (Modern & Fast)

**Steps:**
1. Go to [railway.app](https://railway.app) and sign up
2. Click **"New Project"** → **"Deploy from GitHub repo"**
3. Select your repository
4. Railway will detect `railway.json` and Python
5. Add environment variables in Settings → Variables:
   - `FOOTBALL_API_KEY=your_key`
   - `THE_ODDS_API_KEY=your_key`
   - `OPENWEATHER_API_KEY=your_key`
   - `TELEGRAM_BOT_TOKEN=your_token`
   - `TELEGRAM_CHAT_ID=your_chat_id`
   - `WEATHER_API_KEY=your_key`
6. Deploy!

**Access:**
- Railway provides a public URL
- Dashboard: `https://your-app.up.railway.app`

**Pros:**
- ✅ $5 free credit monthly
- ✅ Fast deployments
- ✅ Modern interface
- ✅ No spin-down on free tier

**Cons:**
- ⚠️ Limited free tier ($5/month)

---

### 3️⃣ **Heroku** (Classic Choice)

**Steps:**
1. Install [Heroku CLI](https://devcenter.heroku.com/articles/heroku-cli)
2. Login: `heroku login`
3. Create app:
   ```bash
   cd VALBot-PRO-84
   heroku create your-app-name
   ```
4. Set environment variables:
   ```bash
   heroku config:set FOOTBALL_API_KEY=your_key
   heroku config:set THE_ODDS_API_KEY=your_key
   heroku config:set OPENWEATHER_API_KEY=your_key
   heroku config:set TELEGRAM_BOT_TOKEN=your_token
   heroku config:set TELEGRAM_CHAT_ID=your_chat_id
   heroku config:set WEATHER_API_KEY=your_key
   ```
5. Deploy:
   ```bash
   git push heroku main
   ```

**Access:**
- Dashboard: `https://your-app-name.herokuapp.com`

**Pros:**
- ✅ Reliable and mature platform
- ✅ Good documentation

**Cons:**
- ⚠️ No free tier (minimum $7/month)

---

### 4️⃣ **Docker (Self-Hosted)**

**Steps:**
1. Install [Docker](https://www.docker.com/get-started)
2. Create `.env` file with your API keys:
   ```env
   FOOTBALL_API_KEY=your_key
   THE_ODDS_API_KEY=your_key
   OPENWEATHER_API_KEY=your_key
   TELEGRAM_BOT_TOKEN=your_token
   TELEGRAM_CHAT_ID=your_chat_id
   WEATHER_API_KEY=your_key
   ```
3. Build Docker image:
   ```bash
   docker build -t valbot-pro .
   ```
4. Run container:
   ```bash
   docker run -d \
     --name valbot \
     --env-file .env \
     -p 5000:5000 \
     --restart unless-stopped \
     valbot-pro
   ```

**Access:**
- Dashboard: `http://localhost:5000/index_v9.html`
- Or use your server IP: `http://your-server-ip:5000/index_v9.html`

**Pros:**
- ✅ Full control
- ✅ Can run on any server (VPS, home server, etc.)
- ✅ No monthly fees (except server costs)

**Cons:**
- ⚠️ Requires technical knowledge
- ⚠️ You manage everything

---

### 5️⃣ **PythonAnywhere** (Python-Specific)

**Steps:**
1. Go to [pythonanywhere.com](https://www.pythonanywhere.com) and sign up
2. Upload your code or clone from Git
3. Create a web app → Select Python 3.11
4. Set up virtualenv and install requirements:
   ```bash
   pip install -r requirements.txt
   ```
5. Configure environment variables in settings
6. Set up scheduled task to run `python run_bot.py`

**Pros:**
- ✅ Python-specialized
- ✅ Free tier available
- ✅ Good for beginners

**Cons:**
- ⚠️ Limited free tier
- ⚠️ Can be slower

---

### 6️⃣ **Replit** (Already Configured!)

Your app already has `.replit` configuration!

**Steps:**
1. Go to [replit.com](https://replit.com)
2. Import from GitHub
3. Add Secrets (environment variables) in the sidebar
4. Click **"Run"**
5. For always-on: Upgrade to Replit Hacker plan ($7/month)

**Pros:**
- ✅ Already configured
- ✅ Very easy to use
- ✅ Built-in IDE

**Cons:**
- ⚠️ Free tier has limitations
- ⚠️ Always-on requires paid plan

---

## 🔐 Security Best Practices

**IMPORTANT:** Never commit API keys to Git!

1. **Remove hardcoded keys from `run_bot.py`:**
   The file currently has hardcoded API keys. You should:
   - Remove them from the code
   - Use environment variables instead
   - Add `.env` to `.gitignore`

2. **Create `.env` file locally:**
   ```env
   FOOTBALL_API_KEY=c15aea7dad2591c08a64bc0c43b58df5
   THE_ODDS_API_KEY=a7665f51a922b0799a61f3b0be19fe74
   OPENWEATHER_API_KEY=418d4d59295474635f348f17478251dd
   TELEGRAM_BOT_TOKEN=8489705648:AAFqI0E75PeHpTEi1NkinWoPm5HZvdwp4us
   TELEGRAM_CHAT_ID=6024795070
   WEATHER_API_KEY=5c5ad6a98463434690e32356250209
   ```

3. **Update `.gitignore`:**
   Ensure `.env` is in `.gitignore` (it already is!)

---

## 📊 Monitoring After Deployment

Once deployed, monitor:
- ✅ **Logs:** Check platform logs for errors
- ✅ **Dashboard:** Access via your deployment URL
- ✅ **Telegram:** Bot should send notifications
- ✅ **API Usage:** Monitor API quota usage

---

## 🆘 Troubleshooting

### Bot doesn't start
- Check logs for errors
- Verify all environment variables are set
- Ensure API keys are valid

### Dashboard not loading
- Check if port 5000 is exposed
- Verify static files are included in deployment
- Check dashboard path in `run_bot.py`

### High costs
- Monitor API call frequency
- Optimize caching
- Consider API key limits

---

## 💡 Recommended Option

**For beginners:** Railway or Render (both have free tiers)  
**For always-on:** Railway ($5/mo) or Heroku ($7/mo)  
**For advanced users:** Docker on VPS (DigitalOcean, Linode, etc.)  
**For testing:** Replit (already configured)

---

## 📞 Need Help?

If you encounter issues:
1. Check the logs on your deployment platform
2. Verify all environment variables are set correctly
3. Test locally first: `python run_bot.py`
4. Check API quotas and limits

---

**🎉 Your VALBot PRO is ready to deploy! Choose your platform and follow the steps above.**
