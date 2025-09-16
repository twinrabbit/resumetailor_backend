from fastapi import FastAPI, Form, HTTPException, Request, Depends
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from openai_adapter import tailor_resume
from resume_manager import (
    load_resume, create_or_update_profile, list_profiles, delete_profile
)
from pdf_generator import generate_pdf_from_txt, generate_pdf_bytes_from_txt
from dotenv import load_dotenv
import os
import uuid
from datetime import datetime, timedelta

app = FastAPI()

# JWT and Auth setup
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Load secrets from .env
load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY", "your_secret_key")
USERNAME = os.getenv("USERNAME", "test")
PASSWORD = os.getenv("PASSWORD", "password")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 120

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Dummy user (replace with DB/user storage for production)
fake_users_db = {
    "admin": {
        "username": USERNAME,
        "hashed_password": pwd_context.hash(PASSWORD)
    }
}

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def authenticate_user(username: str, password: str):
    user = fake_users_db.get(username)
    if not user:
        return False
    if not verify_password(password, user["hashed_password"]):
        return False
    return user

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_access_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Token missing subject")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    username = decode_access_token(token)
    user = fake_users_db.get(username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/generate_dynamic_resume_pdf")
async def generate_dynamic_resume_pdf(
    profile_name: str = Form(...),
    job_description: str = Form(...),
    company: str = Form(...),
    role: str = Form(...),
    user: dict = Depends(get_current_user),
):
    try:
        base_resume = load_resume(profile_name)
    except Exception as e:
        return JSONResponse({"error": f"Resume not found: {e}"}, status_code=404)
    try:
        tailored_resume = tailor_resume(base_resume, job_description, api_key=os.environ.get("OPENAI_API_KEY"), model=os.environ.get("OPENAI_VERSION"))
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

    def sanitize(s):
        return "".join([c if c.isalnum() or c in (' ', '_') else "" for c in s]).replace(" ", "_")

    file_base = f"Resume_{sanitize(profile_name)}_{sanitize(company)}_{sanitize(role)}"
    tailored_pdf_filename = f"{file_base}.pdf"

    from pdf_generator import generate_pdf_bytes_from_string
    pdf_bytes = generate_pdf_bytes_from_string(tailored_resume)

    from fastapi import Response
    return Response(
        content=bytes(pdf_bytes),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename={tailored_pdf_filename}"
        }
    )


@app.post("/login")
async def login(credentials: dict):
    username = credentials.get("username")
    password = credentials.get("password")
    user = authenticate_user(username, password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    access_token = create_access_token(
        data={"sub": username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {"access_token": access_token, "token_type": "bearer"}

# --- Profile CRUD APIs ---

@app.get("/profiles")
async def api_list_profiles(user: dict = Depends(get_current_user)):
    return {"profiles": list_profiles()}

@app.post("/profiles")
async def api_create_or_update_profile(profile_id: str = Form(...), content: str = Form(...), user: dict = Depends(get_current_user)):
    create_or_update_profile(profile_id, content)
    return {"profile_id": profile_id}

@app.get("/profiles/{profile_id}")
async def api_get_profile(profile_id: str, user: dict = Depends(get_current_user)):
    try:
        content = load_resume(profile_id)
        return {"profile_id": profile_id, "content": content}
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=404)

@app.delete("/profiles/{profile_id}")
async def api_delete_profile(profile_id: str, user: dict = Depends(get_current_user)):
    delete_profile(profile_id)
    return {"result": "ok"}

# Example protected endpoint
@app.get("/me")
async def read_users_me(current_user: dict = Depends(get_current_user)):
    return {"username": current_user["username"]}
