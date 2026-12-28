from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
class Settings(BaseSettings):
 model_config=SettingsConfigDict(env_file='.env',extra='ignore')
 data_dir:str='./data'; max_upload_mb:int=300
 cors_origins:str='http://localhost:5500'
 muse_base_url:str='https://museapi.salehot.io.vn/v1'; muse_api_key:str=''; muse_model:str=''; muse_timeout:int=120
 @property
 def origins(self): return [x.strip() for x in self.cors_origins.split(',') if x.strip()]
 @property
 def data_path(self):
  p=Path(self.data_dir).resolve(); p.mkdir(parents=True,exist_ok=True); return p
settings=Settings()
