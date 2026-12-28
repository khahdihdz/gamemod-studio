from fastapi import FastAPI,UploadFile,File,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import uuid,json,shutil
from .config import settings
from .muse import translate_batch
app=FastAPI(title='GameMod Studio API',version='0.1.0')
app.add_middleware(CORSMiddleware,allow_origins=settings.origins,allow_methods=['*'],allow_headers=['*'])
root=settings.data_path/'projects'; root.mkdir(exist_ok=True)
def project(pid):
 p=(root/pid).resolve()
 if root.resolve() not in p.parents or not (p/'meta.json').exists(): raise HTTPException(404,'Không tìm thấy dự án')
 return p,json.loads((p/'meta.json').read_text())
@app.get('/api/health')
def health(): return {'ok':True,'service':'GameMod Studio','muse_configured':bool(settings.muse_api_key and settings.muse_model)}
@app.post('/api/projects')
async def upload(file:UploadFile=File(...)):
 name=Path(file.filename or 'upload.zip').name; ext=Path(name).suffix.lower()
 if ext not in {'.apk','.jar','.zip','.exe'}: raise HTTPException(415,'Chỉ nhận APK/JAR/ZIP/EXE')
 pid=uuid.uuid4().hex; p=root/pid; p.mkdir(); size=0
 try:
  with (p/name).open('wb') as out:
   while chunk:=await file.read(1024*1024):
    size+=len(chunk)
    if size>settings.max_upload_mb*1024*1024: raise HTTPException(413,'File vượt giới hạn')
    out.write(chunk)
  meta={'id':pid,'filename':name,'kind':ext[1:].upper(),'size':size,'status':'uploaded'};(p/'meta.json').write_text(json.dumps(meta));return meta
 except Exception: shutil.rmtree(p,ignore_errors=True);raise
@app.post('/api/projects/{pid}/analyze')
def analyze(pid:str):
 p,m=project(pid); src=p/m['filename']; work=p/'workspace'; work.mkdir(exist_ok=True)
 if m['kind']=='APK': raise HTTPException(501,'Cần cài Apktool adapter trên VPS để decode APK')
 if m['kind']=='EXE': return {'message':'EXE không được thực thi hoặc tự patch. Hãy upload thư mục Data/asset archive.'}
 try:
  with ZipFile(src) as z:
   total=0
   for i in z.infolist():
    n=i.filename.replace('\\','/')
    if n.startswith('/') or '..' in n.split('/'): raise ValueError('Path traversal trong archive')
    total+=i.file_size
    if total>1_000_000_000: raise ValueError('Archive quá lớn')
    if not i.is_dir():
     target=(work/n).resolve()
     if work.resolve() not in target.parents: raise ValueError('Path không hợp lệ')
     target.parent.mkdir(parents=True,exist_ok=True)
     with z.open(i) as a,target.open('wb') as b: shutil.copyfileobj(a,b)
 except Exception as e: raise HTTPException(400,str(e))
 m['workspace']='workspace';m['status']='analyzed';(p/'meta.json').write_text(json.dumps(m))
 return {'message':'Đã giải nén archive','files':sum(x.is_file() for x in work.rglob('*')),'text_files':sum(x.suffix.lower() in {'.txt','.json','.xml','.csv','.ini','.properties','.lang','.po'} for x in work.rglob('*'))}
@app.post('/api/projects/{pid}/translate')
async def translate(pid:str):
 p,m=project(pid)
 if not (p/'workspace').exists(): raise HTTPException(409,'Hãy phân tích trước')
 report=[]
 for f in (p/'workspace').rglob('*'):
  if not f.is_file() or f.suffix.lower() not in {'.txt','.json','.csv','.ini','.properties','.lang','.po'}: continue
  try:
   raw=f.read_text(encoding='utf-8'); lines=raw.splitlines(); idx=[i for i,s in enumerate(lines) if s.strip() and not s.lstrip().startswith(('#',';','//'))]
   for start in range(0,len(idx),20):
    batch=idx[start:start+20]; trans=await translate_batch([lines[i] for i in batch])
    for i,t in zip(batch,trans): lines[i]=t
   f.write_text('\n'.join(lines)+('\n' if raw.endswith('\n') else ''),encoding='utf-8'); report.append({'file':str(f.relative_to(p/'workspace')),'status':'translated','count':len(idx)})
  except Exception as e: report.append({'file':str(f.relative_to(p/'workspace')),'status':'error','error':str(e)[:200]})
 (p/'translation-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));return {'files':len(report),'report':report}
@app.get('/api/projects/{pid}/download')
def download(pid:str):
 p,m=project(pid); work=p/'workspace'
 if not work.exists(): raise HTTPException(409,'Chưa có workspace')
 out=p/'mod-output.zip'
 with ZipFile(out,'w',ZIP_DEFLATED) as z:
  for f in work.rglob('*'):
   if f.is_file(): z.write(f,f.relative_to(work).as_posix())
 return FileResponse(out,filename='gamemod-output.zip')
