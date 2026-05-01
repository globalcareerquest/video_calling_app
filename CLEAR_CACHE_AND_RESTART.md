# 🔄 CLEAR CACHE & RESTART - Fix 404 Error

**Problem**: Server shows endpoints but returns 404  
**Solution**: Clear Python cache and restart server

---

## 🎯 THE ISSUE

Your server terminal shows:
```
Available endpoints:
  POST /api/rooms
  ...
```

But when testing, you get 404 errors. This is a **Python bytecode cache issue**.

---

## ✅ SOLUTION: Clear Cache & Restart

### Step 1: Stop the Server

**In the terminal running `python main.py`:**
- Press **Ctrl+C**
- Wait for it to fully stop

### Step 2: Clear Python Cache

**Run this command:**
```powershell
# Clear all Python cache
Get-ChildItem -Path . -Filter "__pycache__" -Recurse -Directory | Remove-Item -Recurse -Force
Get-ChildItem -Path . -Filter "*.pyc" -Recurse -File | Remove-Item -Force
```

**Or manually:**
- Delete all `__pycache__` folders
- Delete all `.pyc` files

### Step 3: Restart Server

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
  ...
```

### Step 4: Test Again

```bash
python check_routes.py
```

**Should now show:**
```
[OK] POST /api/rooms -> 201
```

---

## 🔍 WHY THIS HAPPENS

Python caches compiled bytecode in `__pycache__` folders. Sometimes:
- Old `.pyc` files persist
- Flask uses cached routes
- Changes don't take effect

**Clearing cache forces Python to recompile and register routes fresh.**

---

## ✅ VERIFICATION

After clearing cache and restarting:

1. **Server shows endpoints** ✅
2. **`python check_routes.py` shows [OK]** ✅
3. **Streamlit "Create Room" works** ✅

---

**Try this now: Clear cache, restart server, test again!** 🔄


