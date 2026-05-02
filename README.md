# 📝 NoteFlow Lite

A clean, modern note-taking web application built with Python, Streamlit, and SQLite.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🔐 Authentication | Signup, Login, Logout with hashed passwords |
| 📝 Notes CRUD | Create, Read, Update, Delete notes |
| 🏷️ Categories | Default + custom categories per user |
| 📌 Pin Notes | Pin important notes to the top |
| 🔍 Search & Filter | Search by title/content, filter by category or pinned |
| ☑️ Checklists | Toggle note to checklist mode with progress tracking |
| 🕐 Metadata | Auto-tracked created and updated timestamps |
| 📊 Dashboard | Note stats overview on home screen |

---

## 📁 Project Structure

```
NoteFlow_Lite/
├── app.py              # Main Streamlit app & page router
├── auth.py             # Login, signup, session management
├── notes.py            # Notes CRUD UI components
├── database.py         # SQLite setup, all DB queries
├── utils.py            # Helper/utility functions
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

The SQLite database file `noteflow.db` is created automatically on first run.

---

## 🚀 Quick Start (Local / VS Code)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the App

```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**

### 3. First Login

- Click **Sign Up** tab
- Create an account — sample notes are added automatically
- Explore the app!

---

## ☁️ Deploy on Streamlit Cloud (Free)

1. Push this folder to a **GitHub repository**
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **"New app"**
4. Select your repo → branch → set **Main file path** = `app.py`
5. Click **Deploy**
6. Your app gets a public URL like: `https://your-app.streamlit.app`

---

## 🌐 Deploy on Render (Free Tier)

1. Push to GitHub
2. Create a new **Web Service** on [render.com](https://render.com)
3. Connect your GitHub repo
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `streamlit run app.py --server.port 10000 --server.address 0.0.0.0`
   - **Environment:** Python 3

---

## 📱 Android WebView Integration

Once deployed, use the public URL in an Android WebView:

```kotlin
// MainActivity.kt
val webView: WebView = findViewById(R.id.webview)
webView.settings.javaScriptEnabled = true
webView.settings.domStorageEnabled = true
webView.loadUrl("https://your-app.streamlit.app")
```

**AndroidManifest.xml** — add internet permission:
```xml
<uses-permission android:name="android.permission.INTERNET" />
```

---

## 🔒 Security Notes

- Passwords are hashed with SHA-256 before storage
- Each user's notes are fully isolated by `user_id`
- SQLite foreign keys enforce data integrity

---

## 🛠 Tech Stack

- **Python 3.10+**
- **Streamlit 1.32+**
- **SQLite 3** (built-in, no setup needed)

---

## 📸 Default Test Account

After signing up, your account is pre-loaded with:
- A welcome note (pinned)
- A "Getting Started" checklist note
- A sample study note
- Default categories: Work, Study, Personal

---

*Built with ❤️ using Streamlit*
