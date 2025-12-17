# app/main.py - Updated for agricultural dashboard
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Sugar Industry Dashboard")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

templates = Jinja2Templates(directory="templates")

# Import routes
try:
    from app.routes import sugar_routes
    app.include_router(sugar_routes.router)
    print("✓ Sugar industry routes loaded")
except ImportError as e:
    print(f"⚠ Routes not loaded: {e}")

@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "sugar-industry-dashboard"}