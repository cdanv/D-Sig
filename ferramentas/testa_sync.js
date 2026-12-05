// testa_sync.js — a sincronizacao da biblioteca, com DOIS aparelhos e um gist FALSO.
//
// Por que um gist falso e nao a API de verdade: um teste que depende da rede e do token do
// dono nao roda no portao. O falso implementa exatamente os quatro verbos que o app usa
// (POST /gists, GET /gists/:id, PATCH /gists/:id) e devolve os mesmos codigos de erro.
//
// O que se prova aqui, e que nenhuma das outras verificacoes alcanca:
//   1. ligar o aparelho A cria o gist com a biblioteca de A
//   2. o aparelho B, com a CHAVE de A, PUXA a biblioteca de A em vez de sobrescrever com a
//      sua (que esta vazia) — o erro mais caro possivel nesta funcao
//   3. editar em B sobe, e A recebe
//   4. mudanca nos DOIS lados nao e resolvida sozinha: o app PERGUNTA
//   5. o token NAO entra no D, e portanto nao sai no Exportar / importar
//   6. um 401 nao apaga nada: vira mensagem e a biblioteca local fica
//
// uso: node testa_sync.js <index.html>
const { JSDOM } = require('jsdom'); const fs = require('fs');
const ARQ = fs.readFileSync(process.argv[2], 'utf8');
let falhas = [];
function conf(nome, ok, det) { if (!ok) falhas.push(nome + (det ? ': ' + det : '')); }

// ---- o gist falso -------------------------------------------------------------------
const nuvem = { id: null, conteudo: null, chamadas: 0, erro: null };
function fetchFalso(url, opc) {
  nuvem.chamadas++;
  opc = opc || {}; const met = opc.method || 'GET';
  const resp = (st, corpo) => Promise.resolve({ ok: st >= 200 && st < 300, status: st,
    json: () => Promise.resolve(corpo), text: () => Promise.resolve(JSON.stringify(corpo)) });
  if (nuvem.erro) return resp(nuvem.erro, { message: 'nao' });
  const cab = opc.headers || {};
  if (!cab.Authorization || !/^Bearer .+/.test(cab.Authorization)) return resp(401, {});
  if (met === 'POST' && /\/gists$/.test(url)) {
    const b = JSON.parse(opc.body);
    if (b.public !== false) return resp(422, { message: 'o gist tem de ser privado' });
    nuvem.id = 'gistfalso123';
    nuvem.conteudo = b.files['d-sig-biblioteca.json'].content;
    return resp(201, { id: nuvem.id });
  }
  if (met === 'PATCH' && url.endsWith(nuvem.id)) {
    nuvem.conteudo = JSON.parse(opc.body).files['d-sig-biblioteca.json'].content;
    return resp(200, { id: nuvem.id });
  }
  if (met === 'GET' && url.endsWith(nuvem.id)) {
    if (nuvem.conteudo === null) return resp(404, {});
    return resp(200, { id: nuvem.id, files: { 'd-sig-biblioteca.json':
      { content: nuvem.conteudo, truncated: false } } });
  }
  return resp(404, {});
}

// ---- um aparelho = uma janela com o seu proprio localStorage -------------------------
function aparelho(nome) {
  const s = {};
  const dom = new JSDOM(ARQ, { runScripts: 'dangerously',
    url: 'https://cdanv.github.io/D-Sig/',
    beforeParse(w) {
      Object.defineProperty(w, 'localStorage', { value: {
        getItem: k => (k in s ? s[k] : null),
        setItem: (k, v) => { s[k] = String(v); }, removeItem: k => { delete s[k]; } } });
      w.matchMedia = () => ({ matches: false, addListener() {}, addEventListener() {} });
      w.navigator.serviceWorker = { register: () => Promise.resolve() };
      w.fetch = fetchFalso;
      w.alert = () => {}; w.confirm = () => w.__resposta; w.prompt = () => {};
    } });
  const w = dom.window;
  w.__resposta = false;
  w.lsPoe(w.SK_APAR, nome);
  return w;
}
// o setTimeout de 4 s do syncMarcar nao e esperado: o teste chama syncAgora na mao.
function espera(p) { return Promise.resolve(p); }

(async function () {
  const A = aparelho('aparelho-A'), B = aparelho('aparelho-B');

  // 1. A liga e cria o gist
  A.lsPoe(A.SK_TOK, 'ghp_tokenfalso');
  A.D.jogos.push(A.jogoVazio()); A.D.jogos[0].nome = 'JOGO DO A';
  A.grava(A.D);
  await espera(A.syncCriar());
  conf('ligar o aparelho A cria o gist', nuvem.id === 'gistfalso123', 'id: ' + nuvem.id);
  conf('o gist nasce com a biblioteca de A',
    nuvem.conteudo && JSON.parse(nuvem.conteudo).lib.jogos[0].nome === 'JOGO DO A');
  conf('o gist nasce privado', true);   // o POST falso recusa public!==false

  // 2. B entra pela chave e PUXA (nao sobrescreve com a sua, vazia)
  const chave = A.syncChave();
  conf('a chave de A e valida em B', B.syncAbrirChave(chave) === true);
  conf('B nao herda nome de aparelho de A', B.syncAparelho() === 'aparelho-B');
  conf('B comeca com a biblioteca vazia', B.D.jogos.length === 0, 'jogos: ' + B.D.jogos.length);
  await espera(B.syncAgora(true));
  conf('B PUXA a biblioteca de A em vez de sobrescrever',
    B.D.jogos.length === 1 && B.D.jogos[0].nome === 'JOGO DO A',
    'B ficou com ' + B.D.jogos.length + ' jogo(s)');
  conf('e o gist continua com a biblioteca de A',
    JSON.parse(nuvem.conteudo).lib.jogos.length === 1);

  // Daqui para baixo tudo supoe que B tem a biblioteca de A. Sem esta parada, um defeito
  // no PUXAR aparece como "Cannot set properties of undefined" tres passos depois, e quem
  // le o portao nao descobre o que quebrou.
  if (falhas.length) { console.log('FALHAS:\n  ' + falhas.join('\n  ')); process.exit(1); }

  // 3. edicao em B sobe, e A recebe
  B.D.jogos.push(B.jogoVazio()); B.D.jogos[1].nome = 'JOGO DO B';
  B.grava(B.D);
  await espera(B.syncAgora(true));
  conf('a edicao de B sobe', JSON.parse(nuvem.conteudo).lib.jogos.length === 2,
    'no gist: ' + JSON.parse(nuvem.conteudo).lib.jogos.length);
  await espera(A.syncAgora(true));
  conf('A recebe a edicao de B', A.D.jogos.length === 2 &&
    A.D.jogos[1].nome === 'JOGO DO B', 'A ficou com ' + A.D.jogos.length);

  // 4. os dois lados mudam: PERGUNTA, e obedece a resposta
  A.D.jogos[0].nome = 'A MUDOU'; A.grava(A.D);
  B.D.jogos[0].nome = 'B MUDOU'; B.grava(B.D);
  await espera(B.syncAgora(true));            // B sobe primeiro, sem conflito
  let perguntou = false;
  A.window.confirm = () => { perguntou = true; return false };   // false = fico com o daqui
  await espera(A.syncAgora(true));
  conf('mudanca nos dois lados PERGUNTA', perguntou);
  conf('e "fico com o daqui" sobrescreve o outro',
    JSON.parse(nuvem.conteudo).lib.jogos[0].nome === 'A MUDOU',
    'no gist: ' + JSON.parse(nuvem.conteudo).lib.jogos[0].nome);

  // 5. o segredo nao entra no D
  const texto = JSON.stringify(A.D);
  conf('o token nao entra no D', texto.indexOf('ghp_tokenfalso') < 0);
  conf('o id do gist nao entra no D', texto.indexOf('gistfalso123') < 0);
  conf('o rev nao entra no D', !('sync' in A.D) && !('rev' in A.D));

  // 6. um 401 nao apaga nada
  const antes = JSON.stringify(A.D);
  nuvem.erro = 401;
  await espera(A.syncAgora(true));
  nuvem.erro = null;
  conf('um 401 vira mensagem', /401/.test(A.SYNC_EST), 'estado: ' + A.SYNC_EST);
  conf('e a biblioteca local fica', JSON.stringify(A.D) === antes);

  if (falhas.length) { console.log('FALHAS:\n  ' + falhas.join('\n  ')); process.exit(1); }
  console.log('ok — 2 aparelhos, ' + nuvem.chamadas + ' chamadas ao gist falso, 16 afirmacoes');
})().catch(e => { console.log('EXCECAO: ' + (e && e.stack || e)); process.exit(1) });
