/* gama.c — a tela do GAMA no OLED, navegada pelo controle (1.0.28).
 *
 * POR QUE ESTE ARQUIVO EXISTE. A opcao "o gatilho enxerga o DELTA" entrou na 1.0.23 e a
 * verificacao 23 do portao provava o MOTOR dela. Ninguem provava a TELA — e nao havia
 * tela: o campo era configuravel no app, viajava no script, era obedecido pelo Cronus e
 * era invisivel no aparelho. Cinco versoes assim, com o portao verde. Um teste que
 * exercita o motor nao prova o menu, e foi o Daniel que achou isso usando o aparelho.
 *
 * O que ele navega, como uma pessoa navegaria:
 *   1. cria um MOD do zero (EEPROM vazia), entra nele e chega ao GAMA
 *   2. no AFTER: poe o botao em R2, desce ate o VE, troca e confere que o bit do VE
 *      mudou SEM levar o do ALT/FIN junto — eles moram na mesma palavra (SHIFT_VE)
 *   3. confere que o valor chega ao MOD (Get_Fin) ao sair da tela
 *   4. no HOLD, que tem cinco campos: a janela desliza no quinto e volta no primeiro
 *   5. no BLOK, que ganhou MODO e VE na 1.0.44: confere que o MODO mexe no bit 9 e NAO
 *      no bit 4, que e o VE do 2CLK — Gatilho_Idx(4) vale 4, e sem o desvio por
 *      Gc_Tipo==4 o campo compartilhado apagaria a opcao de outro gatilho em silencio
 *
 * Uma versao sem o campo REPROVA aqui: ou o cursor nao alcanca a posicao do VE
 * (Gc_Ultimo menor), ou o RIGHT na ultima linha mexe no ALT/FIN em vez do VE.
 *
 * uso: gama        sai 0 se tudo bate
 */
#include "gpcrt.h"
#include <string.h>
int IV[64], OV[64], PV[64], PT[64], RT=10, PVAR[128]; long OPS=0;
int RUMB=0, RUMBF=0, LEDS[4]; int SCREEN=0, CLS=0, PRINTS=0; long NGET=0, NSET=0;
void gpc_init(void); void gpc_main(void); int Switch_Mode(int m);
int Get_Fin(int n); int Gc_Ultimo(int t); int Get_Gatilho_FinalAfter_Btn(int n);
int Get_Blok(int n);
extern int MenuDin, MenuCursor, Wz_SubCursor, Wz_ScrTop, Wz_Fin, Total_Inst;
extern int Wz_Gatilho_Lista_Cur, Wz_Gatilho_FA_Btn, Wz_Blok;
static void step(int n){int i,t; for(t=0;t<n;t++){ for(i=0;i<64;i++){ if((IV[i]!=0)!=(PV[i]!=0))PT[i]=0; else PT[i]+=RT; OV[i]=IV[i]; } gpc_main(); for(i=0;i<64;i++)PV[i]=IV[i]; }}
static void tap(int b){IV[b]=100;step(2);IV[b]=0;step(2);}
#define R1 3
#define OPT 16
#define X 6
#define LT 12
#define RTB 13
#define UP 10
#define DN 11
#define L1 0
#define SHIFT_VE 4
#define SHIFT_BLK_FIN 9
static int falhas=0;
static void ver(const char*n,int ok){printf("  %s  %s\n",ok?"ok ":"NAO",n); if(!ok)falhas++;}
/* o bit do VE e o do ALT/FIN do gatilho g, dentro da palavra em edicao */
static int ve_de(int g){ return (Wz_Fin >> (SHIFT_VE + g)) & 1; }
static int fin_de(int g){ return (Wz_Fin >> g) & 1; }
int main(void){
  int i;
  memset(PVAR,0,sizeof(PVAR));
  PVAR[64]=1;                                   /* migrado; selo 0; nenhum MOD */
  gpc_init(); step(40); Switch_Mode(1); step(3);
  /* --- 1. criar um MOD do zero e chegar ao GAMA --- */
  IV[R1]=100; tap(OPT); IV[R1]=0; step(3);
  ver("R1+OPTIONS abre a lista (MenuDin 1)", MenuDin==1);
  ver("a EEPROM vazia nao tem MOD nenhum", Total_Inst==0);
  tap(X); ver("X no [+] cria o MOD_01", Total_Inst==1);
  tap(X); ver("X de novo entra nele, nos DOMINIOS (36)", MenuDin==36);
  tap(R1); ver("R1 vai ao ALFA (100)", MenuDin==100);
  tap(R1); ver("R1 vai ao BETA (101)", MenuDin==101);
  tap(R1); ver("R1 vai a lista do GAMA (102)", MenuDin==102);
  ver("a lista do GAMA abre no 2CLK", Wz_Gatilho_Lista_Cur==0);
  /* --- 2. o AFTER: quatro posicoes, e a ultima e o VE --- */
  for(i=0;i<3;i++) tap(DN);
  ver("DOWN 3x na lista chega ao AFTER", Wz_Gatilho_Lista_Cur==3);
  tap(X); ver("X abre a config do AFTER (103)", MenuDin==103);
  ver("o AFTER tem QUATRO posicoes: botao, tempo, ALT/FIN, VE", Gc_Ultimo(3)==3);
  ver("a tela abre no topo, sem rolagem herdada", Wz_SubCursor==0 && Wz_ScrTop==0);
  for(i=0;i<5;i++) tap(RTB);
  ver("RIGHT 5x no botao do AFTER poe o R2 (indice 5)", Wz_Gatilho_FA_Btn==5);
  for(i=0;i<3;i++) tap(DN);
  ver("DOWN 3x chega a ultima posicao, o VE", Wz_SubCursor==3);
  ver("o VE de um MOD novo nasce em FISICO", ve_de(3)==0);
  int fin_antes = fin_de(3);
  tap(RTB);
  ver("RIGHT no VE liga o +DELTA", ve_de(3)==1);
  ver("e NAO mexeu no ALT/FIN, que mora na mesma palavra", fin_de(3)==fin_antes);
  tap(LT);
  ver("LEFT no VE volta a FISICO (o campo alterna nos dois sentidos)", ve_de(3)==0);
  tap(RTB);
  ver("RIGHT liga de novo, para conferir a gravacao", ve_de(3)==1);
  /* a posicao 2 e o ALT/FIN: tem de mexer no OUTRO bit, e nao no VE */
  tap(UP);
  ver("UP sai do VE e vai ao ALT/FIN (posicao 2)", Wz_SubCursor==2);
  tap(RTB);
  ver("RIGHT no ALT/FIN troca o ALT/FIN", fin_de(3)!=fin_antes);
  ver("e NAO apaga o VE que acabou de ser posto", ve_de(3)==1);
  /* --- 3. o valor chega ao MOD ao sair da tela --- */
  tap(L1); ver("L1 volta a lista do GAMA (102)", MenuDin==102);
  ver("o botao do AFTER foi gravado no MOD", Get_Gatilho_FinalAfter_Btn(1)==5);
  ver("o bit do VE do AFTER foi gravado no MOD", (Get_Fin(1)>>(SHIFT_VE+3))&1);
  ver("o bit do ALT/FIN do AFTER tambem", ((Get_Fin(1)>>3)&1)==(fin_antes?0:1));
  /* --- 4. o HOLD tem cinco campos: a janela desliza --- */
  tap(UP); ver("UP na lista do GAMA vai ao HOLD", Wz_Gatilho_Lista_Cur==2);
  tap(X); ver("X abre a config do HOLD (103)", MenuDin==103);
  ver("o HOLD tem CINCO posicoes: botao, tempo, APOS/ATE, ALT/FIN, VE", Gc_Ultimo(2)==4);
  ver("e abre no topo", Wz_SubCursor==0 && Wz_ScrTop==0);
  for(i=0;i<3;i++) tap(DN);
  ver("as QUATRO primeiras posicoes cabem sem rolar", Wz_SubCursor==3 && Wz_ScrTop==0);
  tap(DN);
  ver("na QUINTA a janela desliza uma linha", Wz_SubCursor==4 && Wz_ScrTop==1);
  tap(RTB);
  ver("o VE do HOLD tambem alterna", ve_de(2)==1);
  for(i=0;i<4;i++) tap(UP);
  ver("voltando ao topo a janela volta com ele", Wz_SubCursor==0 && Wz_ScrTop==0);
  for(i=0;i<4;i++) tap(DN);
  ver("DOWN 4x chega ao ultimo campo novamente", Wz_SubCursor==4 && Wz_ScrTop==1);
  tap(DN);
  ver("DOWN no ultimo da a volta para o topo, e a janela com ele",
      Wz_SubCursor==0 && Wz_ScrTop==0);
  /* --- 5. o BLOK tem TRES campos (1.0.44): botao, MODO, VE ---------------------
   * Ate aqui o BLOK tinha um campo so, porque so sabia suspender. Agora ele e
   * "bloqueio ou finalizador" e enxerga o DELTA como os outros quatro.
   * A CONFERENCIA QUE IMPORTA e a do MODO. O campo 3 da tela e compartilhado: para os
   * quatro primeiros gatilhos ele edita o bit Gatilho_Idx(t), e Gatilho_Idx(4) vale 4 —
   * que e o bit do VE DO 2CLK. Sem o desvio por Gc_Tipo==4, mexer no modo do BLOK
   * apagaria uma opcao de outro gatilho, em outra tela, sem nada na tela denunciando.
   * E o tipo de defeito que o Daniel chama de comando alto invisivel, e por isso a
   * verificacao olha o bit 4 ANTES e DEPOIS de cada toque no modo. */
  tap(L1); step(3);
  tap(DN); tap(DN);
  ver("DOWN 2x vai do HOLD ao BLOK", Wz_Gatilho_Lista_Cur==4);
  tap(X); ver("X abre a config do BLOK (103)", MenuDin==103);
  ver("o BLOK tem TRES posicoes: botao, MODO, VE", Gc_Ultimo(4)==2);
  ver("e abre no topo", Wz_SubCursor==0 && Wz_ScrTop==0);
  for(i=0;i<4;i++) tap(RTB);
  ver("RIGHT 4x no botao do BLOK poe o R1 (indice 4)", Wz_Blok==4);
  int ve2clk_antes = ve_de(0);
  tap(DN);
  ver("DOWN vai ao MODO (posicao 1)", Wz_SubCursor==1);
  ver("um BLOK novo nasce em BLOQUEIO", ((Wz_Fin>>SHIFT_BLK_FIN)&1)==0);
  tap(RTB);
  ver("RIGHT no MODO poe FINALIZA (bit 9)", ((Wz_Fin>>SHIFT_BLK_FIN)&1)==1);
  ver("e NAO mexeu no VE do 2CLK, que e o bit 4", ve_de(0)==ve2clk_antes);
  tap(LT);
  ver("LEFT volta a BLOQUEIO", ((Wz_Fin>>SHIFT_BLK_FIN)&1)==0);
  ver("e o bit 4 continua intocado", ve_de(0)==ve2clk_antes);
  tap(RTB);
  ver("RIGHT poe FINALIZA de novo, para conferir a gravacao",
      ((Wz_Fin>>SHIFT_BLK_FIN)&1)==1);
  tap(DN);
  ver("DOWN vai ao VE (posicao 2)", Wz_SubCursor==2);
  ver("o VE do BLOK nasce em FISICO", ve_de(4)==0);
  tap(RTB);
  ver("RIGHT no VE do BLOK liga o +DELTA (bit 8)", ve_de(4)==1);
  ver("e NAO mexeu no MODO, que mora dois bits ao lado",
      ((Wz_Fin>>SHIFT_BLK_FIN)&1)==1);
  tap(L1); ver("L1 volta a lista do GAMA (102)", MenuDin==102);
  ver("o botao do BLOK foi gravado no MOD", Get_Blok(1)==4);
  ver("o MODO:FINALIZA do BLOK foi gravado", (Get_Fin(1)>>SHIFT_BLK_FIN)&1);
  ver("o VE do BLOK foi gravado", (Get_Fin(1)>>(SHIFT_VE+4))&1);
  printf("  %d falha(s)\n", falhas);
  return falhas ? 1 : 0;
}
