# Krikbuzz Live

## Run on Windows 10
Needs Python 3.10+ and Node.js 20+.

1. `copy .env.example .env`, then edit the admin password and secret (add a Groq or Gemini key if you have one).
2. Terminal 1:

       cd backend
       python -m venv .venv
       .venv\Scripts\activate
       pip install -r requirements.txt
       uvicorn main:app --port 8000

3. Terminal 2:

       cd frontend
       npm install
       npm run dev

Open http://localhost:5173. API docs: http://localhost:8000/docs.

Tests (from the project root, venv active): `python -m pytest tests`

## Notes
- Database: `backend/krikbuzz.db` (SQLite, created automatically).
- The demo match runs innings after innings (20 overs or 10 wickets each).
- Predictions always target the next over that has not started.
- Teams and players are fictional.
- WebSocket: `/ws?matchId=demo&since=0` replays missed balls in order, then streams live.
- Predictions chart is a smoothed frequency estimate, not a trained scikit-learn model.
- Run one server process: chat rate limits are held in memory.

## Deploy (Vercel)
1. Push this folder to a GitHub repository (keep `.env` out).
2. In Vercel choose Add New > Project and import it. Keep the root directory as is.
3. Add environment variables: `SECRET_KEY` (32+ random characters), `ADMIN_USERNAME`, `ADMIN_PASSWORD`, and optionally `GROQ_API_KEY`.
4. Deploy.
5. Storage tab: add a Postgres database (Neon), connect it to the project (it sets `DATABASE_URL`), then redeploy.

Without step 5 the app uses a temporary SQLite file: accounts and scores disappear and can differ between requests.
On Vercel the match advances only while someone has the page open, and chat rate limits apply per server instance.

If you have an older local `backend/krikbuzz.db`, delete it: the `balls` table gained a column.

## Deploy (Render)
1. Push this folder to a GitHub repository (`.env` is ignored, keep it that way).
2. In Render choose New > Blueprint and select the repository.
3. Enter an admin password. The Groq key is optional.
4. Open the `onrender.com` address shown for the service.

SQLite data is lost when the service restarts or redeploys.
