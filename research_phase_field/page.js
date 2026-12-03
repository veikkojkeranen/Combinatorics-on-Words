// Lag fields, forced letters and music of ternary aa2f words: page script.
// The page stores only the choice codes; every word is decoded here.
'use strict';

/* ---------- decoding ---------- */
// For the letter at position j (0-based), the allowed letters are those x for which no abelian square
// of period n >= 2 ends at j:  P(j) - 2P(j+1-n) + P(j+1-2n) != -e_x  for all n.
function allowedMask(P, j) {
  let mask = 7;
  const j3 = 3 * j;
  const p0 = P[j3], p1 = P[j3 + 1], p2 = P[j3 + 2];
  for (let n = 2; 2 * n <= j + 1; n++) {
    const a = 3 * (j + 1 - n), b = 3 * (j + 1 - 2 * n);
    const q0 = p0 - 2 * P[a] + P[b], q1 = p1 - 2 * P[a + 1] + P[b + 1], q2 = p2 - 2 * P[a + 2] + P[b + 2];
    if (q0 === -1 && q1 === 0 && q2 === 0) mask &= 6;
    else if (q0 === 0 && q1 === -1 && q2 === 0) mask &= 5;
    else if (q0 === 0 && q1 === 0 && q2 === -1) mask &= 3;
  }
  return mask;
}
function decodeStep(st) {            // decode up to ~1.5e7 inner steps, return true when finished
  const { N, code, P, word, free } = st;
  let budget = 1.5e7;
  while (st.j < N && budget > 0) {
    const j = st.j, m = allowedMask(P, j);
    const opts = [];
    for (let x = 0; x < 3; x++) if (m >> x & 1) opts.push(x);
    let x;
    if (opts.length === 0) { st.error = 'dead end at ' + j; return true; }
    if (opts.length === 1) x = opts[0];
    else { x = opts[code.charCodeAt(st.k++) - 48]; if (x === undefined) { st.error = 'bad code'; return true; } }
    word[j] = x; free[j] = opts.length;
    P[3 * j + 3] = P[3 * j] + (x === 0); P[3 * j + 4] = P[3 * j + 1] + (x === 1); P[3 * j + 5] = P[3 * j + 2] + (x === 2);
    st.j++; budget -= j / 2 + 4;
  }
  return st.j >= N;
}
function newDecoder(N, code) {
  return { N, code, P: new Int32Array(3 * (N + 1)), word: new Uint8Array(N), free: new Uint8Array(N), j: 0, k: 0 };
}
function fnv(word) { let h = 0x811c9dc5; for (let i = 0; i < word.length; i++) { h ^= (97 + word[i]); h = Math.imul(h, 16777619) >>> 0; } return h.toString(16); }

/* ---------- colours ---------- */
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
function hexToRgb(h) { h = h.replace('#', ''); return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)]; }
function mix(c, bg, t) { return c.map((v, i) => Math.round(v * t + bg[i] * (1 - t))); }

/* ---------- mosaics ---------- */
// One pixel cell per letter, row by row; colour = letter, strength = freedom (forced letters pale).
function drawMosaic(canvas, word, free, cols, cell) {
  const rows = Math.ceil(word.length / cols);
  canvas.width = cols * cell; canvas.height = rows * cell;
  const ctx = canvas.getContext('2d');
  const bg = hexToRgb(css('--fig'));
  const L = [hexToRgb(css('--la')), hexToRgb(css('--lb')), hexToRgb(css('--lc'))];
  const pal = [];
  for (let x = 0; x < 3; x++) pal.push([null, mix(L[x], bg, 0.28), mix(L[x], bg, 0.78), mix(L[x], [0, 0, 0], 0.80)]);
  const img = ctx.createImageData(canvas.width, canvas.height);
  for (let i = 0; i < word.length; i++) {
    const c = pal[word[i]][free[i]], r = Math.floor(i / cols), q = i % cols;
    for (let dy = 0; dy < cell; dy++) for (let dx = 0; dx < cell; dx++) {
      const o = 4 * ((r * cell + dy) * canvas.width + q * cell + dx);
      img.data[o] = c[0]; img.data[o + 1] = c[1]; img.data[o + 2] = c[2]; img.data[o + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
}
function drawCode(canvas, code, cols, cell) {
  const rows = Math.ceil(code.length / cols);
  canvas.width = cols * cell; canvas.height = rows * cell;
  const ctx = canvas.getContext('2d');
  const C = [css('--fig'), css('--ink'), css('--hl')];
  ctx.fillStyle = C[0]; ctx.fillRect(0, 0, canvas.width, canvas.height);
  for (let i = 0; i < code.length; i++) {
    const d = code.charCodeAt(i) - 48; if (d === 0) continue;
    ctx.fillStyle = C[d]; ctx.fillRect((i % cols) * cell, Math.floor(i / cols) * cell, cell, cell);
  }
}

/* ---------- the words ---------- */
const DEC = {};          // name -> {word, free}
const STATUS = document.getElementById('decodeStatus');
async function decodeAll() {
  const names = Object.keys(WORDS);
  let done = 0;
  for (const name of names) {
    const W = WORDS[name], st = newDecoder(W.N, W.code);
    while (!decodeStep(st)) { STATUS.textContent = `Decoding ${name}: ${st.j} of ${W.N} letters …`; await new Promise(r => setTimeout(r, 0)); }
    const ok = !st.error && st.k === W.code.length && fnv(st.word) === W.hash;
    DEC[name] = { word: st.word, free: st.free, ok };
    done += ok;
    STATUS.textContent = `Decoded ${done} of ${names.length} words from their choice codes.`;
    onDecoded(name);
  }
  STATUS.textContent = `All ${names.length} words were decoded in this browser from their choice codes, and ${done} of ${names.length} match the checksums of the original words.`;
}
function onDecoded(name) {
  const d = DEC[name];
  const mos = document.querySelector(`canvas[data-mosaic="${name}"]`);
  if (mos) drawMosaic(mos, d.word, d.free, +mos.dataset.cols, +mos.dataset.cell);
  const cv = document.querySelector(`canvas[data-code="${name}"]`);
  if (cv) drawCode(cv, WORDS[name].code, +cv.dataset.cols, +cv.dataset.cell);
  const opt = document.querySelector(`#mWord option[value="${name}"]`);
  if (opt) opt.disabled = false;
  if (name === 'aa2fr1928') { const s = document.getElementById('mWord'); if (!Music.playing) s.value = name; }
}
function redrawAll() { for (const n of Object.keys(DEC)) onDecoded(n); }
window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', redrawAll);

/* ---------- abelian squares in any word (for pasted DNA/RNA) ---------- */
function analyseSequence(seq) {
  // seq: array of letter indices 0..k-1; returns per-position flag: an abelian square of period >= 2 ends here
  const N = seq.length, k = Math.max(...seq) + 1;
  const P = new Int32Array(k * (N + 1));
  for (let i = 0; i < N; i++) { for (let t = 0; t < k; t++) P[k * (i + 1) + t] = P[k * i + t]; P[k * (i + 1) + seq[i]]++; }
  const endsSq = new Uint8Array(N); let total = 0, maxStart = -1, best = 0, bestEnd = 0, lastStart = -1;
  for (let e = 1; e <= N; e++) {            // squares w[e-2n .. e)
    let st = -1;
    for (let n = 2; 2 * n <= e; n++) {
      let eq = true;
      for (let t = 0; t < k; t++) if (P[k * e + t] - 2 * P[k * (e - n) + t] + P[k * (e - 2 * n) + t] !== 0) { eq = false; break; }
      if (eq) { total++; if (st < 0) st = e - 2 * n; endsSq[e - 1] = 1; }
    }
    if (st >= 0) lastStart = Math.max(lastStart, st);
    const len = e - (lastStart + 1);
    if (len > best) { best = len; bestEnd = e; }
  }
  return { endsSq, total, best, bestEnd };
}

/* ---------- music ---------- */
// Runs of one letter (x, xx, xxx) are the notes; their lengths are the note values.
// Harmony changes every 8 notes and follows the letter that dominates the last 24 letters.
// Letters are chord tones (a root, b third, c fifth; a fourth letter of a pasted sequence is the sixth).
// Forced letters are soft, chosen letters louder, and a three-way choice adds a small bell.
// In a pasted sequence the bell marks the end of an abelian square instead.
const Music = {
  ctx: null, master: null, wet: null, playing: false, events: [], idx: 0, next: 0, timer: null, name: '',
  step: 0.15, vol: 0.6, onPos: null,
};
const CHORDS = [ // root (MIDI) and chord tones as semitone offsets; D major colour: I, vi, IV, V
  { root: 50, tones: [0, 4, 7, 9] },   // D
  { root: 47, tones: [0, 3, 7, 10] },  // Bm
  { root: 43, tones: [0, 4, 7, 9] },   // G
  { root: 45, tones: [0, 4, 7, 10] },  // A
];
function buildEvents(word, free, marks) {
  const ev = []; const N = word.length;
  let i = 0, chord = 0, noteCount = 0;
  const cnt = [0, 0, 0, 0]; const win = 24;
  let prevPitch = 69;
  while (i < N) {
    const x = word[i]; let r = 1; while (i + r < N && word[i + r] === x && r < 4) r++;
    if (noteCount % 8 === 0) {       // choose the chord from the last 24 letters
      cnt.fill(0); for (let t = Math.max(0, i - win); t < i; t++) cnt[word[t]]++;
      const s = [...cnt.slice(0, 3)].map((v, t) => [v, t]).sort((p, q) => q[0] - p[0]);
      chord = (i === 0) ? 0 : (s[0][0] - s[2][0] <= 2 ? 3 : [0, 1, 2][s[0][1]]);
    }
    const C = CHORDS[chord];
    // chord tone of the letter, octave nearest to the previous pitch, drifting with the chord
    const base = C.root + 12 + C.tones[Math.min(x, 3)];
    let best = base, bd = 99;
    for (let o = 0; o <= 3; o++) { const p = base + 12 * o; const d = Math.abs(p - prevPitch) + (p > 81 ? 6 : 0) + (p < 60 ? 6 : 0); if (d < bd) { bd = d; best = p; } }
    prevPitch = best;
    const f = free ? free[i] : 1;
    ev.push({ pos: i, len: r, pitch: best, vel: f >= 2 ? 1 : 0.55, bell: marks ? marks.slice(i, i + r).some(v => v) : f === 3,
      chord, newChord: noteCount % 8 === 0, letter: x });
    i += r; noteCount++;
  }
  return ev;
}
function mtof(m) { return 440 * Math.pow(2, (m - 69) / 12); }
function ensureAudio() {
  if (Music.ctx) return;
  const ctx = new (window.AudioContext || window.webkitAudioContext)();
  const master = ctx.createGain(); master.gain.value = Music.vol;
  const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -18; comp.ratio.value = 3;
  master.connect(comp); comp.connect(ctx.destination);
  // simple reverb from decaying noise
  const len = Math.floor(ctx.sampleRate * 2.6), ir = ctx.createBuffer(2, len, ctx.sampleRate);
  for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); for (let t = 0; t < len; t++) d[t] = (Math.random() * 2 - 1) * Math.pow(1 - t / len, 3.2); }
  const conv = ctx.createConvolver(); conv.buffer = ir;
  const wet = ctx.createGain(); wet.gain.value = 0.32; wet.connect(conv); conv.connect(master);
  Object.assign(Music, { ctx, master, wet });
}
function voice(type, freq, t0, dur, peak, attack, release, detune = 0, cutoff = 3200) {
  const { ctx, master, wet } = Music;
  const o = ctx.createOscillator(), g = ctx.createGain(), f = ctx.createBiquadFilter();
  o.type = type; o.frequency.value = freq; o.detune.value = detune;
  f.type = 'lowpass'; f.frequency.value = cutoff;
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.exponentialRampToValueAtTime(peak, t0 + attack);
  g.gain.setValueAtTime(peak, t0 + Math.max(attack, dur - release));
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur + release);
  o.connect(f); f.connect(g); g.connect(master); g.connect(wet);
  o.start(t0); o.stop(t0 + dur + release + 0.05);
}
function schedule() {
  const { ctx } = Music;
  while (Music.next < ctx.currentTime + 0.25) {
    if (Music.idx >= Music.events.length) { Music.idx = 0; Music.next += Music.step * 4; continue; }
    const e = Music.events[Music.idx], t = Music.next, d = e.len * Music.step;
    const fq = mtof(e.pitch);
    voice('triangle', fq, t, d * 0.92, 0.11 * e.vel, 0.012, 0.18, -4, 2600);
    voice('sine', fq, t, d * 0.92, 0.07 * e.vel, 0.008, 0.25, 5, 4000);
    if (e.bell) voice('sine', fq * 2, t, 0.05, 0.05, 0.004, 0.9, 0, 8000);
    if (e.newChord) {
      const C = CHORDS[e.chord], span = 8 * 1.7 * Music.step;
      voice('sine', mtof(C.root - 12), t, span, 0.16, 0.03, 0.6);
      for (const s of C.tones.slice(0, 3)) voice('triangle', mtof(C.root + 12 + s), t, span, 0.022, 0.5, 0.9, 0, 1200);
    }
    const pos = e.pos;
    setTimeout(() => Music.onPos && Music.onPos(pos), Math.max(0, (t - ctx.currentTime) * 1000));
    Music.next += d; Music.idx++;
  }
}
function play(name, word, free, marks) {
  ensureAudio();
  Music.ctx.resume();
  if (name !== Music.name) { Music.events = buildEvents(word, free, marks); Music.idx = 0; Music.name = name; Music.len = word.length; }
  Music.next = Music.ctx.currentTime + 0.08;
  clearInterval(Music.timer); Music.timer = setInterval(schedule, 40); Music.playing = true;
}
function pause() { clearInterval(Music.timer); Music.playing = false; }

/* ---------- player UI ---------- */
const ui = {
  sel: document.getElementById('mWord'), btn: document.getElementById('mPlay'), tempo: document.getElementById('mTempo'),
  vol: document.getElementById('mVol'), pos: document.getElementById('mPos'), bar: document.getElementById('mBar'),
  mini: document.getElementById('mini'), miniBtn: document.getElementById('miniPlay'), miniTxt: document.getElementById('miniTxt'),
};
let PASTED = null;
function currentSource() {
  const v = ui.sel.value;
  if (v === 'pasted') return PASTED ? { name: 'pasted:' + PASTED.id, word: PASTED.seq, free: null, marks: PASTED.endsSq, label: 'your sequence' } : null;
  const d = DEC[v]; return d ? { name: v, word: d.word, free: d.free, marks: null, label: v } : null;
}
function toggle() {
  if (Music.playing) { pause(); setButtons(); return; }
  const s = currentSource(); if (!s) return;
  play(s.name, s.word, s.free, s.marks); setButtons(); ui.mini.hidden = false;
}
function setButtons() {
  const t = Music.playing ? 'Pause' : 'Play';
  ui.btn.textContent = t; ui.miniBtn.textContent = Music.playing ? '❚❚' : '▶';
  ui.miniBtn.setAttribute('aria-label', t);
}
ui.btn.addEventListener('click', toggle); ui.miniBtn.addEventListener('click', toggle);
ui.sel.addEventListener('change', () => { const was = Music.playing; pause(); Music.name = ''; if (was) toggle(); setButtons(); });
ui.tempo.addEventListener('input', () => { Music.step = 60 / (+ui.tempo.value) / 2; document.getElementById('mTempoV').textContent = ui.tempo.value; });
ui.vol.addEventListener('input', () => { Music.vol = +ui.vol.value; if (Music.master) Music.master.gain.value = Music.vol; });
Music.onPos = pos => {
  const n = Music.len || 1;
  ui.pos.textContent = `letter ${pos + 1} of ${n}`;
  ui.bar.style.width = (100 * (pos + 1) / n).toFixed(2) + '%';
  ui.miniTxt.textContent = `${Music.name.startsWith('pasted') ? 'your sequence' : Music.name} · ${pos + 1}/${n}`;
};

/* ---------- pasted sequences ---------- */
document.getElementById('dnaGo').addEventListener('click', () => {
  const raw = document.getElementById('dnaIn').value.toUpperCase().replace(/[^A-Z]/g, '').replace(/U/g, 'T');
  const out = document.getElementById('dnaOut');
  if (raw.length < 4) { out.textContent = 'Please paste at least four letters.'; return; }
  const order = ['A', 'C', 'G', 'T'];
  const letters = [...new Set(raw)].sort((p, q) => (order.indexOf(p) + 99 * (order.indexOf(p) < 0)) - (order.indexOf(q) + 99 * (order.indexOf(q) < 0)));
  if (letters.length > 4) { out.textContent = `The sequence uses ${letters.length} different letters; the player takes at most four.`; return; }
  const cut = raw.slice(0, 12000);
  const seq = Uint8Array.from(cut, ch => letters.indexOf(ch));
  const r = analyseSequence(Array.from(seq));
  PASTED = { id: Date.now(), seq, endsSq: r.endsSq };
  ui.sel.querySelector('option[value="pasted"]').disabled = false; ui.sel.value = 'pasted';
  out.innerHTML = `Letters ${letters.map((l, i) => `${l === 'T' && /U/.test(document.getElementById('dnaIn').value.toUpperCase()) ? 'U' : l}&nbsp;→ ${['root', 'third', 'fifth', 'sixth'][i]}`).join(', ')}. `
    + `Length ${cut.length}${raw.length > cut.length ? ' (the first 12000 letters of ' + raw.length + ')' : ''}. `
    + `Occurrences of abelian squares of period at least 2: ${r.total}. `
    + `The longest factor without them has length ${r.best} (it ends at letter ${r.bestEnd}). `
    + `A bell marks each letter where an abelian square ends. Press Play.`;
  if (Music.playing) { pause(); Music.name = ''; toggle(); }
});
document.getElementById('dnaRandom').addEventListener('click', () => {
  let s = ''; for (let i = 0; i < 600; i++) s += 'ACGU'[Math.floor(Math.random() * 4)];
  document.getElementById('dnaIn').value = s;
});

decodeAll();
