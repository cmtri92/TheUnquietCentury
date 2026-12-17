// ---------- loading: fetches every file, reports bytes, hands the game ready-to-use data ----------
// The offline build (tools/build_offline.py) defines PACK with the same files inside the page.
let MAPDATA,ASSETS,ART,MESH;
const FILES={map:'data/map.json',regions:'data/regions.json',models:'data/models.json',modelData:'data/model-data.json',color:'img/map/color.jpg',elev:'img/map/elev.jpg',night:'img/map/night.jpg'};
const PICS='art b_aa b_air b_civ b_fort b_hub b_infra b_mil b_pow b_well b_yard car esc faces fgt flags i_alarm i_bolt i_cash i_chip i_eye i_fist i_flag i_gear i_globe i_hands i_lab i_mand i_medal i_oil i_steel i_tower i_unity i_war ifv kit msl nuk s_air s_arms s_army s_build s_crash s_dip s_dis s_eco s_lab s_navy s_nuk s_pro s_spy s_title s_war s_world sam squad stk sub tank uav'.split(' ');
async function getFile(path,tick){
  if(typeof PACK!=='undefined'){const s=atob(PACK[path]),n=s.length,u=new Uint8Array(n);for(let i=0;i<n;i++)u[i]=s.charCodeAt(i);PACK[path]=null;tick(n);return u}
  for(let tries=0;;tries++){try{const r=await fetch(path);if(!r.ok)throw Error(`${path}: ${r.status}`);const u=new Uint8Array(await r.arrayBuffer());tick(u.length);return u}catch(e){if(tries>=2)throw Error(`could not load ${path}`);await new Promise(f=>setTimeout(f,500*(tries+1)))}}
}
async function loadGame(progress){
  let got=0;const tick=n=>{got+=n;progress(Math.min(1,got/TOTAL))};
  const text=u=>new TextDecoder().decode(u),url=(u,t)=>URL.createObjectURL(new Blob([u],{type:t}));
  const list=Object.entries(FILES).concat(PICS.map(p=>['pic:'+p,`img/${p}.webp`])),out={};
  let next=0;const worker=async()=>{while(next<list.length){const[k,p]=list[next++];out[k]=await getFile(p,tick)}};
  await Promise.all(Array.from({length:8},worker));
  const bytes=u=>{const s=atob(JSON.parse(text(u)).base64),n=s.length,b=new Uint8Array(n);for(let i=0;i<n;i++)b[i]=s.charCodeAt(i);return b};
  MAPDATA=JSON.parse(text(out.map));MESH={i:JSON.parse(text(out.models)),b:bytes(out.modelData)};
  ASSETS={ids:bytes(out.regions),color:url(out.color,'image/jpeg'),elev:url(out.elev,'image/jpeg'),night:url(out.night,'image/jpeg')};
  ART={};for(const p of PICS)ART[p]=url(out['pic:'+p],'image/webp');
}
const TOTAL=4023469;
