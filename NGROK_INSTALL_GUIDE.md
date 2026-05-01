# ngrok Installation & Setup Guide

## Current Status

❌ **ngrok is NOT in PATH** - Cannot find `ngrok.exe` in system PATH

**Possible reasons:**
1. ngrok is installed but not in PATH
2. ngrok is in a different location
3. ngrok is not installed yet

## Solution: Install/Setup ngrok

### Option 1: Quick Install (Recommended)

#### Step 1: Download ngrok

1. **Visit:** https://ngrok.com/download
2. **Sign up** for free account (if you don't have one)
3. **Download** Windows version (ZIP file)
4. **Extract** to a folder, for example:
   - `C:\ngrok\`
   - `C:\Tools\ngrok\`
   - Or any folder you prefer

#### Step 2: Get Auth Token

1. **Go to:** https://dashboard.ngrok.com/get-started/your-authtoken
2. **Copy** your authtoken (looks like: `2abc123def456ghi789jkl012mno345pq_6r7s8t9u0v1w2x3y4z5`)

#### Step 3: Configure ngrok

**If ngrok is in PATH:**
```powershell
ngrok config add-authtoken YOUR_TOKEN_HERE
```

**If ngrok is NOT in PATH (use full path):**
```powershell
# Example if ngrok is in C:\ngrok\
C:\ngrok\ngrok.exe config add-authtoken YOUR_TOKEN_HERE
```

#### Step 4: Add to PATH (Optional but Recommended)

**To use `ngrok` command from anywhere:**

1. **Find ngrok.exe location** (where you extracted it)
2. **Add to PATH:**
   - Press `Win + R`
   - Type: `sysdm.cpl` → Press Enter
   - Click "Environment Variables"
   - Under "User variables", find "Path"
   - Click "Edit"
   - Click "New"
   - Add path to ngrok folder (e.g., `C:\ngrok`)
   - Click OK on all windows
   - **Restart PowerShell/terminal**

3. **Verify:**
   ```powershell
   ngrok version
   ```
   Should show version number

---

### Option 2: Install via Chocolatey (If You Have It)

```powershell
choco install ngrok
```

Then configure:
```powershell
ngrok config add-authtoken YOUR_TOKEN_HERE
```

---

## After Installation: Start ngrok

### Step 1: Make Sure Servers Are Running

**Terminal 1 (Backend):**
```powershell
python api_server.py
```

**Terminal 2 (Streamlit):**
```powershell
cd frontend
streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501
```

### Step 2: Start ngrok

**Terminal 3 (ngrok):**

**If ngrok is in PATH:**
```powershell
ngrok http 8501
```

**If ngrok is NOT in PATH (use full path):**
```powershell
# Example
C:\ngrok\ngrok.exe http 8501
```

**Or use the batch file:**
```powershell
.\start_ngrok.bat
```

### Step 3: Get HTTPS URL

**ngrok will show output like:**
```
Forwarding  https://abc123.ngrok-free.app -> http://localhost:8501
```

**Copy the HTTPS URL:** `https://abc123.ngrok-free.app`

### Step 4: Use on Mobile

**On your mobile:**
1. Open browser
2. Go to: `https://abc123.ngrok-free.app` (use YOUR ngrok URL)
3. **Camera will work!** ✅

---

## Quick Setup Script

**If ngrok is already downloaded but not in PATH:**

1. **Find where ngrok.exe is located**
2. **Create a shortcut or use full path**

**Example:**
```powershell
# If ngrok is in C:\ngrok\
C:\ngrok\ngrok.exe http 8501
```

---

## Troubleshooting

### "ngrok is not recognized"

**Solution:** Use full path to ngrok.exe
```powershell
# Find ngrok.exe first
Get-ChildItem -Path "C:\" -Filter "ngrok.exe" -Recurse -ErrorAction SilentlyContinue

# Then use full path
C:\path\to\ngrok.exe http 8501
```

### "authtoken not configured"

**Solution:** Configure token
```powershell
# Use full path if needed
C:\ngrok\ngrok.exe config add-authtoken YOUR_TOKEN
```

### "port 8501 already in use"

**Solution:** Make sure Streamlit is running on port 8501
```powershell
# Check if port is in use
netstat -ano | findstr :8501

# If not, start Streamlit
cd frontend
streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501
```

---

## Summary

1. **Download ngrok** from https://ngrok.com/download
2. **Extract** to a folder
3. **Get auth token** from dashboard
4. **Configure:** `ngrok config add-authtoken YOUR_TOKEN`
5. **Start:** `ngrok http 8501`
6. **Use HTTPS URL** on mobile

**If ngrok is not in PATH, use full path to ngrok.exe**

---

## Next Steps

After installing ngrok:

1. Run: `.\setup_ngrok_complete.ps1` (to verify setup)
2. Or run: `.\start_ngrok.bat` (to start ngrok)
3. Use HTTPS URL on mobile
4. Camera will work! ✅

