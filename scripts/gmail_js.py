# Génère le JavaScript à exécuter dans l'onglet Gmail (outil javascript_tool de Claude in Chrome).
# Usage : python3 -I gmail_js.py CAMPAGNE installer        -> _research/gmail_installer.js (modèles + fonctions + champ proxy)
#         python3 -I gmail_js.py CAMPAGNE lot 325-340      -> _research/gmail_lot.js (adresses du lot)
# Chaque fichier se colle tel quel dans javascript_tool ; il renvoie un court texte de contrôle.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import campagne, clean, de, mail, nums

BODY = 'div[aria-label="Message Body"],div[aria-label="Corps du message"],div[g_editable="true"][role="textbox"]'

FILL = r"""(()=>{const T=JSON.parse(localStorage.CS_T), Q=JSON.parse(localStorage.CS_Q), n=window.CSN; if(!Q[n]) return 'DIALOGS pas de n '+n; const [em,de,v]=Q[n];
const dl=[...document.querySelectorAll('div[role=dialog]')].filter(d=>d.querySelector('input[name=subjectbox]')); if(dl.length!==1) return 'DIALOGS '+dl.length;
const d=dl[0]; const s=d.querySelector('input[name=subjectbox]'); s.focus(); s.value=T.OB[v]; s.dispatchEvent(new Event('input',{bubbles:true}));
const body=T.BODY[v].split('{{DE}}').join(de); const b=d.querySelector('__BODY__'); if(!b) return 'DIALOGS pas de corps';
b.replaceChildren(...body.split('\n').map(l=>{const x=document.createElement('div'); if(l) x.textContent=l; else x.appendChild(document.createElement('br')); return x;}));
b.dispatchEvent(new Event('input',{bubbles:true})); const f=d.querySelector('input[type=file]'); if(f) f.setAttribute('aria-label','CSATT'+n);
return n+' '+v+' file='+!!f;})()""".replace("__BODY__", BODY)

ATT = r"""(()=>{const p=document.getElementById('csproxy'); if(!p) return 'NO PROXY'; const n=window.CSN;
const d=[...document.querySelectorAll('div[role=dialog]')].find(x=>x.querySelector('input[aria-label="CSATT'+n+'"]')); if(!d) return 'NO DLG';
const t=d.querySelector('input[aria-label="CSATT'+n+'"]'); const dt=new DataTransfer(); [...p.files].forEach(f=>dt.items.add(f)); t.files=dt.files;
t.dispatchEvent(new Event('change',{bubbles:true})); return 'att '+[...p.files].map(f=>f.name).join('+');})()"""

SEND = r"""(async()=>{const T=JSON.parse(localStorage.CS_T), Q=JSON.parse(localStorage.CS_Q), n=window.CSN, [em,de,v]=Q[n];
const d=[...document.querySelectorAll('div[role=dialog]')].find(x=>x.querySelector('__BODY__')?.innerText.includes(de)); if(!d) return 'NO DIALOG '+n;
let to=[]; for(let i=0;i<20;i++){ to=[...new Set([...d.querySelectorAll('[email],[data-hovercard-id]')].map(e=>(e.getAttribute('email')||e.getAttribute('data-hovercard-id')).toLowerCase()).filter(x=>x.includes('@')))]; if(to.length) break; await new Promise(r=>setTimeout(r,300)); }
if(to.length!==1||to[0]!==em) return 'BAD TO '+to.join(','); if(d.querySelector('input[name=subjectbox]').value!==T.OB[v]) return 'BAD SUBJ';
let att=0; for(let i=0;i<40;i++){ att=new Set([...d.querySelectorAll('a[href*="attid"]')].map(a=>a.href.match(/attid=([^&]+)/)?.[1])).size;
const up=/Uploading|Chargement|Importation/.test(d.innerText); if(att>=2&&!up) break; await new Promise(r=>setTimeout(r,500)); } if(att!==2) return 'ATT '+att;
if(window.CSDRY) return 'DRY OK '+n+' '+em;
const s=[...d.querySelectorAll('div[role=button]')].find(b=>/^(Send|Envoyer)/.test(b.getAttribute('aria-label')||b.getAttribute('data-tooltip')||'')); if(!s) return 'NO SEND BTN';
s.click(); for(let i=0;i<30;i++){ await new Promise(r=>setTimeout(r,500)); if(/Message sent|Message envoyé/.test(document.body.innerText)) return 'SENT '+n+' '+em; } return 'NO TOAST '+n;})()""".replace("__BODY__", BODY)

TO = r"""(()=>{const d=[...document.querySelectorAll('div[role=dialog]')].filter(x=>x.querySelector('input[name=subjectbox]')).pop(); if(!d) return 'NO DLG';
const i=d.querySelector('input[aria-label="To recipients"],input[aria-label="À"],input[aria-label="Destinataires"],input[role=combobox]'); if(!i) return 'NO TO'; i.focus(); return 'TO OK'})()"""

GO = r"""(async()=>{const f1=eval(localStorage.CS_FILL); if(/^DIALOGS/.test(f1)) throw new Error('STOP FILL '+f1); const a1=eval(localStorage.CS_ATT);
const want=JSON.parse(localStorage.CS_Q)[window.CSN][0]; const d=[...document.querySelectorAll('div[role=dialog]')].pop();
const c=[...new Set([...d.querySelectorAll('[data-hovercard-id]')].map(e=>e.getAttribute('data-hovercard-id').toLowerCase()))];
if(c.length!==1||c[0]!==want) throw new Error('STOP DEST '+c+' / '+want);
const r=a1.includes('LM___SLUG___'+String(window.CSN).padStart(3,'0')+'_')?await eval(localStorage.CS_SEND):'ATT MISMATCH '+a1;
if(!/^(SENT|DRY OK)/.test(String(r))) throw new Error('STOP '+r); await new Promise(s=>setTimeout(s,3000)); return r})()"""

D, P = campagne(sys.argv)
R = os.path.join(D, "_research")
if sys.argv[2] == "installer":
    T = {"OB": {}, "BODY": {}}
    for v in P["variantes"]:
        ob, corps = mail(P, v, "XXENTXX")
        T["OB"][v] = ob; T["BODY"][v] = corps.replace(de("XXENTXX", P), "{{DE}}")
    js = (f"localStorage.CS_T={json.dumps(json.dumps(T, ensure_ascii=False), ensure_ascii=False)};\n"
          f"localStorage.CS_FILL={json.dumps(FILL, ensure_ascii=False)};\n"
          f"localStorage.CS_ATT={json.dumps(ATT)};\n"
          f"localStorage.CS_SEND={json.dumps(SEND, ensure_ascii=False)};\n"
          f"localStorage.CS_TO={json.dumps(TO, ensure_ascii=False)};\n"
          f"localStorage.CS_GO={json.dumps(GO.replace('__SLUG__', P['slug']))};\n"
          "document.getElementById('csproxy')?.remove(); const p=document.createElement('input'); p.type='file'; p.multiple=true; p.id='csproxy';\n"
          "p.setAttribute('aria-label','CS proxy upload'); p.style.cssText='position:fixed;bottom:0;left:0;width:120px;height:20px;z-index:99999;opacity:0.3';\n"
          "document.body.appendChild(p); window.CSDRY=false; 'installé : '+Object.keys(JSON.parse(localStorage.CS_T).OB).join(',')")
    out = os.path.join(R, "gmail_installer.js")
else:
    Q = json.load(open(os.path.join(R, "file_envoi.json")))
    sel = {str(n): Q[str(n)] for n in sorted(nums(sys.argv[3:])) if str(n) in Q}
    js = (f"const N={json.dumps(sel, ensure_ascii=False, separators=(',', ':'))};\n"
          "localStorage.CS_Q=JSON.stringify(N); Object.keys(N).length+' adresses chargées'")
    out = os.path.join(R, "gmail_lot.js")
open(out, "w", encoding="utf-8").write(js)
print(out, len(js), "caractères")
