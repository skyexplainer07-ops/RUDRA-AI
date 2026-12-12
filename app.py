from pathlib import Path
from uuid import uuid4
import json, shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
ROOT=Path(__file__).resolve().parent
PROJECTS=ROOT/"data"/"projects"
PROJECTS.mkdir(parents=True,exist_ok=True)
app=FastAPI(title="RUDRA AI Cloud API",version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_methods=["*"],allow_headers=["*"])
class ProjectIn(BaseModel): name:str=Field(min_length=1,max_length=80)
class SettingsIn(BaseModel): mode:str="both"; style:str="balanced"
@app.get("/")
def home(): return {"app":"RUDRA AI","status":"running"}
@app.get("/health")
def health(): return {"status":"ok","version":"0.1.0"}
@app.post("/projects")
def create(p:ProjectIn):
 pid=str(uuid4()); folder=PROJECTS/pid; (folder/"assets").mkdir(parents=True)
 data={"project_id":pid,"name":p.name,"status":"created","assets":[],"settings":{}}
 (folder/"project.json").write_text(json.dumps(data,indent=2)); return data
@app.post("/projects/{pid}/upload")
async def upload(pid:str,kind:str="episode",file:UploadFile=File(...)):
 folder=PROJECTS/pid; meta=folder/"project.json"
 if not meta.exists(): raise HTTPException(404,"Project not found")
 suffix=Path(file.filename or "").suffix.lower()
 if suffix not in {".mp4",".mkv",".mov",".webm",".mp3",".wav",".m4a",".aac"}: raise HTTPException(400,"Unsupported file type")
 stored=uuid4().hex+suffix
 with (folder/"assets"/stored).open("wb") as out: shutil.copyfileobj(file.file,out)
 data=json.loads(meta.read_text()); data["assets"].append({"kind":kind,"filename":file.filename,"stored_as":stored})
 meta.write_text(json.dumps(data,indent=2)); return {"kind":kind,"filename":file.filename,"stored_as":stored}
@app.post("/projects/{pid}/settings")
def settings(pid:str,p:SettingsIn):
 meta=PROJECTS/pid/"project.json"
 if not meta.exists(): raise HTTPException(404,"Project not found")
 data=json.loads(meta.read_text()); data["settings"]=p.model_dump(); meta.write_text(json.dumps(data,indent=2)); return {"status":"saved","settings":data["settings"]}
@app.get("/projects/{pid}")
def get_project(pid:str):
 meta=PROJECTS/pid/"project.json"
 if not meta.exists(): raise HTTPException(404,"Project not found")
 return json.loads(meta.read_text())
