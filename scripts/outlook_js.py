# Génère le JavaScript à exécuter dans l'onglet Outlook Web (outlook.cloud.microsoft / outlook.office.com), interface en français.
# Usage : python3 -I outlook_js.py CAMPAGNE installer      -> _research/outlook_installer.js (modèles + fonctions + champ proxy)
#         python3 -I outlook_js.py CAMPAGNE lot 1-40       -> _research/outlook_lot.js (adresses du lot)
# Les fonctions sont posées sur window (pas d'eval) : relancer l'installateur après tout rechargement d'Outlook.
# Séquence par mail (browser_batch) : file_upload [CV, LM] sur « CS proxy upload » ; clic « Nouveau message » ; wait 3 ;
#   javascript `csTo()` ; type "email;" ; javascript `await csGo('N')`  -> « SENT N email » ou erreur STOP.
# La CSP d'Outlook bloque eval : coller le contenu des .js directement dans javascript_tool.
# outlook_lot.js a 2 lignes : la ligne 1 seule contient window.CSQ (ne jamais faire JSON.parse du fichier entier).
# Voir references/envoi_outlook.md.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import campagne, de, mail, nums

FUNCS = r"""
window.csRoot=()=>{const s=[...document.querySelectorAll('input[aria-label="Objet"]')].filter(i=>i.offsetParent).pop(); if(!s) return null;
 let p=s; while(p&&!p.querySelector('[contenteditable=true][aria-label="Corps du message"]')) p=p.parentElement; return p&&{root:p,subj:s};};
window.csTo=()=>{const c=csRoot(); if(!c) return 'NO COMPOSE'; const t=[...c.root.querySelectorAll('[contenteditable=true][aria-label="À"]')].pop(); if(!t) return 'NO TO';
 t.focus(); return document.activeElement===t?'TO OK':'TO NOFOCUS';};
window.csRcpt=(c)=>{const t=[...c.root.querySelectorAll('[contenteditable=true][aria-label="À"]')].pop(); const cc=[...c.root.querySelectorAll('[contenteditable=true][aria-label="Cc"]')].pop();
 const get=e=>e?[...new Set([...e.querySelectorAll('span[title*="@"],span[aria-label*="@"]')].map(x=>(x.title||x.getAttribute('aria-label')).trim().toLowerCase()))]:[];
 return {to:get(t), cc:get(cc)};};
window.csAtt=(c)=>[...new Set([...c.root.querySelectorAll('[title$=".pdf"],[aria-label*=".pdf"]')].map(e=>(e.title||e.getAttribute('aria-label')).match(/[\w.-]+\.pdf/)?.[0]).filter(Boolean))];
window.csGo=async(n)=>{const sl=ms=>new Promise(r=>setTimeout(r,ms)); const T=window.CST, Q=window.CSQ; if(!Q||!Q[n]) throw new Error('STOP pas de n '+n);
 const [em,deX,v]=Q[n]; const c=csRoot(); if(!c) throw new Error('STOP NO COMPOSE');
 // destinataire
 let r; for(let i=0;i<20;i++){ r=csRcpt(c); if(r.to.length) break; await sl(250);} if(r.to.length!==1||r.to[0]!==em||r.cc.length) throw new Error('STOP DEST '+JSON.stringify(r)+' / '+em);
 // objet
 c.subj.focus(); c.subj.select(); document.execCommand('insertText',false,T.OB[v]); if(c.subj.value!==T.OB[v]) throw new Error('STOP SUBJ');
 // corps
 const b=c.root.querySelector('[contenteditable=true][aria-label="Corps du message"]'); b.focus(); const sel=getSelection(); sel.selectAllChildren(b);
 document.execCommand('insertText',false,T.BODY[v].split('{{DE}}').join(deX)); await sl(300);
 if(!b.innerText.includes(deX)||!b.innerText.includes(T.SIG)) throw new Error('STOP BODY');
 // pièces jointes : copie du champ proxy vers le champ de fichier Outlook
 const p=document.getElementById('csproxy'); if(!p||p.files.length!==2) throw new Error('STOP PROXY '+(p&&p.files.length));
 const names=[...p.files].map(f=>f.name); const lm='LM_'+T.SLUG+'_'+String(n).padStart(3,'0')+'_'; if(!names.some(x=>x.startsWith(lm))) throw new Error('STOP ATT MISMATCH '+names);
 const fi=[...document.querySelectorAll('input[type=file]')].filter(i=>i.id!=='csproxy'&&!/image/.test(i.accept||'')); if(!fi.length) throw new Error('STOP NO FILE INPUT');
 const dt=new DataTransfer(); [...p.files].forEach(f=>dt.items.add(f)); fi[0].files=dt.files; fi[0].dispatchEvent(new Event('change',{bubbles:true}));
 let a=[]; for(let i=0;i<60;i++){ await sl(500); a=csAtt(c); const up=/Chargement|Téléchargement en cours|Importation/i.test(c.root.innerText); if(names.every(x=>a.includes(x))&&!up) break; }
 if(!names.every(x=>a.includes(x))||a.length!==2) throw new Error('STOP ATT '+a.join('+'));
 r=csRcpt(c); if(r.to.length!==1||r.to[0]!==em||r.cc.length) throw new Error('STOP DEST2 '+JSON.stringify(r));
 if(window.CSDRY) return 'DRY OK '+n+' '+em+' '+a.join('+');
 await sl(4000); // laisse Outlook finir l'import des pièces jointes
 return await csSend(c,n,em);};
// Envoi : clique « Envoyer » ; si Outlook affiche « Veuillez attendre... » (pièces jointes encore en cours), clique OK et réessaie.
window.csSend=async(c,n,em)=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));
 for(let k=0;k<8;k++){ const s=[...c.root.querySelectorAll('button')].find(x=>/^Envoyer/.test(x.getAttribute('aria-label')||x.title||'')||x.innerText.trim()==='Envoyer'); if(!s) throw new Error('STOP NO SEND BTN');
  s.click(); for(let i=0;i<20;i++){ await sl(500);
   const d=[...document.querySelectorAll('[role=dialog],[role=alertdialog]')].find(x=>/Veuillez attendre/i.test(x.innerText));
   if(d){ const ok=[...d.querySelectorAll('button')].find(b=>/^OK$/i.test(b.innerText.trim())); ok&&ok.click(); await sl(3000); break; }
   if(!document.body.contains(c.subj)||!c.subj.offsetParent){ await sl(2500); return 'SENT '+n+' '+em; } } }
 throw new Error('STOP NOT SENT '+n);};
"""

D, P = campagne(sys.argv)
R = os.path.join(D, "_research")
if sys.argv[2] == "installer":
    T = {"OB": {}, "BODY": {}, "SLUG": P["slug"], "SIG": P["mail"]["signature"].split("\n")[0]}
    for v in P["variantes"]:
        ob, corps = mail(P, v, "XXENTXX")
        T["OB"][v] = ob; T["BODY"][v] = corps.replace(de("XXENTXX", P), "{{DE}}")
    js = (f"window.CST={json.dumps(T, ensure_ascii=False)};\n" + FUNCS +
          "document.getElementById('csproxy')?.remove(); const p=document.createElement('input'); p.type='file'; p.multiple=true; p.id='csproxy';\n"
          "p.setAttribute('aria-label','CS proxy upload'); p.style.cssText='position:fixed;bottom:0;left:0;width:120px;height:20px;z-index:99999;opacity:0.3';\n"
          "document.body.appendChild(p); window.CSDRY=true; 'installé (DRY=true) : '+Object.keys(window.CST.OB).join(',')")
    out = os.path.join(R, "outlook_installer.js")
else:
    Q = json.load(open(os.path.join(R, "file_envoi.json")))
    sel = {str(n): Q[str(n)] for n in sorted(nums(sys.argv[3:])) if str(n) in Q}
    js = f"window.CSQ={json.dumps(sel, ensure_ascii=False, separators=(',', ':'))};\nObject.keys(window.CSQ).length+' adresses chargées'"
    out = os.path.join(R, "outlook_lot.js")
open(out, "w", encoding="utf-8").write(js)
print(out, len(js), "caractères")
