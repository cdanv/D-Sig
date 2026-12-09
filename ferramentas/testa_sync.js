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
//   7. a GUARDA DE LINHA (1.0.48): biblioteca da outra linha nao e lida nem sobrescrita, e
//      a chave da outra linha e recusada ao ser colada — com os controles que provam que
//      nada disso recusa os gists e as chaves que ja existiam
//
// uso: node testa_sync.js <index.html>
const { JSDOM } = require('jsdom'); const fs = require('fs');
const ARQ = fs.readFileSync(process.argv[2], 'utf8');
let falhas = [], afirm = 0;
function conf(nome, ok, det) { afirm++; if (!ok) falhas.push(nome + (det ? ': ' + det : '')); }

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

  // 7. A GUARDA DE LINHA. As duas linhas guardam o MOD em formatos diferentes desde a
  // 1.0.2, e ate a 1.0.47 o gist nao as distinguia. Este bloco roda nas DUAS linhas sem
  // mudar: descobre a sua pelo syncLinha() e fabrica a outra.
  const minha = A.syncLinha(), outra = minha === 'ram' ? 'base' : 'ram';
  conf('a linha deste app e reconhecida', minha === 'ram' || minha === 'base', String(minha));
  conf('o gist escrito leva o marcador da linha',
    JSON.parse(nuvem.conteudo).linha === minha, 'marcador: ' + JSON.parse(nuvem.conteudo).linha);
  function baseA() {
    A.D.jogos = [Object.assign(A.jogoVazio(), { nome: 'BASE A' })]; A.grava(A.D);
    A.lsPoe(A.SK_REV, '0'); A.lsPoe(A.SK_SUJO, '0');
  }
  // rev 99 para o app querer PUXAR; sujo=0 para nao cair no conflito.
  async function leu(extra) {
    baseA();
    nuvem.conteudo = JSON.stringify(Object.assign({ rev: 99, quando: Date.now(),
      aparelho: 'O OUTRO', lib: { jogos: [Object.assign(A.jogoVazio(),
        { nome: 'DA NUVEM' })] } }, extra));
    await espera(A.syncAgora(true));
    return { puxou: A.D.jogos[0].nome === 'DA NUVEM', est: A.SYNC_EST };
  }
  const r7a = await leu({ linha: outra, app: 'nao importa' });
  conf('biblioteca da outra linha NAO e puxada', !r7a.puxou);
  conf('e a recusa nomeia as duas linhas', /D-Sig/.test(r7a.est) && /linhas guardam/.test(r7a.est),
    r7a.est);
  const r7b = await leu({ linha: minha });
  conf('controle: biblioteca da MESMA linha e puxada', r7b.puxou, r7b.est);
  // sem 'linha', o 'app' serve de pista — mas so com versao completa.
  const vOutra = outra === 'ram' ? 'D-Sig RAM 1.0.20' : 'D-Sig 1.0.20';
  const r7c = await leu({ app: vOutra });
  conf('sem marcador, o app com versao da outra linha tambem recusa', !r7c.puxou, r7c.est);
  const r7d = await leu({});
  conf('controle: gist sem marcador E sem app e aceito (nao quebra o que existe)',
    r7d.puxou, r7d.est);
  const r7e = await leu({ app: 'D-Sig' });
  conf('controle: app "D-Sig" pelado e aceito (e o fallback do versaoDSig, nao uma linha)',
    r7e.puxou, r7e.est);
  // A CHAVE, que e o momento em que o erro acontece.
  const ch = A.syncChave(), pt = A.atob(ch).split('\n');
  conf('a chave da 1.0.48 leva a linha', pt.length === 3 && pt[2] === minha, 'partes: ' + pt.length);
  conf('a chave da propria linha e aceita', A.syncAbrirChave(ch) === true);
  const chOutra = A.btoa(pt.slice(0, 2).concat([outra]).join('\n'));
  const r7f = A.syncAbrirChave(chOutra);
  conf('a chave da outra linha e recusada COM MOTIVO', typeof r7f === 'string', String(r7f));
  conf('e o motivo diz que nada foi lido nem enviado',
    typeof r7f === 'string' && /nada foi lido nem enviado/.test(r7f), String(r7f));
  conf('controle: a chave de duas partes (ate a 1.0.47) continua valendo',
    A.syncAbrirChave(A.btoa(pt.slice(0, 2).join('\n'))) === true);
  conf('controle: chave malformada continua sendo false, nao motivo',
    A.syncAbrirChave('nao e base64 nenhum @@@') === false);

  if (falhas.length) { console.log('FALHAS:\n  ' + falhas.join('\n  ')); process.exit(1); }
  console.log('ok — 2 aparelhos, ' + nuvem.chamadas + ' chamadas ao gist falso, ' + afirm + ' afirmacoes');
})().catch(e => { console.log('EXCECAO: ' + (e && e.stack || e)); process.exit(1) });
