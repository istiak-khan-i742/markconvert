# MarkConvert

Convert PDF, DOCX, PPTX, XLSX, images, and more into clean Markdown — powered by
Microsoft's [MarkItDown](https://github.com/microsoft/markitdown) library.

```
User → Web UI (index.html) → FastAPI backend → MarkItDown → Markdown → Download/Copy
```

## Project structure

```
markconvert/
├── backend/
│   ├── main.py            # FastAPI app: POST /convert, POST /ai-generate
│   ├── ai_service.py      # Claude API calls for AI Study Tools
│   ├── requirements.txt
│   └── .env.example       # copy to .env and add your ANTHROPIC_API_KEY
├── frontend/
│   └── index.html         # Single-file UI: upload, preview, AI study tools
└── README.md
```

## Run it locally

**1. Start the backend**

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

You should see `Uvicorn running on http://0.0.0.0:8000`.
Test it's alive: open http://localhost:8000 in a browser — you should get a small JSON status message.

**2. Open the frontend**

Just open `frontend/index.html` directly in your browser (double-click it, or right-click → Open With → browser).
No build step needed — it's plain HTML/CSS/JS and talks to the backend at `http://localhost:8000`.

**3. Convert a file**

Drag a PDF/DOCX/PPTX/XLSX/image onto the drop zone → click **Convert to Markdown** →
copy or download the `.md` output.

**4. (Optional) Enable AI Study Tools**

Once a file is converted, an **AI Study Tools** panel appears below with 5 tabs:
Summary, Important Questions, Flashcards (click to flip), MCQ (click to answer), and Study Notes.

To use it:

```bash
cd backend

# macOS / Linux
cp .env.example .env

# Windows PowerShell
Copy-Item .env.example .env
```

Open `.env` and paste your key: `ANTHROPIC_API_KEY=sk-ant-...`
(get one at https://console.anthropic.com/settings/keys)

Restart the backend after adding the key. Each tab is generated on demand (click **Generate**)
and cached per tab so switching tabs doesn't re-call the API.

## Supported formats

PDF, DOCX, PPTX, XLSX, CSV, TXT, HTML, JSON, XML, JPG/PNG/GIF/BMP/WEBP (images use OCR/description
where applicable), MP3/WAV (transcription if configured), ZIP (converts contents).

Max upload size: 25MB (change `MAX_FILE_SIZE_MB` in `backend/main.py` if you need more).

## API reference

`POST /convert`
— multipart form field `file`
— returns `{ filename, markdown, char_count, word_count }`

`POST /ai-generate`
— JSON body `{ markdown: string, mode: "summary"|"questions"|"flashcards"|"mcq"|"notes" }`
— returns mode-specific JSON, e.g. `{ summary: "..." }` or `{ flashcards: [{front, back}, ...] }`
— requires `ANTHROPIC_API_KEY` in `backend/.env`
— model defaults to `claude-sonnet-5`, override with `ANTHROPIC_MODEL` in `.env`
— input is truncated to ~18,000 characters per request to keep cost/latency reasonable

## Deploy (make it live)

Two pieces to deploy: the **backend** (needs a server, since it runs Python + MarkItDown) and the
**frontend** (a static file, can go anywhere).

### 1. Push to GitHub first

```bash
git remote add origin https://github.com/<your-username>/markconvert.git
git push -u origin main
```

### 2. Deploy the backend — Render (free tier)

1. Go to https://dashboard.render.com → **New +** → **Web Service** → connect your GitHub repo.
2. Render will detect `render.yaml` in this repo and pre-fill the settings
   (root dir `backend`, build/start commands). Otherwise set manually:
   - Root directory: `backend`
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
3. Under **Environment**, add `ANTHROPIC_API_KEY` (only needed if you want AI Study Tools live).
4. Deploy. You'll get a URL like `https://markconvert-backend.onrender.com`.

*Note: Render's free tier sleeps after inactivity — the first request after idle can take ~30s
to wake up.*

### 3. Deploy the frontend — pick one

**Vercel** (uses `vercel.json` in this repo):
```bash
npm i -g vercel
vercel
```

**Netlify**: drag the `frontend` folder into https://app.netlify.com/drop, or connect the GitHub
repo and set publish directory to `frontend`.

**GitHub Pages** (simplest, fully free): Settings → Pages → deploy from branch `main`,
folder `/frontend`.

### 4. Connect frontend to backend

Once your backend is live, either:
- Edit `DEFAULT_API_URL` in `frontend/index.html` to your Render URL, then redeploy, **or**
- Visit your deployed frontend with `?api=https://your-backend.onrender.com` appended to the URL
  (no redeploy needed — useful for testing).



## Next steps (ideas for later)

- **Auth + storage**: add Supabase for user accounts and saved conversion history.
- **Streaming**: stream the AI response token-by-token instead of waiting for the full JSON,
  for a snappier feel on long documents.
- **Custom domain**: point a domain at your Vercel/Netlify frontend once deployed.
- **Open source**: this is a good companion project to reference in an issue/PR to the
  MarkItDown repo — "built a small web interface around MarkItDown for non-technical users."

---
Built by Istiak · CCE, IIUC
