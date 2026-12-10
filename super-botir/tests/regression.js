const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 150)); });
  await p.goto('file://' + require("path").resolve(process.argv[2] || __dirname + "/../index.html")); await p.waitForTimeout(400); await p.click('#b-play');
  const run = (name, fn, ms = 120000) => p.evaluate(async ([src, ms]) => {
    const f = eval(src), t0 = Date.now();
    const until = async (cond, step) => { while (Date.now() - t0 < ms) { if (cond()) return true; if (step) await step(); await sleep(60); } return false; };
    try { return await f(until); } catch (e) { return 'ERR ' + e.message; }
  }, [fn.toString(), ms]).then(v => console.log(name.padEnd(8), v));
  const winVis = () => !document.getElementById('s-win').hidden;
  await run('world', async (until) => { startMission(WORLDS[0]); await sleep(400); return until(() => !$("s-win").hidden, async () => { if (!cur.busy && !$("s-play").hidden) { const i = cur.q.opts.findIndex(o => o.ok); const b = $("q-opts").children[i]; if (b && !b.classList.contains('right')) b.click(); await sleep(400); } }); });
  await run('boss', async (until) => { WORLDS.forEach(w => state.best[w.id] = state.best[w.id] || 1); startMission(BOSS); await sleep(400); const ok = await until(() => !$("s-win").hidden, async () => { if (!cur.busy && !$("s-play").hidden) { const i = cur.q.opts.findIndex(o => o.ok); const b = $("q-opts").children[i]; if (b && !b.classList.contains('right')) b.click(); await sleep(400); } }); return ok + ' scene=' + document.documentElement.dataset.scene; });
  await run('tank', async (until) => { TANK.go(); return until(() => !$("s-win").hidden, async () => { const e = T.en.find(x => x.o.ok && !x.dead); if (e && !T.busy) fireAt(e); await sleep(300); }); });
  await run('race', async (until) => { RACE.go(); return until(() => !$("s-win").hidden, async () => { if (R.gate && !R.resolved) setLane(cur.q.opts.findIndex(o => o.ok)); }); });
  await run('sky', async (until) => { SKY.go(); return until(() => !$("s-win").hidden, async () => { if (SK.col && !SK.col.resolved) { const bb = SK.col.items.find(x => x.o.ok); SK.ty = bb.y + bb.w * 0.55; } }); });
  await run('run', async (until) => { RUN.go(); return until(() => !$("s-win").hidden, async () => {
    if (U.ask && !U.busy) { const i = cur.q.opts.findIndex(o => o.ok); const b = $("u-opts").children[i]; if (b) b.click(); await sleep(300); }
    const hx = $("runfield").clientWidth * 0.14 + $("uhero").offsetWidth; if (U.items.some(it => it.cls === 'uobs' && !it.hitOnce && it.x > hx - 30 && it.x - hx < 35) && U.h === 0) jump(); }); }, 240000);
  await run('maze', async (until) => { MAZE.go(); await sleep(300); return until(() => !$("s-win").hidden, async () => {
    if (Z.busy) { await sleep(200); return; }
    const n = Z.n, tgt = Z.idx < Z.seq.length ? Z.items.find(i => !i.got && i.v === Z.seq[Z.idx]) : Z.exit, prev = new Map([[Z.hy * n + Z.hx, null]]), q = [Z.hy * n + Z.hx];
    while (q.length) { const c = q.shift(); if (c === tgt.y * n + tgt.x) break; for (const [d, [dx, dy, bit]] of Object.entries(ZD)) { if (Z.walls[c] & bit) continue; const nc = c + dy * n + dx; if (!prev.has(nc)) { prev.set(nc, [c, d]); q.push(nc); } } }
    let c = tgt.y * n + tgt.x, first = null; while (prev.get(c)) { const [pc, d] = prev.get(c); first = d; c = pc; } if (first) zMove(first); }); });
  await run('quran', async (until) => { startQuiz(SURAS[2]); return until(() => !$("s-qdone").hidden, async () => { if (!QZ.busy) { const i = QZ.q.opts.findIndex(o => o.ok); $("qq-opts").children[i].click(); await sleep(1100); } }); });
  await run('write', async () => { WRITE.go(); const out = []; for (const g of ['3', 'K']) { TR.set = /\d/.test(g) ? 'num' : 'abc'; wTab(TR.set); wLoad(W_SETS[TR.set].indexOf(g)); for (const st of TR.strokes) { TR.down = true; st.forEach(([x, y]) => wTrace(x + 1, y - 1)); TR.down = false; } out.push(TR.done); } return out.join(','); });
  await run('puzzle', async () => { PUZZLE.go(); await sleep(400); const area = $("pz"); for (const pc of PZ.pieces) { const r = area.getBoundingClientRect(), e = pc.el.getBoundingClientRect();
      pc.el.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, clientX: e.left + e.width / 2, clientY: e.top + e.height / 2, pointerId: 1 }));
      const o = { bubbles: true, clientX: r.left + (pc.c + 0.5) * PZ.pw, clientY: r.top + (pc.r + 0.5) * PZ.ph, pointerId: 1 };
      pc.el.dispatchEvent(new PointerEvent('pointermove', o)); pc.el.dispatchEvent(new PointerEvent('pointerup', o)); } return PZ.done; });
  await run('paint', async () => { PAINT.go(); await sleep(200); [...$("p-canvas").querySelectorAll('.rg')].forEach((el, i) => { PT.color = PALETTE[i % 12]; el.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); }); $("p-done").click(); return $("p-msg").textContent.slice(0, 20); });
  await run('brain', async (until) => { const out = [];
    bgOpen(BGAMES[0], 5); RB.prog = RB.path.map(x => x[1]); rbProg(); rbRun(); await until(() => BG.solved); out.push('robot:' + BG.solved);
    bgOpen(BGAMES[1], 6); for (let g = 0; g < 30 && !BG.solved; g++) { const n = SD.n; for (let k = 0; k < n * n; k++) if (SD.cur[k] < 0) { const x = k % n, y = (k / n) | 0, u = new Set(); for (let i = 0; i < n; i++) { u.add(SD.cur[y * n + i]); u.add(SD.cur[i * n + x]); } const c = [...Array(n).keys()].filter(v => !u.has(v)); if (c.length === 1) { SD.sel = k; sdPut(c[0]); break; } } } out.push('sudoku:' + BG.solved);
    bgOpen(BGAMES[2], 3); const keys = MM.cards.map(c => c.key), cards = [...$("mm-grid").children], done = new Set(); for (let i = 0; i < keys.length; i++) { if (done.has(i)) continue; const j = keys.findIndex((k, x) => x !== i && k === keys[i]); done.add(i); done.add(j); memoFlip(i, cards[i]); memoFlip(j, cards[j]); } await until(() => BG.solved); out.push('memo:' + BG.solved);
    bgOpen(BGAMES[3], 4); [...DF.diffs].forEach(k => diffTap(k, $("df-b").children[k])); await until(() => BG.solved); out.push('diff:' + BG.solved);
    for (const gi of [4, 5]) { bgOpen(BGAMES[gi], 5); await until(() => BG.solved, async () => { const box = $("bg-area").querySelector('.opts'); if (BG.q && box && !box.dataset.busy) { box.children[BG.q.opts.findIndex(o => o.ok)].click(); await sleep(950); } }); out.push(BGAMES[gi].id + ':' + BG.solved); }
    return out.join(' '); });
  await run('city', async () => { CITYG.go(); await sleep(300); cityMission('pizza'); C.x = C.m.tx; C.y = C.m.ty; await sleep(200); C.x = C.m.tx; C.y = C.m.ty; await sleep(200); const ok = !C.m; cityMission('fire'); C.x = C.m.f.door[0]; C.y = C.m.f.door[1]; await sleep(200); C.water = true; await sleep(3600); C.water = false; return ok && !C.m; });
  await run('chess', async () => { bgOpen(CHESS_G, 9); for (const [x, y] of [[1, 2], [3, 1], [4, 3]]) chTap(x, y, $("ch-b").querySelector(`[data-x="${x}"][data-y="${y}"]`)); await sleep(500); const a = BG.solved; bgOpen(CHESS_G, 16); const w = pwMoves('w').length; return a + ' pawnwar-moves=' + w; });
  await run('parent', async () => { openParent(); const a = !$("s-parent").hidden; state.limit = 15; state.time[dayKey()] = 20 * 60; show("s-map"); const rest = !$("s-rest").hidden; state.limit = 0; save(); show("s-start"); return `panel=${a} rest=${rest} topics=${$("pp-topics").children.length}`; });
  console.log('overflow', await p.evaluate(() => document.documentElement.scrollWidth > innerWidth), 'errors', errs.length ? errs : 'none');
  await b.close();
})();
