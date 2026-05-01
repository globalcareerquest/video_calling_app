# 🔄 RESTART SERVER GUIDE

**Issue**: Still getting 404 error after adding endpoints  
**Solution**: Server needs to be restarted with new code

---

## ⚠️ CRITICAL: RESTART YOUR SERVER!

The code changes are in `main.py`, but **the server is still running the OLD code**.

### Step 1: Stop the Current Server

**In the terminal where `python main.py` is running:**

1. Press **Ctrl+C** to stop the server
2. Wait for it to fully stop
3. You should see the terminal prompt return

### Step 2: Start the Server Again

```bash
python main.py
```

**You should see:**
```
Starting video calling server on port 8000
Available endpoints:
  GET  /health
  GET  /
  POST /api/rooms
  POST /api/rooms/join
  POST /api/rooms/leave
  GET  /api/rooms/<room_id>/status
  GET  /api/rooms
 * Running on http://0.0.0.0:8000
```

**If you DON'T see the endpoints listed, the server is still running old code!**

---

## 🧪 VERIFY IT'S WORKING

### Option 1: Test with Python Script

```bash
python test_api_endpoints.py
```

This will test all endpoints and show you which ones work.

### Option 2: Test with Browser

1. Open: http://localhost:8000/
2. Should see JSON with endpoint list

3. Open: http://localhost:8000/health
4. Should see: `{"status": "healthy", ...}`

### Option 3: Test with curl

```bash
# Windows PowerShell
curl http://localhost:8000/api/rooms -Method POST -ContentType "application/json" -Body '{"room_id":"test","max_participants":10}'

# Or use Invoke-WebRequest
Invoke-WebRequest -Uri http://localhost:8000/api/rooms -Method POST -ContentType "application/json" -Body '{"room_id":"test","max_participants":10}'
```

---

## 🔍 TROUBLESHOOTING

### Problem: Still getting 404

**Check 1: Is server running the new code?**
- Look at server output - does it list the endpoints?
- If not, restart the server

**Check 2: Is server running on correct port?**
- Default is port 8000
- Check Streamlit sidebar - is server URL correct?

**Check 3: Are you connecting to the right server?**
- Make sure you're using `http://localhost:8000`
- Not `http://localhost:8080` or another port

**Check 4: Is there a port conflict?**
```bash
# Windows - Check if port 8000 is in use
netstat -ano | findstr :8000

# If something is using it, kill it or use different port
```

### Problem: Server won't start

**Check for errors:**
```bash
python main.py
```

Look for error messages. Common issues:
- Port already in use
- Missing dependencies (Flask-CORS)
- Syntax errors

**Install missing dependencies:**
```bash
pip install flask flask-cors
```

---

## ✅ QUICK CHECKLIST

- [ ] Stopped old server (Ctrl+C)
- [ ] Started new server (`python main.py`)
- [ ] Server shows endpoint list in output
- [ ] Test script passes (`python test_api_endpoints.py`)
- [ ] Streamlit can create room

---

## 🎯 AFTER RESTART

Once server is restarted:

1. **In Streamlit**: Click "Create Room"
2. **Should see**: ✅ Room created successfully!
3. **If still 404**: Check server output for errors

---

**The code is correct - you just need to restart the server!** 🔄


