
FASTAPI DEPLOY (Render.com quick start)

1) Create new Web Service on Render from this folder.
   - Runtime: Python 3.11+
   - Build command: pip install -r requirements.txt
   - Start command: uvicorn main:app --host 0.0.0.0 --port $PORT
2) After deploy, you will have a base URL like: https://your-app.onrender.com
3) The endpoint will be: GET https://your-app.onrender.com/transcript?url=YOUTUBE_URL
   Response JSON: { title, duration, segments:[{start,end,text}], text_full }
4) Use this URL in the ChatGPT Action OpenAPI (servers.url).
