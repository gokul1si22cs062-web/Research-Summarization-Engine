# Getting Your Groq API Key

## Problem: 401 Unauthorized Error

This error means your API key is missing, invalid, or expired.

## Solution

### 1. Get a Free API Key
1. Go to: https://console.groq.com/keys
2. Sign up with your email or GitHub account (it's free!)
3. Create a new API key
4. Copy the entire key (it's a long string)

### 2. Use the API Key in the App
1. Open the Research Agent app (streamlit run app.py)
2. In the **left sidebar**, find the **"🔑 API Key"** section
3. Paste your API key in the text box
4. You should see ✅ "API key configured" message

### 3. Troubleshooting

**Issue: "Invalid API key" error**
- Make sure you copied the entire key with no extra spaces
- Check that you're using the correct key from https://console.groq.com/keys
- Try regenerating the key from the console

**Issue: "Rate limit exceeded"**
- You've made too many requests
- Wait a few minutes before trying again

**Issue: Still getting 401 error?**
- Clear your browser cache (Ctrl+Shift+Delete or Cmd+Shift+Delete)
- Refresh the app (refresh the browser tab)
- Try a new API key from the console

## Alternative: Environment Variable

Instead of pasting into the UI, you can:

1. Create a `.env` file in the project folder:
```
GROQ_API_KEY=your_actual_key_here
```

2. Update the app to load it (optional configuration)

## Need Help?

- Groq Docs: https://console.groq.com/docs
- Groq Discord: https://discord.gg/groq
