# ngrok Quick Start - Camera Fix for Mobile

## ✅ Good News!

**ngrok is installed at:** `C:\ngrok\ngrok.exe`

It's just not in PATH, so we'll use the full path.

## Quick Setup (3 Steps)

### Step 1: Configure ngrok (If Not Done)

**Check if configured:**
```powershell
C:\ngrok\ngrok.exe config check
```

**If not configured, get token and configure:**
1. Go to: https://dashboard.ngrok.com/get-started/your-authtoken
2. Copy your authtoken
3. Run:
   ```powershell
   C:\ngrok\ngrok.exe config add-authtoken YOUR_TOKEN_HERE
   ```

### Step 2: Make Sure Servers Are Running

**Terminal 1 (Backend):**
```powershell
python api_server.py
```

**Terminal 2 (Streamlit):**
```powershell
cd frontend
streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501
```

### Step 3: Start ngrok

**Option A: Use Batch File (Easiest)**
```powershell
.\start_ngrok.bat
```

**Option B: Manual Command**
```powershell
C:\ngrok\ngrok.exe http 8501
```

## What You'll See

**ngrok will show:**
```
Forwarding  https://abc123.ngrok-free.app -> http://localhost:8501
```

**Copy the HTTPS URL:** `https://abc123.ngrok-free.app`

## Use on Mobile

**On your mobile:**
1. Open browser (Chrome, Safari, Firefox - any browser)
2. Go to: `https://abc123.ngrok-free.app` (use YOUR ngrok URL)
3. **Camera will work!** ✅

## Important Notes

- **Use HTTPS URL** (not HTTP)
- **Keep ngrok running** while testing
- **ngrok URL changes** each time you restart (unless you have paid plan)
- **Free tier** has limitations but works for testing

## Troubleshooting

### "authtoken not configured"

**Fix:**
```powershell
C:\ngrok\ngrok.exe config add-authtoken YOUR_TOKEN
```

### "port 8501 already in use"

**Check if Streamlit is running:**
```powershell
netstat -ano | findstr :8501
```

**If not running, start Streamlit:**
```powershell
cd frontend
streamlit run streamlit_app.py --server.address 0.0.0.0
```

### ngrok shows "Session Expired"

**Free tier limitation:**
- Free tier has session time limits
- Just restart ngrok: `C:\ngrok\ngrok.exe http 8501`
- Get new HTTPS URL

## Summary

1. ✅ ngrok is installed at `C:\ngrok\ngrok.exe`
2. Configure token (if needed): `C:\ngrok\ngrok.exe config add-authtoken YOUR_TOKEN`
3. Start servers (backend + Streamlit)
4. Start ngrok: `.\start_ngrok.bat` or `C:\ngrok\ngrok.exe http 8501`
5. Use HTTPS URL on mobile
6. Camera works! ✅

## Quick Commands

**Check ngrok version:**
```powershell
C:\ngrok\ngrok.exe version
```

**Check configuration:**
```powershell
C:\ngrok\ngrok.exe config check
```

**Start ngrok:**
```powershell
C:\ngrok\ngrok.exe http 8501
```

**Or use batch file:**
```powershell
.\start_ngrok.bat
```

That's it! Camera will work on mobile with ngrok! 🎉

