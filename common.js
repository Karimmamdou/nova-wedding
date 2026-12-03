const DB_NAME='novaWeddingV2Assets', STORE='assets';
function openDB(){return new Promise((resolve,reject)=>{let r=indexedDB.open(DB_NAME,1);r.onupgradeneeded=()=>r.result.createObjectStore(STORE,{keyPath:'id'});r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)})}
async function putAsset(file,kind='image'){let db=await openDB(),id='asset_'+Date.now()+'_'+Math.random().toString(36).slice(2,7);return new Promise((resolve,reject)=>{let tx=db.transaction(STORE,'readwrite');tx.objectStore(STORE).put({id,name:file.name,type:file.type,kind,blob:file,created:new Date().toISOString()});tx.oncomplete=()=>resolve(id);tx.onerror=()=>reject(tx.error)})}
async function getAsset(id){if(!id)return null;let db=await openDB();return new Promise((resolve,reject)=>{let r=db.transaction(STORE).objectStore(STORE).get(id);r.onsuccess=()=>resolve(r.result||null);r.onerror=()=>reject(r.error)})}
async function listAssets(kind){let db=await openDB();return new Promise((resolve,reject)=>{let r=db.transaction(STORE).objectStore(STORE).getAll();r.onsuccess=()=>resolve((r.result||[]).filter(x=>!kind||x.kind===kind));r.onerror=()=>reject(r.error)})}
async function deleteAsset(id){let db=await openDB();return new Promise((resolve,reject)=>{let tx=db.transaction(STORE,'readwrite');tx.objectStore(STORE).delete(id);tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error)})}
function readProjects(){return JSON.parse(localStorage.getItem('nova_wedding_projects_v2')||'[]')}
function writeProjects(a){localStorage.setItem('nova_wedding_projects_v2',JSON.stringify(a))}
function getProject(){let id=new URLSearchParams(location.search).get('id');let p=readProjects().find(x=>x.id===id);if(!p){alert('الدعوة غير موجودة');location.href='index.html'}return p}
function updateProject(p){let a=readProjects(),i=a.findIndex(x=>x.id===p.id);if(i>=0)a[i]=p;writeProjects(a)}
function escHtml(s){return String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function assetURL(asset){return asset?URL.createObjectURL(asset.blob):''}