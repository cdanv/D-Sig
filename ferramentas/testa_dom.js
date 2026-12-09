// Prova que os nomes de DOMINIO e o nome do JOGO chegam ao script pelas DUAS vias do
// app com o MESMO valor, que os limites de tela valem (9 e 17 caracteres) e que o
// saneamento e a quebra do nome do jogo fazem o que dizem.
//
// POR QUE ISTO E PORTAO, e nao conferencia de uma vez: o app tem duas vias para o
// script. O codigo(j) gera o bloco para colar a mao; o scriptCompleto(j) gera o script
// inteiro. Quando este recurso foi implementado, descobriu-se que elas JA discordavam —
// o codigo() emitia MODE_S1 = "D1" e o scriptCompleto nao tocava nas ancoras. Duas vias
// para o mesmo dado e exatamente onde a divergencia mora, e ela nao da sinal.
//
// O limite de 9 vem da tela: print(12,25,1,1,...), fonte 1 a 12 px por caractere, de
// x=12 a x=127 sao 116 px.
const { JSDOM } = require('jsdom');
const fs = require('fs');
const [APP, LIB] = process.argv.slice(2);
if (!LIB) { console.error('uso: node testa_dom.js <index.html> <cfg.json>'); process.exit(2); }
const lib = JSON.parse(fs.readFileSync(LIB, 'utf8'));
const dom = new JSDOM(fs.readFileSync(APP, 'utf8'), {
  runScripts:'dangerously', url:'https://cdanv.github.io/D-Sig/',
  beforeParse(w){ const st={dsig:JSON.stringify(lib)};
    Object.defineProperty(w,'localStorage',{value:{getItem:k=>k in st?st[k]:null,
      setItem:(k,v)=>{st[k]=String(v)},removeItem:k=>{delete st[k]}}});
    w.matchMedia=()=>({matches:false,addListener(){},addEventListener(){}});
    w.navigator.serviceWorker={register:()=>Promise.resolve()}; }});
const w = dom.window;
const j = w.D.jogos[0];
if(!j){console.error('o app nao carregou a configuracao');process.exit(1)}

const casos = [
  ['Combate',        'Combate',   'normal'],
  ['Direcao',        'Direcao',   'normal'],
  ['NomeMuitoLongo', 'NomeMuito', 'cortado em 9'],
  [String.fromCharCode(65,114,34,109,97,92,88), 'Ar ma X', 'aspas e barra viram espaco'],
];
// 1.0.18: os quatro dominios acima sao os de sempre; estes entram numa SEGUNDA rodada,
// porque sao quatro por jogo. "/*" abria comentario de bloco no limparGpc e o script
// gerado saia com QUATRO linhas; letra acentuada ia crua para um print que so desenha
// ASCII. O 3o confere tambem que o script continua INTEIRO depois do nome.
const casos2 = [
  ['A p\u00e9',       'A pe',      'acento vira a letra sem acento'],
  ['Ve\u00edculo',    'Veiculo',   'idem, e continua com 7 colunas'],
  ['a/*b',            'a/ b',      'abre-comentario nao abre comentario'],
  ['x*/y\u00e7\u00e3o', 'x /ycao',   'fecha-comentario e cedilha'],
];
j.dom = casos.map(c=>c[0]);

const t = w.scriptCompleto(j);
const c = w.codigo(j);
console.log(`${'entrada'.padEnd(18)} ${'esperado'.padEnd(11)} ${'scriptCompleto'.padEnd(15)} ${'codigo()'.padEnd(11)} ok`);
console.log('-'.repeat(74));
let tudo = true;
casos.forEach(function(cs,i){
  const re = new RegExp('const string MODE_S'+(i+1)+'      = "([^"]*)";');
  const a = (t.match(re)||[])[1];
  const b = (c.match(re)||[])[1];
  const ok = a===cs[1] && b===cs[1];
  if(!ok) tudo=false;
  console.log(`${JSON.stringify(cs[0]).padEnd(18)} ${JSON.stringify(cs[1]).padEnd(11)} ${JSON.stringify(a).padEnd(15)} ${JSON.stringify(b).padEnd(11)} ${ok?'sim':'NAO'}`);
});
{
  j.dom = casos2.map(c=>c[0]);
  const t5 = w.scriptCompleto(j), c5 = w.codigo(j);
  casos2.forEach(function(cs,i){
    const re = new RegExp('const string MODE_S'+(i+1)+'      = "([^"]*)";');
    const a = (t5.match(re)||[])[1], b = (c5.match(re)||[])[1];
    const ok = a===cs[1] && b===cs[1];
    if(!ok) tudo=false;
    console.log(`${JSON.stringify(cs[0]).padEnd(18)} ${JSON.stringify(cs[1]).padEnd(11)} ${String(JSON.stringify(a)).padEnd(15)} ${String(JSON.stringify(b)).padEnd(11)} ${ok?'sim':'NAO'}`);
  });
  // o script tem de sair INTEIRO e so com ASCII: um comentario aberto por engano corta
  // tudo o que vem depois, e o main e a ultima coisa que se perde de vista.
  const inteiro = /\nmain \{/.test(t5) && /function Config_Zeta\(\) \{/.test(t5) && !/[^\x00-\x7f]/.test(t5);
  if(!inteiro) tudo=false;
  console.log(`script inteiro e so ASCII com esses nomes: ${inteiro?'sim':'NAO'}`);
  // a ANOTACAO de um MOD vira comentario de linha; "/*" nela engolia os MODs seguintes
  const jn = JSON.parse(JSON.stringify(j));
  jn.dom = ['','','',''];
  const usados = jn.mods.map((m,k)=>w.nomeMod(jn,k)?k:-1).filter(k=>k>=0);
  let okNota = usados.length >= 2;
  if(okNota){
    // fora a linha do selo: a anotacao entra no hash dos MODs, entao o selo muda mesmo
    const semSelo = t => t.replace(/^int Cfg_Selo = -?\d+;$/m, 'int Cfg_Selo;');
    const ref = semSelo(w.scriptCompleto(jn));
    jn.mods[usados[0]].nota = 'liga /* desliga';
    jn.mods[usados[1]].nota = 'fim */ sobra';
    okNota = semSelo(w.scriptCompleto(jn)) === ref;
  }
  if(!okNota) tudo=false;
  console.log(`anotacao com /* e */ nao altera o script gerado: ${okNota?'sim':'NAO'}`);
}
// vazio -> o padrao do template
j.dom = ['','','',''];
const t2 = w.scriptCompleto(j);
const vaz = [1,2,3,4].map(i=>(t2.match(new RegExp('MODE_S'+i+'      = "([^"]*)"'))||[])[1]);
const okv = vaz.join(',')==='Dominio_1,Dominio_2,Dominio_3,Dominio_4';
console.log(`\nvazio -> padrao do template: ${vaz.join(', ')}  ${okv?'ok':'ERRADO'}`);
// GAME_NAME_3/4 nao podem mais sair do codigo()
const g34 = /GAME_NAME_[34]/.test(c);
console.log(`codigo() emite GAME_NAME_3 ou _4: ${g34?'SIM — ERRADO':'nao'}`);

// ---- O NOME DO JOGO, pelas MESMAS duas vias -------------------------------------
// Entrou com a quebra inteligente. O corte era duplicado nas duas vias, e corte
// duplicado e divergencia esperando a hora — foi onde os MODE_S discordaram na 1.0.11.
// As entradas sao os jogos reais do Cronus do Daniel, que foi onde o defeito apareceu.
const nomes = [
  ['InLoco',              'InLoco',           '',        'cabe em uma linha'],
  ['GPs e Rally',         'GPs e Rally',      '',        'cabe em uma linha'],
  ['Tomb Raiden',         'Tomb Raiden',      '',        'cabe em uma linha'],
  ['Cities Skylines',     'Cities Skylines',  '',        'cabe em uma linha'],
  ['Football-FIFA-eFoot', 'Football-FIFA-',   'eFoot',   'quebra no hifen'],
  ['Red Dead Redemption II','Red Dead',       'Redemption II', 'quebra no espaco'],
  ['ABCDEFGHIJKLMNOPQRSTUVWXYZ','ABCDEFGHIJKLMNOPQ','RSTUVWXYZ','sem separador: corte cego'],
  ['AB CDEFGHIJKLMNOPQRSTU','AB CDEFGHIJKLMNOP','QRSTU','quebra perderia texto: corte cego'],
  ['Pok\u00e9mon',         'Pokemon',          '',        'acento vira a letra sem acento'],
  ['AC/*Origins',         'AC/ Origins',      '',        'abre-comentario nao corta o script'],
  ['Cora\u00e7\u00e3o de A\u00e7o IV','Coracao de Aco IV','',  'acentuado e cabe em 17 depois de saneado'],
];
console.log(`\n${'nome do jogo'.padEnd(26)} ${'linha 1'.padEnd(18)} ${'linha 2'.padEnd(14)} via  ok`);
console.log('-'.repeat(78));
let okn = true;
nomes.forEach(function(cs){
  const jj = Object.assign({}, j, {nome: cs[0]});
  [['scriptCompleto', w.scriptCompleto(jj)], ['codigo', w.codigo(jj)]].forEach(function(via){
    const l1 = (via[1].match(/GAME_NAME_1  = "([^"]*)";/)||[])[1];
    const l2 = (via[1].match(/GAME_NAME_2  = "([^"]*)";/)||[])[1];
    const ok = l1===cs[1] && l2===cs[2];
    if(!ok) okn = false;
    console.log(`${JSON.stringify(cs[0]).padEnd(26)} ${JSON.stringify(l1).padEnd(18)} ${JSON.stringify(l2).padEnd(14)} ${via[0].slice(0,6).padEnd(6)} ${ok?'sim':'NAO ('+cs[3]+')'}`);
  });
});
// Nenhuma linha pode passar de 17: a 18a letra sai da tela (x=4 + 18*7 = 130 > 127).
const estouro = nomes.some(function(cs){
  const t3 = w.scriptCompleto(Object.assign({}, j, {nome: cs[0]}));
  return (t3.match(/GAME_NAME_[12]  = "([^"]*)";/g)||[])
         .some(l=>(l.match(/"([^"]*)"/)[1]).length > 17);
});
console.log(`\nalguma linha passa de 17 caracteres: ${estouro?'SIM — SAI DA TELA':'nao'}`);

// ---- ATE ONDE VAI O PASSIVO (etapa 1 da supressao) -----------------------------
// O app ja dizia O QUE o PASSIVO engole. O ALCANCE do corte nao estava em lugar nenhum,
// e e ele que o campo faz parecer errado: com o ALFA num eixo e o THR_IN em 50%, a tela
// mostra "≥50%" ao lado de uma entrada que e engolida no curso inteiro. Quem le conclui
// que o corte comeca na zona. Nao comeca — a zona condiciona a RESPOSTA. Medido no
// mede_supressao.py: de tudo que o MOD tem, so o DOMINIO alcanca a supressao.
//
// Por que isto e portao e nao conferencia de uma vez: e frase de tela que descreve
// comportamento MEDIDO em outro lugar, e esse e o par que se solta sem dar sinal — uma
// edicao futura reescreve a observacao e nada reclama. A verificacao chama a propria
// alertas() do app, com um MOD montado aqui, em vez de procurar a frase no arquivo.
const eixoI = w.FONTES.indexOf('LY'), botI = w.FONTES.indexOf('CROSS');
const supCasos = [
  ['PASSIVO em eixo, THR_IN 50%', {passivo:1, fonte:eixoI, tin:10}, true,  true ],
  ['PASSIVO em botao',            {passivo:1, fonte:botI},          true,  false],
  ['PASSIVO sem ALFA, GAMA no L3',{passivo:1, gHold:w.BOTOES.indexOf('L3')}, true, false],
  ['ATIVO em eixo (controle)',    {passivo:0, fonte:eixoI, tin:10}, false, false],
];
console.log(`\n${'caso'.padEnd(32)} ${'alcance'.padEnd(8)} ${'BETA'.padEnd(6)} ok`);
console.log('-'.repeat(58));
let oksup = true;
supCasos.forEach(function(cs){
  const jx = JSON.parse(JSON.stringify(j));
  jx.mods[0] = Object.assign(w.modVazio(), {d1:1, dst:[1,0,0,0]}, cs[1]);
  const O = w.alertas(jx, 0).O.join(' | ');
  const alc = /corte do PASSIVO vale no dom\u00ednio inteiro/.test(O) &&
              /ligado ou desligado/.test(O) && /DELAY/.test(O);
  const bet = /n\u00e3o obedece ao BETA/.test(O) && /curso inteiro/.test(O);
  const ok = alc === cs[2] && bet === cs[3];
  if(!ok) oksup = false;
  console.log(`${cs[0].padEnd(32)} ${String(alc).padEnd(8)} ${String(bet).padEnd(6)} ${ok?'sim':'NAO (esperado '+cs[2]+'/'+cs[3]+')'}`);
});

// 1.0.44: O GESTO FANTASMA. Medido no mede_zeta.py (C1 a C5): suspender um MOD derruba o
// destino dele e devolve-lo o levanta, e quem le aquele botao com FISC+DLT recebe uma
// soltura seguida de um aperto, sem ninguem tocar em nada. Foi o que encerrava o
// acelerador travado do Daniel no GTA VI, e o app nao dizia nada.
// A LINHA FINA, que e o que esta verificacao guarda: so SUSPENDER produz o par de bordas.
// Desligar (EXCL, BLOK em FINALIZA) derruba e nao devolve, entao nao e a mesma coisa e
// nao pode acender o mesmo aviso — senao o aviso vira ruido e para de ser lido.
const bR1 = w.BOTOES.indexOf('R1'), dR1 = w.DESTINOS.indexOf('R1');
const bCI = w.BOTOES.indexOf('CIRCLE');
const fanCasos = [
  ['Y com ZETA BLOQ',                 {d1:1, dst:[dR1,0,0,0], bloq:[2]},              true ],
  ['Y com GAMA BLOK em BLOQUEIO',     {d1:1, dst:[dR1,0,0,0], gBlok:bCI},             true ],
  ['Y com GAMA BLOK em FINALIZA',     {d1:1, dst:[dR1,0,0,0], gBlok:bCI, finBlok:1},  false],
  ['Y com ZETA EXCL (desliga, nao devolve)', {d1:1, dst:[dR1,0,0,0], excl:[2]},       false],
  ['Y suspensivel, mas noutro dominio',{d2:1, dst:[dR1,0,0,0], bloq:[2]},             false],
  ['Y suspensivel, mas escreve outro botao', {d1:1, dst:[2,0,0,0], bloq:[2]},         false],
];
console.log(`\n${'gesto fantasma'.padEnd(42)} ${'avisa'.padEnd(6)} ok`);
console.log('-'.repeat(58));
let okfan = true;
function temFantasma(modX, modY){
  const jx = JSON.parse(JSON.stringify(j));
  jx.mods[0] = Object.assign(w.modVazio(), {d1:1, tipo:1, dst:[1,0,0,0]}, modX);
  jx.mods[1] = Object.assign(w.modVazio(), modY);
  for(let k = 2; k < jx.mods.length; k++) jx.mods[k] = w.modVazio();
  return /Gesto fantasma/.test(w.alertas(jx, 0).O.join(' | '));
}
const X_VE = {gAfter:bR1, gAfterT:0, finAfter:1, veAfter:1};
fanCasos.forEach(function(cs){
  const av = temFantasma(X_VE, cs[1]);
  const ok = av === cs[2];
  if(!ok) okfan = false;
  console.log(`${cs[0].padEnd(42)} ${String(av).padEnd(6)} ${ok?'sim':'NAO (esperado '+cs[2]+')'}`);
});
// O controle que fecha a porta dos dois lados: o MESMO par, sem o FISC+DLT no gatilho.
const semVe = temFantasma({gAfter:bR1, gAfterT:0, finAfter:1},
                          {d1:1, dst:[dR1,0,0,0], bloq:[2]});
if(semVe) okfan = false;
console.log(`${'o mesmo par, gatilho em FISC (controle)'.padEnd(42)} ${String(semVe).padEnd(6)} ${semVe?'NAO (esperado false)':'sim'}`);
// E o BLOK que enxerga tambem conta como vitima, nao so o AFTER.
const bBlok = temFantasma({gBlok:bR1, veBlok:1}, {d1:1, dst:[dR1,0,0,0], bloq:[2]});
if(!bBlok) okfan = false;
console.log(`${'a vitima e um BLOK com FISC+DLT'.padEnd(42)} ${String(bBlok).padEnd(6)} ${bBlok?'sim':'NAO (esperado true)'}`);

// 1.0.46: QUEM REARMA A RAJADA. TURBO com CICLOS contados mais ALFA mais gatilho de
// estado: a rajada encerra sozinha e o ALFA NAO a chama de novo, porque o Inst_Ativa
// passou a pertencer ao gatilho (regra da 1.0.13). Medido nas cenas D5/D6/D6b do
// mede_zeta.py. Cada controle abaixo derruba UMA clausula da condicao, para que a
// verificacao nao possa passar por acidente.
const fL2 = w.FONTES.indexOf('L2'), bSQ = w.BOTOES.indexOf('SQUARE');
const rajCasos = [
  ['ciclos + ALFA + gatilho de estado', {tipo:2, ciclos:1, fonte:fL2, gTog:bSQ},            true ],
  ['controle: ciclos ATIVO (nao conta)', {tipo:2, ciclos:0, fonte:fL2, gTog:bSQ},           false],
  ['controle: sem ALFA',                 {tipo:2, ciclos:1,            gTog:bSQ},           false],
  ['controle: gatilho em FINALIZA',      {tipo:2, ciclos:1, fonte:fL2, gTog:bSQ, finTog:1}, false],
  ['controle: sem gatilho nenhum',       {tipo:2, ciclos:1, fonte:fL2},                     false],
  ['controle: o DELTA e DIRECT',         {tipo:0, ciclos:1, fonte:fL2, gTog:bSQ},           false],
];
console.log(`\n${'quem rearma a rajada'.padEnd(42)} ${'avisa'.padEnd(6)} ok`);
console.log('-'.repeat(58));
let okraj = true;
rajCasos.forEach(function(cs){
  const jx = JSON.parse(JSON.stringify(j));
  jx.mods[0] = Object.assign(w.modVazio(), {d1:1, dst:[1,0,0,0]}, cs[1]);
  for(let k = 1; k < jx.mods.length; k++) jx.mods[k] = w.modVazio();
  const av = /quem rearma é o gatilho/.test(w.alertas(jx, 0).O.join(' | '));
  const ok = av === cs[2];
  if(!ok) okraj = false;
  console.log(`${cs[0].padEnd(42)} ${String(av).padEnd(6)} ${ok?'sim':'NAO (esperado '+cs[2]+')'}`);
});

// 1.0.47: A TELA AVISA NO MOMENTO DA ESCOLHA, e diz o MESMO que a auditoria.
// Num DIRECT sem ALFA o HOLD em ATE e o AFTER disparam depois da soltura e nao tem botao
// para acompanhar — o MOD nao produz saida. A auditoria avisa desde a 1.0.18; a frase na
// secao GAMA e nova. As duas leem a MESMA funcao (gamaSoltura), e esta verificacao existe
// para provar que elas nao divergem: o ultimo bloco compara as duas, caso por caso.
const bSQ2 = w.BOTOES.indexOf('SQUARE'), bTR = w.BOTOES.indexOf('TRIANGLE'), fL2b = w.FONTES.indexOf('L2');
const telaCasos = [
  ['so HOLD em ATE: muda nenhuma',        {gHold:bTR, gHoldM:1},                     'nenhuma'],
  ['so AFTER: muda nenhuma',              {gAfter:bTR, gAfterT:0},                   'nenhuma'],
  ['os dois inertes juntos',              {gHold:bTR, gHoldM:1, gAfter:bSQ2, gAfterT:0}, 'nenhuma'],
  ['TOGGLE + AFTER: so o AFTER e inerte', {gTog:bSQ2, gAfter:bTR, gAfterT:0},        'outros' ],
  ['controle: so TOGGLE',                 {gTog:bSQ2},                               ''       ],
  ['controle: AFTER marcado FINALIZA',    {gAfter:bTR, gAfterT:0, finAfter:1},       ''       ],
  ['controle: o mesmo COM ALFA',          {gHold:bTR, gHoldM:1, fonte:fL2b},         ''       ],
  ['controle: o DELTA e STATIC',          {gHold:bTR, gHoldM:1, tipo:1},             ''       ],
];
console.log(`\n${'a tela avisa do gatilho inerte'.padEnd(42)} ${'diz'.padEnd(8)} ok`);
console.log('-'.repeat(60));
let oktela = true;
function telaGama(mod){
  w.D.jogos[0].mods[0] = Object.assign(w.modVazio(), {d1:1, tipo:0, dst:[1,0,0,0]}, mod);
  w.tela = 'mod'; w.md = 0; w.render();
  const sec = Array.from(w.document.querySelectorAll('section'))
    .find(s => s.querySelector('h2') && s.querySelector('h2').textContent.trim() === 'GAMA');
  if(!sec) { console.log('  (a secao GAMA nao foi encontrada na tela)'); oktela = false; return ''; }
  const h = sec.querySelector('p.hint');
  return h ? h.textContent : '';
}
telaCasos.forEach(function(cs){
  const txt = telaGama(cs[1]);
  let diz = '';
  if(/não produz saída nenhuma/.test(txt)) diz = 'nenhuma';
  else if(/só os outros deste MOD produzem/.test(txt)) diz = 'outros';
  else if(txt) diz = '?';
  const ok = diz === cs[2];
  if(!ok) oktela = false;
  console.log(`${cs[0].padEnd(42)} ${(diz||'-').padEnd(8)} ${ok?'sim':'NAO (esperado '+(cs[2]||'nada')+')'}`);
});
// O par que fecha a porta: para um MOD com nome, destino e gatilho de estado, a TELA e a
// AUDITORIA tem de concordar. Divergencia aqui e exatamente o que a gamaSoltura evita.
let okpar = true;
telaCasos.forEach(function(cs){
  const txt = telaGama(cs[1]);
  const jx = JSON.parse(JSON.stringify(w.D.jogos[0]));
  const au = w.alertas(jx, 0);
  const naAud = /acompanha o botão do gatilho|com o botão já solto/.test(
    au.A.concat(au.O).join(' | '));
  if(!!txt !== naAud) { okpar = false;
    console.log(`  DIVERGEM em "${cs[0]}": tela=${!!txt} auditoria=${naAud}`); }
});
console.log(`${'tela e auditoria concordam nos 8 casos'.padEnd(42)} ${String(okpar).padEnd(8)} ${okpar?'sim':'NAO'}`);

// 1.0.50: QUEM ENCERRA QUEM, PELO DELTA. Um gatilho com FISC+DLT em MODO:FINALIZA e
// acionado pela SAIDA de outro MOD. A relacao nao mora no ZETA e nao aparece em nenhuma
// das duas telas — e por isso que ela e uma observacao e nao um alerta: o que falta nao
// e um juizo, e a LISTA. Cada controle abaixo derruba UMA clausula.
// A SEGUNDA METADE desta verificacao e a DIRECAO: o mesmo par visto do outro lado tem de
// dizer "este MOD encerra outro", e nao "encerrado por". Uma conta so, lida dos dois
// lados, e a troca dos dois sentidos passaria verde num teste que olhasse um lado.
const bR1e = w.BOTOES.indexOf('R1'), dR1e = w.DESTINOS.indexOf('R1'),
      dL1e = w.DESTINOS.indexOf('L1'), dCRe = w.DESTINOS.indexOf('CROSS');
const VITIMA = {d1:1, tipo:1, dst:[dL1e,0,0,0], gAfter:bR1e, gAfterT:0, finAfter:1, veAfter:1};
function encCasos(vit, emi){
  const jx = JSON.parse(JSON.stringify(j));
  jx.mods[0] = Object.assign(w.modVazio(), VITIMA, vit);
  jx.mods[1] = Object.assign(w.modVazio(), {d1:1, tipo:1, dst:[dR1e,0,0,0]}, emi);
  for(let k = 2; k < jx.mods.length; k++) jx.mods[k] = w.modVazio();
  const v = w.alertas(jx, 0).O.join(' | '), e = w.alertas(jx, 1).O.join(' | ');
  return { sofre: /Encerrado por outro MOD/.test(v), causa: /Este MOD encerra outro/.test(e),
           txt: v };
}
const encLista = [
  ['AFTER em FINALIZA com FISC+DLT',        {},                          {},            true ],
  ['controle: o gatilho em ALTERNA',        {finAfter:0},                {},            false],
  ['controle: o gatilho em FISC',           {veAfter:0},                 {},            false],
  ['controle: o emissor noutro dominio',    {},                          {d1:0, d2:1},  false],
  ['controle: o emissor escreve outro btn', {},                          {dst:[dCRe,0,0,0]}, false],
  ['controle: o botao e destino da vitima', {dst:[dR1e,0,0,0]},          {},            false],
  ['a vitima e um BLOK em FINALIZA',        {gAfter:0, gBlok:bR1e, veBlok:1, finBlok:1}, {}, true ],
  ['controle: o mesmo BLOK em BLOQUEIO',    {gAfter:0, gBlok:bR1e, veBlok:1},           {}, false],
];
console.log(`\n${'quem encerra quem, pelo DELTA'.padEnd(42)} ${'sofre'.padEnd(6)} ${'causa'.padEnd(6)} ok`);
console.log('-'.repeat(64));
let okenc = true;
encLista.forEach(function(cs){
  const r = encCasos(cs[1], cs[2]);
  // a direcao: os dois lados da MESMA relacao acendem juntos, sempre
  const ok = r.sofre === cs[3] && r.causa === cs[3];
  if(!ok) okenc = false;
  console.log(`${cs[0].padEnd(42)} ${String(r.sofre).padEnd(6)} ${String(r.causa).padEnd(6)} ${ok?'sim':'NAO (esperado '+cs[3]+' nos dois)'}`);
});
// e o texto nomeia o MOD e o gatilho, nao so "outro MOD": e a lista que e o conteudo
const rTxt = encCasos({}, {}).txt;
const okTxt = /MOD_02 \(AFTER no <em>R1<\/em>\)/.test(rTxt);
if(!okTxt) okenc = false;
console.log(`${'o aviso nomeia o MOD e o gatilho'.padEnd(42)} ${String(okTxt).padEnd(13)} ${okTxt?'sim':'NAO'}`);

// 1.0.51: O NOME DO MOD, E AS DUAS VIAS. O nome vai para os const string LBL_nn pelo
// scriptCompleto (o download) e pelo codigo() (a via de colar). O defeito que esta
// verificacao existe para pegar e o da 1.0.11, que o projeto ja pagou uma vez: o MODE_S
// saia "D1".."D4" numa via e certo na outra, e ninguem viu. Aqui as duas lêem a MESMA
// lista (o lbls()), e o teste confere que o que sai delas e igual.
console.log(`\n${'o nome do MOD'.padEnd(46)} ${'resultado'.padEnd(16)} ok`);
console.log('-'.repeat(72));
let oknom = true;
function conf(nome, vis, ok){
  if(!ok) oknom = false;
  console.log(`${nome.padEnd(46)} ${String(vis).slice(0,16).padEnd(16)} ${ok?'sim':'NAO'}`);
}
const jn = JSON.parse(JSON.stringify(j));
for(let k = 0; k < jn.mods.length; k++) jn.mods[k] = w.modVazio();
jn.mods[0] = Object.assign(w.modVazio(), {d1:1, tipo:0, dst:[1,0,0,0], nome:'SPRINT'});
jn.mods[4] = Object.assign(w.modVazio(), {d1:1, tipo:0, dst:[2,0,0,0]});
conf('com nome, o rotulo e o nome', w.rotMod(jn, 0), w.rotMod(jn, 0) === 'SPRINT');
conf('sem nome, o rotulo e MOD_nn', w.rotMod(jn, 4), w.rotMod(jn, 4) === 'MOD_05');
// o saneamento: acento, aspas, /* e o corte. O OLED do Cronus so tem ASCII 32..126.
conf('acento vira a letra sem acento', w.limpaMod('Veículo'), w.limpaMod('Veículo') === 'Veiculo');
conf('corta no MAXMOD', w.limpaMod('ABCDEFGHIJ'), w.limpaMod('ABCDEFGHIJ').length === w.MAXMOD);
conf('aspas nao sobrevivem', JSON.stringify(w.limpaMod('a"b')), !/["\\]/.test(w.limpaMod('a"b')));
conf('/* nao abre comentario', w.limpaMod('a/*b'), !/\/\*/.test(w.limpaMod('a/*b')));
// AS DUAS VIAS. O download troca a linha dentro do molde (que tem DOIS LBL por linha); a
// via de colar emite a linha pronta. O texto do const string tem de ser o mesmo nas duas.
const sc = w.scriptCompleto(jn), co = w.codigo(jn);
function lbl(txt, nn){
  const m = new RegExp('const string LBL_' + nn + ' = "([^"]*)";').exec(txt);
  return m ? m[1] : null;
}
conf('o download leva o nome', lbl(sc, '01'), lbl(sc, '01') === 'SPRINT');
conf('a via de colar leva o mesmo', lbl(co, '01'), lbl(co, '01') === lbl(sc, '01'));
conf('MOD sem nome fica MOD_nn no script', lbl(sc, '05'), lbl(sc, '05') === 'MOD_05');
conf('e nao entra na via de colar', lbl(co, '05'), lbl(co, '05') === null);
// nenhum LBL do script baixado pode passar do teto, qualquer que seja o que foi digitado
const jx = JSON.parse(JSON.stringify(jn));
jx.mods[0].nome = 'ACELERADOR DO CARRO';
const todos = (w.scriptCompleto(jx).match(/const string LBL_\d\d = "([^"]*)";/g) || [])
  .map(function(l){ return /"([^"]*)"/.exec(l)[1] });
const maior = todos.reduce(function(a, b){ return b.length > a.length ? b : a }, '');
conf('nenhum LBL passa do MAXMOD', maior.length, todos.length > 0 && maior.length <= w.MAXMOD);
// e o script gerado com um nome cheio de armadilhas continua com as aspas equilibradas
jx.mods[4] = Object.assign(w.modVazio(), {d1:1, tipo:0, dst:[2,0,0,0], nome:'a"/*b'});
const lin = w.scriptCompleto(jx).split('\n').filter(function(l){ return /LBL_05/.test(l) })[0] || '';
conf('nome hostil nao quebra a linha', lin.trim().slice(0, 16),
  (lin.match(/"/g) || []).length % 2 === 0 && !/\/\*/.test(lin));
// a AUDITORIA passou a nomear o MOD pelo nome: era por ela que MOD_07 aparecia cru
const jz = JSON.parse(JSON.stringify(jn));
jz.mods[0].excl = [4]; jz.mods[0].bloq = [4];
const txtz = w.alertas(jz, 0).O.concat(w.alertas(jz, 0).A).join(' | ');
jz.mods[4].nome = 'MIRA';
const txtn = w.alertas(jz, 0).O.concat(w.alertas(jz, 0).A).join(' | ');
conf('a auditoria nomeia o alvo pelo nome', /MIRA/.test(txtn), /MIRA/.test(txtn));
conf('e diz MOD_nn quando ele nao tem nome', /MOD_05/.test(txtz), /MOD_05/.test(txtz));
// e copiar/colar leva o nome: ele e campo do MOD como qualquer outro
w.D.jogos[0] = jn; w.jg = 0; w.copiaMod(jn, 0);
conf('a area de transferencia leva o nome', w.COPIA.mod.nome, w.COPIA.mod.nome === 'SPRINT');

// ===== 1.0.52: O MODO POR ENTRADA =====
// O que esta secao tem de provar, e que nada antes dela provava: que cada entrada de um
// MOD PASSIVO tem o seu proprio campo, que o bit vai para a posicao certa do Fin_NN, e que
// ele NAO vale quando nao deveria (MOD em ATIVO, gatilho inexistente).
let okcru = true;
function cru(nome, vis, ok){
  if(!ok) okcru = false;
  console.log(`${nome.padEnd(52)} ${String(vis).slice(0,14).padEnd(14)} ${ok?'sim':'NAO'}`);
}
// A ORDEM DAS DUAS LISTAS E O LAYOUT DOS BITS. As duas sao indexadas pelo Gatilho_Idx no
// script (SHIFT_VE + g e SHIFT_SUP + g), entao reordenar uma sem a outra reescreve a
// configuracao de todo mundo em silencio. Em vez de derivar SUP de VE com cirurgia no nome
// da chave, o portao exige que elas digam os mesmos gatilhos na mesma ordem.
const gVE = w.VE.map(function(g){ return g[0] }).join(',');
const gSUP = w.SUP.map(function(g){ return g[0] }).join(',');
cru('SUP e VE indexam os mesmos gatilhos, na mesma ordem', gSUP, gSUP === gVE);
cru('e a chave de SUP nunca colide com a de VE', w.SUP[0][1],
  w.SUP.every(function(g, k){ return g[1] !== w.VE[k][1] }));

// os cinco bits, um por um, na posicao que o SHIFT_SUP = 10 do script espera
const base = {d1:1, passivo:1, tipo:1, dst:[w.DESTINOS.indexOf('SQUARE'),0,0,0],
  g2clk:w.BOTOES.indexOf('L1'), gTog:w.BOTOES.indexOf('L3'),
  gHold:w.BOTOES.indexOf('CROSS'), gAfter:w.BOTOES.indexOf('CIRCLE'),
  gBlok:w.BOTOES.indexOf('R1')};
function sup(extra){ return w.supReal(Object.assign({}, w.modVazio(), base, extra || {})) }
cru('sem excecao, supReal e zero', sup(), sup() === 0);
[['at2clk',0],['atTog',1],['atHold',2],['atAfter',3],['atBlok',4]].forEach(function(par){
  const e = {}; e[par[0]] = 1;
  cru('o bit de ' + par[0] + ' e o 10+' + par[1], sup(e), sup(e) === (1024 << par[1]));
});
cru('os cinco juntos somam os bits 10..14', sup({at2clk:1,atTog:1,atHold:1,atAfter:1,atBlok:1}),
  sup({at2clk:1,atTog:1,atHold:1,atAfter:1,atBlok:1}) === (31 * 1024));

// OS TRES CONTROLES. Um bit que vale onde nao deveria e pior que um bit que falta: ele
// diria ao aparelho para soltar um botao que a pessoa pediu para calar.
cru('controle: MOD em ATIVO zera tudo', sup({passivo:0, atHold:1}), sup({passivo:0, atHold:1}) === 0);
cru('controle: gatilho inexistente nao gera bit', sup({gHold:0, atHold:1}),
  sup({gHold:0, atHold:1}) === 0);
cru('controle: a chave desligada nao gera bit', sup({atHold:0}), sup({atHold:0}) === 0);

// O SCRIPT GERADO. Atencao a uma diferenca em relacao a secao dos nomes acima: o LBL tem
// DUAS vias independentes (scriptCompleto troca a linha do molde, codigo emite a linha
// pronta) e por isso la se comparam as duas. O Zeta_Fin tem UM emissor so, o configGpc,
// consumido pelo download e pelo bloco "2 - Configuracao dos MODs" da tela. Comparar o
// configGpc consigo mesmo seria um teste que nao pode falhar; o que se verifica aqui e o
// emissor E que o download de fato carrega o que ele emitiu.
const jc = JSON.parse(JSON.stringify(j));
for(let k = 0; k < jc.mods.length; k++) jc.mods[k] = w.modVazio();
jc.mods[0] = Object.assign(w.modVazio(), base, {atHold:1});
const fz = w.finReal(jc.mods[0]) | w.veReal(jc.mods[0]) | w.supReal(jc.mods[0]);
const reZ = new RegExp('Zeta_Fin\\(1, ' + fz + '\\)');
cru('o emissor poe o bit no Zeta_Fin', fz, reZ.test(w.configGpc(jc)));
cru('e o download carrega o que ele emitiu', fz, reZ.test(w.scriptCompleto(jc)));
// e o controle: sem a excecao a palavra tem de ser OUTRA, senao o bit nao estava ali
const jk = JSON.parse(JSON.stringify(jc)); delete jk.mods[0].atHold;
cru('controle: sem a excecao o Zeta_Fin muda', !reZ.test(w.configGpc(jk)), !reZ.test(w.configGpc(jk)));

// A NORMALIZACAO: conserta se existir, apaga se desligada, e NUNCA cria. A chave nova em
// todo MOD mudaria o selo de todo jogo — e foi por isso que o veBlok ficou de fora da
// lista por oito versoes, achado ao escrever esta secao.
const jnm = {jogos:[JSON.parse(JSON.stringify(jc))]};
jnm.jogos[0].mods[0].atTog = true;      // booleano vindo de JSON editado a mao
jnm.jogos[0].mods[0].atAfter = 0;       // desligada: tem de desaparecer
w.normaliza(jnm);
const m0 = jnm.jogos[0].mods[0];
cru('a normalizacao conserta o booleano', m0.atTog, m0.atTog === 1);
cru('a normalizacao apaga a desligada', 'atAfter' in m0, !('atAfter' in m0));
cru('a normalizacao nao cria as cinco', Object.keys(w.modVazio()).filter(function(k){
  return /^at(2clk|Tog|Hold|After|Blok)$/.test(k) }).length,
  !w.SUP.some(function(g){ return g[1] in w.modVazio() }));
cru('e o veBlok entrou na mesma lista', (function(){
  const z = {jogos:[JSON.parse(JSON.stringify(jc))]};
  z.jogos[0].mods[0].veBlok = true; w.normaliza(z);
  return z.jogos[0].mods[0].veBlok })(), (function(){
  const z = {jogos:[JSON.parse(JSON.stringify(jc))]};
  z.jogos[0].mods[0].veBlok = true; w.normaliza(z);
  return z.jogos[0].mods[0].veBlok === 1 })());

// A AUDITORIA nomeia a entrada que escapa, e o BOTAO dela — porque a pergunta de quem
// confere a tela contra o jogo e sempre "qual botao".
const ja = JSON.parse(JSON.stringify(jc));
const ta = w.resumo(ja, 0).join(' | ');
cru('a auditoria diz MODO ATIVO e nomeia o botao', /MODO <em>ATIVO<\/em> em HOLD \(CROSS\)/.test(ta),
  /MODO <em>ATIVO<\/em> em HOLD \(CROSS\)/.test(ta));
const jb = JSON.parse(JSON.stringify(jc)); delete jb.mods[0].atHold;
const tb = w.resumo(jb, 0).join(' | ');
cru('controle: sem excecao a auditoria nao diz nada disso', /MODO <em>ATIVO/.test(tb),
  !/MODO <em>ATIVO/.test(tb));

// A LINHA CURTA da lista de MODs (resumoLista), que e outra funcao e outro texto: ela
// marca o gatilho com a palavra do campo, e SO o gatilho que tem a excecao.
const rz = w.resumoLista(ja.mods[0]);
cru('a linha curta marca ATIVO no gatilho certo', /HOLD CROSS[^,]*ATIVO/.test(rz),
  /HOLD CROSS[^,]*ATIVO/.test(rz));
cru('e nao marca os outros quatro', rz.replace(/.*HOLD/, '').slice(0, 14),
  !/2CLK L1[^,]*ATIVO/.test(rz) && !/TOG L3[^,]*ATIVO/.test(rz) &&
  !/AFTER CIRCLE[^,]*ATIVO/.test(rz) && !/BLOK R1[^,]*ATIVO/.test(rz));

// A ETIQUETA RAM: estes bits vivem no Fin_NN, logo nao sobrevivem a um desligamento sem o
// app. O temVolatil e a listaVolatil tem de dizer as MESMAS coisas (licao da v7e).
const so = Object.assign(w.modVazio(), {d1:1, passivo:1, tipo:0,
  dst:[w.DESTINOS.indexOf('SQUARE'),0,0,0], gHold:w.BOTOES.indexOf('CROSS'), atHold:1});
cru('um MOD que so tem a excecao ganha a etiqueta RAM', w.temVolatil(so), !!w.temVolatil(so));
cru('e a listaVolatil a cita', w.listaVolatil(so).join(','),
  w.listaVolatil(so).some(function(x){ return /MODO por entrada/.test(x) }));

process.exit(tudo && okv && !g34 && okn && !estouro && oksup && okfan && okraj && oktela && okpar && okenc && oknom && okcru ? 0 : 1);
