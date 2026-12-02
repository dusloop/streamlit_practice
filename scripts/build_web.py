"""Package the same Python app for browser execution with Stlite."""
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
dist=root/'dist'
dist.mkdir(exist_ok=True)
payload={"entrypoint":"app.py","requirements":["plotly==6.3.0"],
         "files":{name:(root/name).read_text() for name in ['app.py','models.py','content.py']},
         "streamlitConfig":{"theme.base":"light","theme.primaryColor":"#087F72",
                            "theme.backgroundColor":"#FAFCFC","theme.secondaryBackgroundColor":"#EDF4F3",
                            "theme.textColor":"#172D35","client.toolbarMode":"viewer",
                            "browser.gatherUsageStats":False}}
(dist/'app-config.json').write_text(json.dumps(payload,ensure_ascii=False),encoding='utf-8')
(dist/'index.html').write_text('''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>걸음의 에너지 | 우로보로스</title>
<meta name="description" content="에너지 하베스팅 신발 탐구. 발전량과 설계 기준을 직접 바꾸어 보는 인터랙티브 실험실.">
<meta name="theme-color" content="#087f72">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%23087f72'/%3E%3Cpath d='M37 7 16 36h14l-3 21 22-31H35z' fill='white'/%3E%3C/svg%3E">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@stlite/browser@0.85.1/build/stlite.css">
<style>body{margin:0;background:#fafcfc;color:#172d35;font:16px/1.7 system-ui,sans-serif}#loading{max-width:720px;margin:7vh auto;padding:32px}#loading h1{letter-spacing:-.04em}#loading p{color:#516c72}button{font:inherit;padding:8px 18px;border:1px solid #087f72;background:white;border-radius:8px;cursor:pointer}#error{color:#9b2727}noscript{display:block;padding:2rem}</style></head>
<body><noscript>이 앱을 사용하려면 브라우저에서 JavaScript를 허용해 주세요.</noscript>
<div id="loading" role="status"><p>OUROBOROS / BIG IDEA</p><h1>걸음의 에너지</h1><p id="message">실험실을 준비하고 있어요. 처음 접속할 때는 잠시 시간이 걸릴 수 있어요.</p><p id="error" hidden>앱을 불러오지 못했어요. 인터넷 연결을 확인하고 다시 시도해 주세요.</p><button id="retry" hidden>새로고침</button></div>
<main id="root"></main><script type="module" src="./boot.js"></script></body></html>''',encoding='utf-8')
(dist/'boot.js').write_text('''const loading=document.querySelector('#loading');
document.querySelector('#retry').addEventListener('click',()=>location.reload());
const observer=new MutationObserver(()=>{if(document.querySelector('#root').children.length){loading.hidden=true;observer.disconnect();}});
observer.observe(document.querySelector('#root'),{childList:true});
try{
 const response=await fetch('./app-config.json');
 if(!response.ok)throw new Error('Application configuration unavailable');
 const config=await response.json();
 const {mount}=await import('https://cdn.jsdelivr.net/npm/@stlite/browser@0.85.1/build/stlite.js');
 mount(config,document.querySelector('#root'));
}catch(error){observer.disconnect();loading.hidden=false;document.querySelector('#message').hidden=true;document.querySelector('#error').hidden=false;document.querySelector('#retry').hidden=false;console.error(error);}
''',encoding='utf-8')
print('Built dist with app.py and models.py; source content preserved.')

# Also support GitHub Pages: main branch, repository root.
for name in ("index.html", "boot.js", "app-config.json"):
    (root/name).write_bytes((dist/name).read_bytes())
(root/".nojekyll").touch()
