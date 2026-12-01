// Test of index.html against the reference model in Python (reference/model_v14.py).
// Run from the repository root:  node tests/test_page.js   (needs Node.js and Playwright with Chromium)
const { chromium } = require('playwright'); const fs=require('fs'); const path=require('path');
const OUT=path.join(__dirname,'out'); fs.mkdirSync(OUT,{recursive:true});
(async () => {
  const b = await chromium.launch(); const errs = []; const exp=JSON.parse(fs.readFileSync(require('path').join(__dirname,'v14_expected.json')));
  for (const [name, vp] of [['desktop',{width:900,height:1400}],['mobile',{width:390,height:844}]]) {
    const ctx = await b.newContext({ viewport: vp, deviceScaleFactor: 1, acceptDownloads:true });
    const p = await ctx.newPage();
    p.on('console', m => { if (m.type()==='error') errs.push(name+': '+m.text()); });
    p.on('pageerror', e => errs.push(name+' pageerror: '+e.message));
    await p.goto('file://' + require('path').resolve(__dirname,'..','index.html'));
    if(name==='desktop'){
      // 1. every drug against the Python model (fat 54 kg adipose, fat -33.9%, lean -10.9%)
      const got = await p.evaluate(()=>{ const ag=AGENTS.find(a=>a.k==='tirz15'); const o={}; for(const d of DRUGS){ const M=models(d,ag,105,82.999,72,45.9,30.3399,1,0); o[d.n]={f:M.f,dh:M.hl,peak:M.peak,trough:M.trough,h0:M.hl0,dFat:M.dFat,dLean:M.dLean,Bf:M.Bf,C:M.C}; } return o; });
      let worst=0, n=0;
      for(const k of Object.keys(exp)){ const g=got[k], e=exp[k]; if(!g){ console.log('missing',k); continue; } n++;
        const dd=[Math.abs(g.f-e.f0)*100, Math.abs(g.dh-e.dh), Math.abs(g.peak-e.peak), Math.abs(g.trough-e.trough), Math.abs(g.Bf-e.orig)]; const w=Math.max(...dd); if(w>worst) worst=w;
        if(w>0.25) console.log('DIFF',k,dd.map(x=>x.toFixed(2)).join(' '),JSON.stringify(g)); }
      if(worst>0.25 || n!==30) errs.push('MODEL CHECK FAILED: '+n+' drugs, largest difference '+worst);
      console.log('compared',n,'drugs with the Python model; largest difference',worst.toFixed(3),'percentage points; fat/lean entered:',got['Sertraline'].dFat.toFixed(1),got['Sertraline'].dLean.toFixed(1));
    }
    if(name==='desktop'){
      // 1b. the curve drawn in analysis C against curves from the Python model (level as % of the average, nine times per drug)
      const cx=JSON.parse(fs.readFileSync(require('path').join(__dirname,'v141_curves_expected.json')));
      const res = await p.evaluate(([exp,cx])=>{ const ag=AGENTS.find(a=>a.k==='tirz15'); let wf=0, wm=0, wmean=0, n=0;
        for(const d of DRUGS){ const e=exp[d.n], c=cx[d.n]; if(!e||!c) continue; n++;
          // (i) the function itself, with the unrounded Python inputs
          const s0=css2(e.vnf*0.92, e.Kp*54, QPK*54, e.CL, e.ka, e.tau), s1=css2(e.vnf*0.92*(1-0.109), e.Kp*54*(1-0.339), QPK*54*(1-0.339), e.CL, e.ka, e.tau);
          for(let k=0;k<=8;k++){ const i=Math.round(1440*k/8); wf=Math.max(wf, Math.abs(s0.cs[i]*e.CL*e.tau*100-c.before[k]), Math.abs(s1.cs[i]*e.CL*e.tau*100-c.after[k])); }
          // (ii) what the page draws (rounded drug values; body composition entered)
          const M=models(d,ag,105,82.999,72,45.9,30.3399,1,0), m=M.cv0.length-1;
          for(let k=0;k<=8;k++){ const i=Math.round(m*k/8); wm=Math.max(wm, Math.abs(M.cv0[i]-c.before[k]), Math.abs(M.cv1[i]-c.after[k])); }
          const mean=a=>{ let s=0; for(let i=0;i<a.length-1;i++) s+=(a[i]+a[i+1])/2; return s/(a.length-1); };
          wmean=Math.max(wmean, Math.abs(mean(M.cv0)-100), Math.abs(mean(M.cv1)-100)); }
        return {n, wf, wm, wmean}; }, [exp,cx]);
      console.log('curves:',res.n,'drugs; function vs Python, largest difference',res.wf.toExponential(2),'points; page vs Python',res.wm.toFixed(3),'points; mean level differs from 100 by at most',res.wmean.toFixed(4));
      if(res.wf>1e-6 || res.wm>0.6 || res.wmean>0.05) errs.push('CURVE CHECK FAILED '+JSON.stringify(res));
    }
    const names=['Cariprazine + tirzepatide','Sertraline + semaglutide','Lithium + semaglutide','Lurasidone + tirzepatide'];
    for (let i=0;i<4;i++){
      await p.click(`button:has-text("${names[i]}")`);
      const vals = await p.$$eval('.mcard .big', els => els.map(e=>e.textContent));
      const bars = await p.$$eval('.bar-row', els => els.map(e=>e.children[0].textContent+' '+e.children[2].textContent));
      const tabs = await p.$$eval('table.cmp', ts => ts.map(t=>[...t.rows].map(tr=>[...tr.cells].map(td=>td.textContent).join(' | ')).join('\n    ')));
      const cC = await p.$eval('.mcard.c .sm', e=>e.textContent.replace(/\s+/g,' '));
      if(name==='desktop'){ console.log('EX'+i, names[i], vals.join('  '), '\n  bars:', bars.join('; '), '\n  C:', cC, '\n  cmp:\n    '+tabs[1]); }
    }
    await p.click('button:has-text("Cariprazine + tirzepatide")');
    const chips = await p.$eval('#drug-chips', e=>e.textContent);
    await p.selectOption('#dsel','Quetiapine'); const q0 = await p.$eval('.mcard.c .sm', e=>e.textContent.replace(/\s+/g,' '));
    await p.selectOption('#tausel','24'); const q1 = await p.$eval('.mcard.c .sm', e=>e.textContent.replace(/\s+/g,' '));
    await p.selectOption('#tausel','0');
    await p.evaluate(()=>{ document.getElementById('box-comp').open=true; document.getElementById('box-tdm').open=true; });
    await p.fill('#c0','100'); await p.fill('#c1','118');
    await p.click('button:has-text("Save this case to the log")');
    await p.selectOption('#wunit','lb'); await p.fill('#w0','200'); await p.fill('#w1','210'); await p.fill('#hcm',''); await p.selectOption('#sex','');
    const gain = await p.$$eval('.mcard', els => els.map(e=>e.textContent.replace(/\s+/g,' ').slice(0,210)));
    await p.click('button:has-text("Save this case to the log")');
    if(name==='desktop'){
      console.log('CHIPS', chips); console.log('QUETIAPINE twice daily:', q0.slice(60)); console.log('QUETIAPINE once daily:', q1.slice(60)); console.log('GAIN (lb)', gain.join('\n   '));
      const [dl] = await Promise.all([p.waitForEvent('download'), p.click('button:has-text("Download log (CSV)")')]);
      await dl.saveAs(path.join(OUT,'test_log.csv')); console.log('LOG', await p.$eval('#logcount', e=>e.textContent));
    }
    await p.selectOption('#wunit','kg'); await p.click('button:has-text("Lurasidone + tirzepatide")');
    const chart = await p.evaluate(()=>{ const s=document.getElementById('cv-svg'); const r=s.getBoundingClientRect(); return {w:r.width, h:r.height, paths:s.querySelectorAll('path').length, labels:[...s.querySelectorAll('text.lab')].map(t=>t.textContent), parent:s.parentElement.getBoundingClientRect().width, title:document.querySelector('.curve h3').textContent, rows:document.querySelectorAll('.curve table tr').length}; });
    await p.$eval('#cv-svg', e=>e.scrollIntoView({block:'center'}));
    const box = await p.$eval('#cv-svg rect', e=>{ const r=e.getBoundingClientRect(); return {x:r.left+r.width*0.25, y:r.top+r.height*0.3}; });
    await p.mouse.move(box.x, box.y); const read = await p.$eval('#cv-read', e=>e.textContent);
    const made = await p.$eval('#box-made', e=>e.textContent.replace(/\s+/g,' ').length);
    await p.locator('.curve').screenshot({path:path.join(OUT,`chart_${name}.png`)});
    console.log(name,'chart',JSON.stringify(chart),'| hover:',read,'| statement chars',made);
    if(chart.w>chart.parent+1 || chart.paths!==3 || chart.rows!==10 || !/ h · before /.test(read)) errs.push(name+' CHART CHECK FAILED');
    const sw = await p.evaluate(()=>document.documentElement.scrollWidth - document.documentElement.clientWidth);
    console.log(name, 'horizontal overflow px:', sw);
    await p.screenshot({ path: path.join(OUT,`page_${name}.png`), fullPage: true });
    await ctx.close();
  }
  const p = await b.newPage({ viewport:{width:900,height:1400}, colorScheme:'dark' });
  await p.goto('file://' + require('path').resolve(__dirname,'..','index.html'));
  await p.click('button:has-text("Sertraline + semaglutide")'); await p.screenshot({ path:path.join(OUT,'page_dark.png'), fullPage:true });
  await p.selectOption('#dsel','Quetiapine'); await p.$eval('#cv-svg', e=>e.scrollIntoView({block:'center'})); await p.hover('#cv-svg rect', {position:{x:420,y:60}}); await p.locator('.curve').screenshot({path:path.join(OUT,'chart_dark.png')}); await p.evaluate(()=>{document.getElementById('box-made').open=true}); await p.locator('#box-made').screenshot({path:path.join(OUT,'statement_dark.png')});
  console.log(errs.length ? 'FAILED '+JSON.stringify(errs) : 'ALL CHECKS PASSED'); await b.close(); process.exit(errs.length?1:0);
})();
