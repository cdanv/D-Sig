// casos.js — traduz especificacoes de MOD em trincas de inteiros, usando o spvars() DO
// PROPRIO APP. Escrever os bits a mao aqui seria medir a minha ideia do formato em vez do
// formato; e foi divergencia app<->script que produziu os bugs mais caros deste projeto.
//
// uso: node casos.js <index.html> < especificacoes.json > trincas.json
// entrada: { "nome": {campos de modVazio a sobrescrever}, ... }
// saida:   { "nome": {"sp":[a,b,c], "fin":n, "blok":n, "mod":{...apos normalizacao...}}, ... }
const { JSDOM } = require('jsdom'); const fs = require('fs');
const dom = new JSDOM(fs.readFileSync(process.argv[2], 'utf8'), {
  runScripts: 'dangerously', url: 'https://cdanv.github.io/D-Sig-RAM/',
  beforeParse(w) { const s = {};
    Object.defineProperty(w, 'localStorage', { value: { getItem: k => (k in s ? s[k] : null),
      setItem: (k, v) => { s[k] = String(v); }, removeItem: k => { delete s[k]; } } });
    w.matchMedia = () => ({ matches: false, addListener() {}, addEventListener() {} });
    w.navigator.serviceWorker = { register: () => Promise.resolve() }; } });
const w = dom.window;
const spec = JSON.parse(fs.readFileSync(0, 'utf8'));
const saida = {};
for (const k in spec) {
  const m = w.modVazio();
  Object.assign(m, JSON.parse(JSON.stringify(spec[k])));
  // normaliza() e o que o app roda antes de gerar script: se ele corrige o meu MOD, eu
  // quero medir o MOD CORRIGIDO, que e o que iria para o aparelho.
  const j = { nome: 'BANCO', mods: [m], dom: ['','','',''], cor: 0 };
  w.normaliza({ jogos: [j] });
  // O FINALIZA/VE e o botao do BLOK NAO MORAM nas tres SPVARs: o gerador os emite em
  // Zeta_Fin()/Zeta_Blk() dentro do Config_Zeta, porque Zeta_Um ja gasta os quatro
  // parametros que o projeto se permite. Vao aqui pelas MESMAS funcoes do app (finReal,
  // veReal, e desde a 1.0.52 supReal) — escrever esses bits a mao seria medir a minha
  // ideia do formato outra vez.
  saida[k] = { sp: w.spvars(j.mods[0]), mod: j.mods[0],
               fin: w.finReal(j.mods[0]) | w.veReal(j.mods[0]) | w.supReal(j.mods[0]),
               blok: j.mods[0].gBlok || 0 };
}
process.stdout.write(JSON.stringify(saida, null, 1));
