// Check the in-page decoder against the original words (node test_decode.js)
const fs = require('fs');
const src = fs.readFileSync(__dirname + '/page.js', 'utf8').split('/* ---------- colours')[0];
eval(src + ';globalThis.T={newDecoder,decodeStep,fnv};');
const codes = JSON.parse(fs.readFileSync(__dirname + '/choicecodes.json', 'utf8'));
for (const [name, W] of Object.entries(codes)) {
  const orig = fs.readFileSync(__dirname + '/../research_4to3/data/len' + W.N + '.txt', 'utf8').split(/\s+/)[0];
  const st = T.newDecoder(W.N, W.code); const t = Date.now();
  while (!T.decodeStep(st)) {}
  const w = Array.from(st.word, x => 'abc'[x]).join('');
  console.log(name, w === orig ? 'OK' : 'MISMATCH', st.k === W.code.length, T.fnv(st.word), (Date.now() - t) + ' ms');
}
