const { chromium } = require('playwright'); const fs = require('fs');
const src = fs.readFileSync('/home/user/pharma-app/index.html', 'utf8');
const arr = eval(src.match(/const DRUGS = (\[[\s\S]*?\]);\n/)[1]);
const terms = [...new Set(arr.map(([n, r, g]) => (g || n).split(/[・\s]/)[0].replace(/^(L-|d-)/, '')))];
const extra = ['モルヒネ塩酸塩水和物','モルヒネ硫酸塩水和物','ヒドロモルフォン塩酸塩','フェンタニル','フェンタニルクエン酸塩','タペンタドール','トラマドール','メサドン','ツロブテロール','チペピジン','ビフィズス菌','酪酸菌','オキシコドン塩酸塩水和物'];
const all = [...new Set([...terms, ...extra])].filter(t => t.length > 1);
(async () => {
  const b = await chromium.launch(); const out = {}; const queue = [...all];
  async function worker() { const ctx = await b.newContext(); const p = await ctx.newPage(); let t;
  while ((t = queue.shift())) {
    try {
      await p.goto('https://www.pmda.go.jp/PmdaSearch/iyakuSearch/', { waitUntil: 'domcontentloaded', timeout: 60000 });
      await p.fill('#txtName', t);
      await p.evaluate(() => { document.querySelectorAll('select[name=ListRows]').forEach(s => s.value = '100'); });
      const [np] = await Promise.all([ctx.waitForEvent('page', { timeout: 60000 }), p.click('input[name=btnA] >> nth=0')]);
      await np.waitForLoadState('domcontentloaded');
      const rows = await np.evaluate(() => [...document.querySelectorAll('tr')].map(tr => {
        const td = tr.querySelectorAll(':scope > td'); if (td.length < 6) return null;
        const gl = td[0].querySelector('a[href*="GeneralList/"]'); const pdf = td[3].querySelector('a[href*="ResultDataSetPDF/"]');
        if (!gl || !pdf) return null;
        const ifa = [...td[5].querySelectorAll('a')].map(a => a.href).filter(h => /\.pdf$/i.test(h));
        return { g: td[0].textContent.trim(), gc: gl.href.split('GeneralList/')[1], n: td[1].textContent.trim(), c: td[2].textContent.trim(), p: pdf.href.split('ResultDataSetPDF/')[1], d: (pdf.textContent.match(/\d{4}年\d{2}月\d{2}日/) || [''])[0], f: ifa };
      }).filter(Boolean));
      const total = await np.evaluate(() => (document.body.innerText.match(/(\d+)\s*件中/) || [])[1] || '');
      out[t] = { total, rows }; console.log(t, rows.length, total);
      await np.close();
    } catch (e) { console.log('ERR', t, e.message.slice(0, 80)); out[t] = { err: true, rows: [] }; }
    await p.waitForTimeout(500);
  } }
  await Promise.all([worker(), worker(), worker(), worker()]);
  fs.writeFileSync('pm/scrape.json', JSON.stringify(out)); await b.close();
})();
