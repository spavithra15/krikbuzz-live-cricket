# Vercel entrypoint: exposes the FastAPI app that lives in backend/
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend"))
from main import app
