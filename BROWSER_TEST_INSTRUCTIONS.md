# Browser Testing Instructions

## ✅ Servers Status
- **Backend**: http://localhost:8000 (Running - PID 11828)
- **Frontend**: http://localhost:3001 (Running - port 3000 was in use)

## 🔍 Testing Steps

### Step 1: Open Browser
1. Open your browser (Chrome/Edge/Firefox)
2. Navigate to: **http://localhost:3001**
3. Press **F12** to open Developer Tools
4. Go to the **Console** tab

### Step 2: Check for Errors
Look for any **red errors** in the console. Specifically check:

#### ✅ Should NOT see:
- ❌ `'coroutine' object has no attribute 'get'` - **THIS SHOULD BE FIXED**
- ❌ Unhandled `NVML Shared Library Not Found` errors - **SHOULD BE HANDLED GRACEFULLY**

#### ✅ Should see:
- WebSocket connection messages
- Hardware metrics loading
- No critical errors

### Step 3: Visual UI Checks

#### A. Mic Button Color
- **Idle state**: Should be **CYAN** (not red) ✅
- **Recording state**: Should turn **RED** with pulse animation ✅

#### B. Pipeline Visualization
- Should see **connecting lines** between stages ✅
- **Animated pulse** should travel when processing ✅
- Active stage should **glow cyan** ✅

#### C. Conversation Bubbles
- User messages: **Right-aligned, cyan border** ✅
- AI messages: **Left-aligned, muted background** ✅

#### D. Tabs
- Active tab: **Cyan background + glowing bottom border** ✅
- Inactive tabs: More muted ✅

#### E. Error Display
- Errors appear in **red banner with icon** ✅
- Not raw Python error text ✅

#### F. Status Indicators
- Header and sidebar show **same connection status** ✅

#### G. Typography
- Panel headers are **bolder/larger** ✅

#### H. Recording Area
- **Animated placeholder visualizer** when not recording ✅

### Step 4: Functional Tests

#### Test 1: WebSocket Connection
In browser console, run:
```javascript
// Check if WebSocket is connected
console.log('Status:', window.websocketSingleton?.status || 'Check page source');
```

#### Test 2: Hardware Metrics
In browser console, run:
```javascript
fetch('http://localhost:8000/api/v1/hardware/status')
  .then(r => r.json())
  .then(data => {
    console.log('✅ Hardware Status:', data);
    if (data.gpu && !data.gpu.available) {
      console.log('✅ GPU Error Handled:', data.gpu.error);
    }
  })
  .catch(err => console.error('❌ Hardware Error:', err));
```

#### Test 3: Audio Recording Flow
1. Click **cyan mic button** (should be cyan, not red)
2. Button should turn **red** and start recording
3. Should see **waveform animation**
4. Click **stop** (square button)
5. Click **Process Recording**
6. Watch **pipeline animation** progress through stages
7. Check for **error banner** if anything fails (should be user-friendly)

### Step 5: Network Tab Check
1. Open **Network** tab in DevTools
2. Filter by **WS** (WebSocket)
3. Should see WebSocket connection
4. Check for any **failed requests** (red status codes)

### Step 6: Test Error Handling

#### Test GPU Error Handling:
The GPU error should be handled gracefully. Check:
- Hardware metrics panel should show: `"GPU: NVML Shared Library Not Found"` 
- Should NOT crash the page
- Should NOT show raw Python error in console

#### Test Coroutine Error:
- Try to use WebSocket features
- Should NOT see coroutine error in console
- Should work smoothly

## 📋 Quick Console Commands

```javascript
// 1. Check WebSocket connection
console.log('WebSocket:', document.querySelector('script')?.textContent.includes('websocket') ? 'Found' : 'Not found');

// 2. Check for errors
console.log('Console errors:', window.console._errors || 'None detected');

// 3. Test API endpoint
fetch('http://localhost:8000/api/v1/hardware/status')
  .then(r => r.json())
  .then(d => console.log('Hardware:', d))
  .catch(e => console.error('Error:', e));

// 4. Check React errors
// Look for any red errors in console
```

## ✅ Expected Results

### All Fixes Working:
- ✅ No coroutine errors
- ✅ GPU errors handled gracefully  
- ✅ UI improvements visible
- ✅ All functionality working

### If Issues Found:
1. **Note the exact error message**
2. **Check which component is failing**
3. **Take a screenshot of the console**
4. **Check Network tab for failed requests**

## 🎯 Key Things to Verify

1. **Mic button is CYAN when idle** (not red)
2. **No coroutine error** in console
3. **GPU error shows graceful message** (not crash)
4. **Pipeline has animated pulse**
5. **Conversation uses chat bubbles**
6. **Tabs have cyan glow when active**
7. **Error banner appears for errors** (not raw text)

---

**Ready to test!** Open http://localhost:3001 and press F12 to check the console.
