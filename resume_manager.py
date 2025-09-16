"""
resume_manager.py - Simple multi-profile manager: 1 resume txt per candidate name
"""
import os

PROFILES_FOLDER = "profiles"

os.makedirs(PROFILES_FOLDER, exist_ok=True)

def resume_path(profile_id):
    """profile_id is usually a candidate name, used as 'filename.txt' inside profiles folder"""
    if not profile_id.endswith('.txt'):
        profile_id = f"{profile_id}.txt"
    return os.path.join(PROFILES_FOLDER, profile_id)

def list_profiles():
    txts = [f for f in os.listdir(PROFILES_FOLDER) if f.endswith('.txt')]
    return [{"id": str(idx), "name": f[:-4]} for idx, f in enumerate(txts)]

def create_or_update_profile(profile_id, content):
    path = resume_path(profile_id)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

def load_resume(profile_id):
    path = resume_path(profile_id)
    with open(path, encoding="utf-8") as f:
        return f.read()

def delete_profile(profile_id):
    path = resume_path(profile_id)
    if os.path.exists(path):
        os.remove(path)
