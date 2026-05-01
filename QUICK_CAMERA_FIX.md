# Quick Camera Fix - Choose Your Solution

## Problem
- **PC:** Camera turns on but nothing shows
- **Mobile:** `navigator.mediaDevices is undefined` error

## ⭐ EASIEST SOLUTION: Use ngrok (5 minutes)

### Step 1: Install ngrok
1. Visit: https://ngrok.com/download
2. Sign up (free)
3. Download for Windows
4. Extract to folder

### Step 2: Configure
```powershell
ngrok config add-authtoken YOUR_TOKEN
```
(Get token from: https://dashboard.ngrok.com/get-started/your-authtoken)

### Step 3: Start Servers
```powershell
# Terminal 1
python api_server.py

# Terminal 2
cd frontend
streamlit run streamlit_app.py --server.address 0.0.0.0
```

### Step 4: Start ngrok
```powershell
# Terminal 3
ngrok http 8501
```

### Step 5: Use HTTPS URL on Mobile
**ngrok shows:** `https://abc123.ngrok-free.app`

**On mobile, open this URL → Camera works!** ✅

---

## Alternative: Use Firefox Mobile

**Firefox allows HTTP camera access (unlike Chrome):**

1. Install Firefox on mobile
2. Open: `http://192.168.0.101:8501`
3. Allow camera permission
4. Camera works! ✅

---

## For PC Camera Issue

**If camera flash but no display:**

1. **Check browser permissions:**
   - Look for camera icon in address bar
   - Click → Allow

2. **Install streamlit-webrtc:**
   ```powershell
   pip install streamlit-webrtc
   ```

3. **Restart Streamlit**

4. **Try different browser:**
   - Chrome
   - Firefox
   - Edge

---

## Why Mobile Needs HTTPS

- **Security requirement:** Browsers block camera on HTTP
- **Cannot be disabled:** This is a browser security feature
- **Solution:** Use ngrok (creates HTTPS tunnel) or Firefox

---

## Summary

| Solution | Difficulty | Works On |
|----------|-----------|----------|
| ngrok | ⭐ Easy | All devices |
| Firefox Mobile | ⭐ Easy | Mobile only |
| localhost (PC) | ⭐ Easy | PC only |
| Real HTTPS | ⭐⭐⭐ Hard | Production |

**Recommendation:** Use ngrok - it's free, easy, and works immediately!

See `CAMERA_FIX_GUIDE.md` for detailed instructions.

