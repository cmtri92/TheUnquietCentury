// ---------- cheat screen: opened from the menu, or with the C key ----------
const CHA={cash:'i_cash',mand:'i_mand',men:'squad',fuel:'i_oil',mat:'i_steel',arms:'kit',god:'i_medal',infra:'b_fort',fast:'ifv',build:'b_civ',res:'i_lab',turbo:'i_bolt',loyal:'i_unity',fog:'i_eye',calm:'i_hands'};
const GFA={army:'tank',navy:'car',land:'b_infra',tech:'i_chip',win:'i_flag'};
const CHG=[['Resources',['cash','mand','men','fuel','mat','arms']],['War',['god','infra','fast']],['Speed',['build','res','turbo']],['Nation and world',['loyal','fog','calm']]];
PN.cheat='Cheats';HDR.cheat='crash';
const allOn=()=>Object.keys(CHEATS).every(k=>cheat(k));
P_.cheat=()=>`<section><button class="act wide" data-a="chall">${allOn()?'Turn everything off':'Turn everything on'}</button></section>`
  +CHG.map(([n,l])=>`<section><h3>${n}</h3><div class="tg3">${l.map(k=>tile('x',k,CHA[k],CHEATS[k][0],{a:'cheat',c:cheat(k)?'gold':'',x:cheat(k)?'<em>On</em>':''})).join('')}</div></section>`).join('')
  +`<section><h3>One tap</h3><div class="tg3">${Object.keys(GIFTS).map(k=>tile('x',k,GFA[k],GIFTS[k][0],{a:'gift',dis:k==='win'&&!EN[G.me].size})).join('')}</div></section>`;
ACT.cheat=k=>{const on=!cheat(k);setCheat(k,on);refs();toast(on?CHEATS[k][1]:`${CHEATS[k][0]} off`)};
ACT.chall=()=>{const on=!allOn();for(const k in CHEATS)setCheat(k,on);refs();toast(on?'All cheats on':'All cheats off')};
ACT.gift=(k,c)=>toast(GIFTS[k][2](c));
const _menuC=P_.menu;P_.menu=()=>`<section><button class="act wide" data-a="chopen">${A('i_medal')} Cheats</button></section>`+_menuC();
ACT.chopen=()=>open_('cheat');
const _refC=refresh;refresh=()=>{if(G&&!GX.menu&&G.cht)topUp();_refC()};
