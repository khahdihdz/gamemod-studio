import httpx,json
from .config import settings
SYSTEM='Translate game strings naturally into Vietnamese. Preserve placeholders, tags, variables, escape sequences and formatting tokens exactly. Return only JSON: {"translations":[...]} with same order and count.'
async def translate_batch(strings,target='Vietnamese',source='auto'):
 if not settings.muse_api_key: raise RuntimeError('MUSE_API_KEY chưa được cấu hình')
 if not settings.muse_model: raise RuntimeError('MUSE_MODEL chưa được cấu hình')
 payload={'model':settings.muse_model,'temperature':0.2,'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':json.dumps({'source':source,'target':target,'strings':strings},ensure_ascii=False)}]}
 async with httpx.AsyncClient(timeout=settings.muse_timeout) as c:
  r=await c.post(settings.muse_base_url.rstrip('/')+'/chat/completions',headers={'Authorization':'Bearer '+settings.muse_api_key},json=payload); r.raise_for_status(); data=r.json()
 content=data['choices'][0]['message']['content'].strip()
 if content.startswith('```'): content=content.split('\n',1)[-1].rsplit('```',1)[0]
 result=json.loads(content).get('translations')
 if not isinstance(result,list) or len(result)!=len(strings): raise ValueError('Muse2API trả về số chuỗi không khớp')
 return [str(x) for x in result]
