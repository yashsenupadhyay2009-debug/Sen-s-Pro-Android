(() => {
'use strict';
const $=id=>document.getElementById(id);
const home=$('homeScreen'), editor=$('editorScreen'), grid=$('grid'), viewport=$('gridViewport');
const state={cells:{},selected:'A1',rows:100,cols:26,name:'Untitled Spreadsheet',filename:null,renderedRows:0,renderedCols:0};
const letters=n=>{let s='';while(n){n--;s=String.fromCharCode(65+n%26)+s;n=Math.floor(n/26)}return s};
const address=(r,c)=>letters(c)+r;
const parseAddress=a=>{const m=/^([A-Z]+)([1-9]\d*)$/.exec(a);if(!m)return null;let c=0;for(const ch of m[1])c=c*26+ch.charCodeAt(0)-64;return {r:+m[2],c}};
function toast(msg){const t=$('toast');t.textContent=msg;t.classList.add('show');clearTimeout(toast.timer);toast.timer=setTimeout(()=>t.classList.remove('show'),2300)}
function showHome(){home.classList.remove('hidden');editor.classList.add('hidden')}
function showEditor(){home.classList.add('hidden');editor.classList.remove('hidden');$('sheetName').value=state.name;renderGrid(true);selectCell(state.selected);}
function newSheet(){state.cells={};state.selected='A1';state.rows=100;state.cols=26;state.name='Untitled Spreadsheet';state.filename=null;$('saveState').textContent='Not saved';showEditor();toast('New spreadsheet created')}
function renderGrid(reset=false){if(reset){grid.innerHTML='';state.renderedRows=0;state.renderedCols=0;grid.style.setProperty('--cols',state.cols);}
 const targetRows=Math.min(state.rows,state.renderedRows+40), targetCols=state.cols;
 if(state.renderedCols===0){const corner=document.createElement('div');corner.className='cell header corner';corner.textContent='#';grid.append(corner);for(let c=1;c<=targetCols;c++){const h=document.createElement('div');h.className='cell header';h.dataset.col=c;h.textContent=letters(c);grid.append(h)}state.renderedCols=targetCols;}
 // Rebuild rows when columns grow so every row has matching cells.
 if(targetCols>state.renderedCols){state.renderedCols=targetCols;grid.innerHTML='';state.renderedRows=0;const corner=document.createElement('div');corner.className='cell header corner';corner.textContent='#';grid.append(corner);for(let c=1;c<=state.renderedCols;c++){const h=document.createElement('div');h.className='cell header';h.textContent=letters(c);grid.append(h)}}
 for(let r=state.renderedRows+1;r<=targetRows;r++){const rh=document.createElement('div');rh.className='cell rowhead';rh.textContent=r;grid.append(rh);for(let c=1;c<=state.renderedCols;c++){const a=address(r,c),el=document.createElement('div');el.className='cell';el.dataset.address=a;el.textContent=state.cells[a]||'';el.title=el.textContent;grid.append(el)}}state.renderedRows=targetRows;
 grid.style.setProperty('--cols',state.renderedCols);$('gridStatus').textContent=`Showing ${state.renderedRows} rows × ${state.renderedCols} columns. Scroll to extend.`;updateCount();}
function ensureVisibleCell(a){const p=parseAddress(a);if(!p)return;while(state.rows<p.r)state.rows+=100;while(state.cols<p.c)state.cols+=10; if(p.r>state.renderedRows||p.c>state.renderedCols)renderGrid(true);}
function selectCell(a){ensureVisibleCell(a);state.selected=a;$('cellAddress').textContent=a;$('cellValue').value=state.cells[a]||'';grid.querySelectorAll('.cell.selected').forEach(x=>x.classList.remove('selected'));const el=grid.querySelector(`[data-address="${a}"]`);if(el){el.classList.add('selected');el.scrollIntoView({block:'nearest',inline:'nearest'})}}
function applyCell(){const v=$('cellValue').value,a=state.selected;if(v.trim())state.cells[a]=v;else delete state.cells[a];const el=grid.querySelector(`[data-address="${a}"]`);if(el){el.textContent=v;el.title=v}updateCount();$('saveState').textContent='Unsaved changes'}
function updateCount(){$('cellCount').textContent=Object.keys(state.cells).length+' filled cells'}
function makeDocument(){return {format:'senpro',version:1,name:state.name.trim()||'Untitled Spreadsheet',modified:new Date().toISOString(),sheets:[{name:'Sheet1',cells:state.cells}]}}
function safeFilename(n){return (n||'Untitled Spreadsheet').replace(/[^\p{L}\p{N} _-]/gu,'').trim()||'Untitled Spreadsheet'}
function saveFile(){applyCell();state.name=$('sheetName').value.trim()||'Untitled Spreadsheet';const doc=makeDocument(),blob=new Blob([JSON.stringify(doc,null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=safeFilename(state.name)+'.senpro';a.click();URL.revokeObjectURL(url);state.filename=a.download;$('saveState').textContent='Exported';localStorage.setItem('senspro:last',JSON.stringify(doc));toast('Spreadsheet exported as .senpro')}
function validateDoc(doc){if(!doc||doc.format!=='senpro'||doc.version!==1||!Array.isArray(doc.sheets)||!doc.sheets.length||!doc.sheets[0].cells||typeof doc.sheets[0].cells!=='object'||Array.isArray(doc.sheets[0].cells))throw Error('This is not a valid Sen\'s Pro version 1 file.');const cells={};for(const [a,v] of Object.entries(doc.sheets[0].cells)){if(!parseAddress(a)||typeof v!=='string')throw Error('Invalid cell data in file.');cells[a]=v}return cells}
async function openFile(file){try{if(file.size>5*1024*1024)throw Error('File is larger than 5 MB.');const doc=JSON.parse(await file.text());state.cells=validateDoc(doc);state.name=doc.name||file.name.replace(/\.senpro$/i,'');state.filename=file.name;state.selected='A1';state.rows=Math.max(100,...Object.keys(state.cells).map(a=>parseAddress(a).r));state.cols=Math.max(26,...Object.keys(state.cells).map(a=>parseAddress(a).c));$('saveState').textContent='Opened';showEditor();toast('Spreadsheet opened')}catch(e){toast(e.message||'Could not open file')}}
async function shareFile(){applyCell();const doc=makeDocument(),file=new File([JSON.stringify(doc,null,2)],safeFilename(state.name)+'.senpro',{type:'application/json'});if(navigator.canShare&&navigator.canShare({files:[file]})&&navigator.share){try{await navigator.share({title:"Sen's Pro spreadsheet",files:[file]})}catch(e){if(e.name!=='AbortError')toast('Sharing failed: '+e.message)}}else{saveFile();toast('File exported. Attach it in your sharing app.')}}
function addRows(){state.rows+=100;toast('100 more rows added')}
function addCols(){state.cols+=10;renderGrid(true);toast('10 more columns added')}
$('homeBtn').onclick=showHome;$('newBtn').onclick=newSheet;$('homeNewBtn').onclick=newSheet;$('openBtn').onclick=()=>$('fileInput').click();$('homeOpenBtn').onclick=()=>$('fileInput').click();$('saveBtn').onclick=saveFile;$('shareBtn').onclick=shareFile;$('applyBtn').onclick=applyCell;$('addRowsBtn').onclick=addRows;$('addColsBtn').onclick=addCols;$('fileInput').onchange=e=>{const f=e.target.files[0];if(f)openFile(f);e.target.value=''};$('sheetName').oninput=()=>{state.name=$('sheetName').value;$('saveState').textContent='Unsaved changes'};
$('cellValue').addEventListener('keydown',e=>{if(e.key==='Enter'){applyCell();const p=parseAddress(state.selected);selectCell(address(p.r+1,p.c))}});
grid.addEventListener('click',e=>{const el=e.target.closest('[data-address]');if(el)selectCell(el.dataset.address)});
viewport.addEventListener('scroll',()=>{if(viewport.scrollTop+viewport.clientHeight>=viewport.scrollHeight-250){if(state.renderedRows>=state.rows)state.rows+=100;renderGrid()}});
viewport.addEventListener('scroll',()=>{if(viewport.scrollLeft+viewport.clientWidth>=viewport.scrollWidth-250){state.cols+=10;const left=viewport.scrollLeft;renderGrid(true);viewport.scrollLeft=left}});
// Grow the logical grid automatically when the user reaches its current edge.
const observer=new IntersectionObserver(()=>{},{}); // no-op observer: scrolling drives incremental extension.
if('serviceWorker'in navigator&&location.protocol!=='file:')navigator.serviceWorker.register('./service-worker.js').catch(()=>{});
async function receiveSharedFile(){if(new URLSearchParams(location.search).get('shared')!=='1')return;try{const response=await fetch('./__incoming_senpro__');if(!response.ok)throw Error('No shared file was found.');const blob=await response.blob();const name=decodeURIComponent(response.headers.get('X-File-Name')||'Shared.senpro');const file=new File([blob],name);await openFile(file);const cache=await caches.open('senspro-v2');await cache.delete('./__incoming_senpro__');history.replaceState({},'',location.pathname)}catch(e){toast(e.message||'Could not import shared file')}}
showHome();receiveSharedFile();
})();
