/* banco.c — o banco de medicao de RESPOSTA do D-Sig.
 *
 * POR QUE ESTE ARQUIVO EXISTE. As nove verificacoes de comportamento do portao respondem
 * SIM ou NAO: o destino subiu, o prazo venceu, a mascara nao truncou. Nenhuma delas diz
 * QUANTOS MILISSEGUNDOS. E "quantos" e a pergunta de quem joga com o corpo limitado: entre
 * encostar no botao e o jogo receber o sinal, quanto tempo passa, e esse tempo e sempre o
 * mesmo?
 *
 * Isto nao e um teste — nao reprova nada. E um instrumento: recebe uma configuracao e um
 * roteiro de entrada, e devolve cada transicao de saida com a hora em que aconteceu.
 *
 * O RELOGIO. get_rtime() = RT = 10 ms, o quadro do Cronus. Toda medida sai em multiplos
 * de 10, e a resolucao do instrumento e o proprio quadro: 10 ms. Quem ancora isso no
 * hardware e o TURBO do MOD_11 do molde, o unico numero deste projeto medido nos dois
 * lugares: 150/50/150/50/150/50/250 ms aqui, 149,8/50,1 ms no PLOT do Device Monitor.
 *
 * O PROTOCOLO, uma ordem por linha, na entrada padrao:
 *   SP n a b c   semeia o MOD n com os tres inteiros que o spvars() do APP produziu.
 *                Serve a linha RAM. Na linha ANTIGA o init carrega da EEPROM e passa por
 *                cima: ali a semeadura e por E, abaixo.
 *   E i v        escreve a celula i da EEPROM (PVAR[i]). A linha antiga guarda o MOD n
 *                em i = 3(n-1)+1, 3(n-1)+2, 3(n-1)+3, e a celula 64 e a marca de
 *                "migrado", que precisa valer 1 para o init aceitar o que esta gravado.
 *   BOOT         gpc_init, 40 quadros, Switch_Mode(1), 3 quadros, e o relogio em 0
 *   BOOT0        o mesmo SEM ligar dominio nenhum — que e como o aparelho REALMENTE
 *                liga: CurrentMode nasce 0. Serve para medir o controle nativo.
 *   Z n e a b    as tres mascaras de ZETA do MOD n (excl, assoc, bloq), cada uma um
 *                bitmap de MODs: bit 0 = MOD_01. ELAS NAO MORAM NAS TRES SPVARs — sao
 *                mascaras proprias, e o Config_Zeta() do init as zera. Por isso vem
 *                DEPOIS do BOOT, e exigem SUJO para o Recalc_Mascaras refazer o resto.
 *   F n v        o Fin_nn do MOD n: FINALIZA nos bits 0-3, VE nos bits 4-7, na ordem do
 *                Gatilho_Idx (0/4=2CLK 1/5=TOGGLE 2/6=HOLD 3/7=AFTER). TAMBEM NAO MORA NAS
 *                SPVARs: o app o emite em Zeta_Fin(), dentro do Config_Zeta, ao lado do
 *                ZETA, porque Zeta_Um ja gasta os quatro parametros que este projeto se
 *                permite. Sem esta ordem o banco media ALTERNA onde a tela dizia FINALIZA
 *                — e a culpa era do banco: o Fin ficava em zero.
 *   L n v        o botao do BLOK do MOD n (1-based, como Set_Blok espera). Mesmo motivo.
 *   SUJO         marca Cfg_Sujo (preciso depois de semear ZETA apos o BOOT)
 *   W b [b...]   passa a observar estas saidas (indices do gpcrt.h)
 *   I b v        poe a entrada b no valor v, no instante corrente
 *   S ms         anda ms milissegundos (arredondado para baixo no quadro)
 *   D n          GARANTE o dominio n ativo (1..4). O Switch_Mode do script e ALTERNADOR:
 *                chamado com o dominio que ja esta ligado, ele DESLIGA tudo. Entao aqui
 *                so chama quando precisa. (Primeira medicao deste banco mediu isso sem
 *                saber: um MOD do D1 "nao respondia no D1".)
 *   X n          o Switch_Mode CRU, alternador, para medir o desligamento
 *   T0           zera o relogio (as ordens de semear ZETA gastam quadros; sem isto toda
 *                medida com ZETA sai com 30 ms de deslocamento constante)
 *   M            marca o instante corrente na saida, para o leitor se achar
 *   V            imprime o ESTADO INTERNO: dominio ativo, os dois menus e a mascara de
 *                MODs ativos. Sem isto, toda pergunta sobre "o estado sobreviveu?" so
 *                pode ser respondida por inferencia a partir da saida — e inferencia
 *                sobre estado interno e exatamente o que este projeto nao aceita.
 *   C            zera o contador de chamadas de funcao e passa a contar
 *   P            imprime "# chamadas <n> em <q> quadros"
 *
 * O CONTADOR DE CHAMADAS. O m.c (o script transpilado) e compilado com
 * -finstrument-functions; o banco.c nao. Entao o contador conta exatamente as chamadas de
 * funcao DO SCRIPT, e nada do instrumento. Nao e tempo de CPU do Cronus — e a unidade em
 * que o GPC cobra: cada chamada e um desvio no bytecode. Serve para comparar duas
 * configuracoes no MESMO instrumento, nao para prever microssegundos.
 *   Q            encerra
 * Saida: "t b v" a cada mudanca de saida observada, e "@ t" para cada M. O "t" conta de 0
 * no fim do BOOT.
 *
 * uso: banco < roteiro
 */
#include "gpcrt.h"
#include <string.h>
int IV[64], OV[64], PV[64], PT[64], RT=10, PVAR[128]; long OPS=0;
int RUMB=0, RUMBF=0, LEDS[4]; int SCREEN=0, CLS=0, PRINTS=0; long NGET=0, NSET=0;
void gpc_init(void); void gpc_main(void); int Switch_Mode(int m);
int Set_Spvar_A(int,int); int Set_Spvar_B(int,int); int Set_Spvar_C(int,int);
int Set_F1_Excl(int,int); int Set_F1_Assoc(int,int); int Set_F1_Bloq(int,int);
extern int Cfg_Sujo;
extern int CurrentMode;
extern int MenuLevel; extern int MenuDin; extern int Inst_Ativa; extern int Total_Inst;

static int T = 0;                 /* o relogio, em ms, zerado no fim do BOOT */
long CHAM = 0; int CONTA = 0, QUADROS = 0;
void __cyg_profile_func_enter(void *a, void *b) __attribute__((no_instrument_function));
void __cyg_profile_func_exit (void *a, void *b) __attribute__((no_instrument_function));
void __cyg_profile_func_enter(void *a, void *b) { (void)a; (void)b; if (CONTA) CHAM++; }
void __cyg_profile_func_exit (void *a, void *b) { (void)a; (void)b; }
static int obs[32], nobs = 0, ult[32];

/* Um quadro do Cronus: envelhece os tempos de botao, copia entrada em saida, roda o
   script, e so DEPOIS guarda o estado anterior — a mesma ordem dos outros harnesses,
   porque e dela que o event_press depende. */
static void quadro(void) {
  int i;
  for (i = 0; i < 64; i++) { if ((IV[i]!=0) != (PV[i]!=0)) PT[i]=0; else PT[i]+=RT; OV[i]=IV[i]; }
  gpc_main();
  for (i = 0; i < nobs; i++)
    if (OV[obs[i]] != ult[i]) { printf("%d %d %d\n", T, obs[i], OV[obs[i]]); ult[i] = OV[obs[i]]; }
  for (i = 0; i < 64; i++) PV[i] = IV[i];
  T += RT; if (CONTA) QUADROS++;
}

int main(void) {
  char c[16]; int n, a, b, v, i;
  while (scanf("%15s", c) == 1) {
    if      (!strcmp(c, "SP"))   { scanf("%d %d %d %d", &n, &a, &b, &v);
                                   Set_Spvar_A(n,a); Set_Spvar_B(n,b); Set_Spvar_C(n,v); }
    else if (!strcmp(c, "E"))    { scanf("%d %d", &a, &v); if (a >= 0 && a < 128) PVAR[a] = v; }
    else if (!strcmp(c, "BOOT")) { gpc_init();
                                   /* o relogio corre durante o boot e so depois zera: o
                                      que se mede e resposta, nao partida */
                                   for (i=0;i<40;i++) quadro();
                                   Switch_Mode(1);
                                   for (i=0;i<3;i++) quadro();
                                   T = 0;
                                   for (i=0;i<nobs;i++) ult[i] = OV[obs[i]]; }
    else if (!strcmp(c, "Z"))    { int e, as, bl; scanf("%d %d %d %d", &n, &e, &as, &bl);
                                   Set_F1_Excl(n,e); Set_F1_Assoc(n,as); Set_F1_Bloq(n,bl); }
    else if (!strcmp(c, "F"))    { scanf("%d %d", &n, &v); Set_Fin(n, v); }
    else if (!strcmp(c, "L"))    { scanf("%d %d", &n, &v); Set_Blok(n, v); }
    else if (!strcmp(c, "BOOT0")) { gpc_init();
                                   for (i=0;i<43;i++) quadro();
                                   T = 0;
                                   for (i=0;i<nobs;i++) ult[i] = OV[obs[i]]; }
    else if (!strcmp(c, "SUJO")) { Cfg_Sujo = 1; for (i=0;i<3;i++) quadro(); }
    /* 1.0.39: a janela do segundo clique. E do JOGO, nao do MOD: nao viaja nos SPVARs, o
       app a emite no Config_Inicial com Dc_Cfg(). Sem esta ordem o banco so mediria o
       padrao, e a tabela de sete valores ficaria sem coluna de banco. */
    else if (!strcmp(c, "J"))    { scanf("%d", &a); Dc_Cfg(a); }
    else if (!strcmp(c, "W"))    { /* o resto da linha sao indices */
                                   int ch; nobs = 0;
                                   while ((ch = getchar()) != '\n' && ch != EOF) {
                                     if (ch==' '||ch=='\t') continue;
                                     ungetc(ch, stdin);
                                     if (scanf("%d", &a) != 1) break;
                                     if (nobs < 32) { obs[nobs] = a; ult[nobs] = -999; nobs++; } } }
    else if (!strcmp(c, "D"))    { scanf("%d", &a); if (CurrentMode != a) Switch_Mode(a); }
    else if (!strcmp(c, "X"))    { scanf("%d", &a); Switch_Mode(a); }
    else if (!strcmp(c, "I"))    { scanf("%d %d", &a, &v); IV[a] = v; }
    else if (!strcmp(c, "S"))    { scanf("%d", &a); for (i = a/RT; i > 0; i--) quadro(); }
    else if (!strcmp(c, "T0"))   { T = 0; }
    else if (!strcmp(c, "M"))    { printf("@ %d\n", T); }
    else if (!strcmp(c, "V"))    { printf("$ %d dom=%d menu=%d cfg=%d ativos=%d total=%d\n",
                                   T, CurrentMode, MenuLevel, MenuDin, Inst_Ativa, Total_Inst); }
    else if (!strcmp(c, "C"))    { CHAM = 0; QUADROS = 0; CONTA = 1; }
    else if (!strcmp(c, "P"))    { printf("# chamadas %ld em %d quadros\n", CHAM, QUADROS); }
    else if (!strcmp(c, "Q"))    { break; }
  }
  return 0;
}
