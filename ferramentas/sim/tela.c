/* tela.c — O QUE CADA TELA DO OLED MOSTRA, medido.
 *
 * Era a unica coluna do MANUAL.md sem instrumento: as outras baterias perguntam "a
 * resposta saiu?" ou "o sinal chegou ao jogo?", e nenhuma delas ve o visor. O que cada
 * tela mostra era LIDO no codigo, nao medido — e leitura de codigo e a coluna do meio,
 * nao a terceira.
 *
 * COMO: o gpcrt.h passou a relatar cada print (ver o comentario la). Este programa
 * percorre as DOZE telas pelo proprio Update_OLED, em vez de navegar por botoes:
 * navegacao por botao depende da ordem das telas, que e o que se quer MEDIR, e uma cena
 * que erra a navegacao dumpa a tela errada sem avisar. Aqui a tela e escolhida, nao
 * alcancada.
 *
 * O Wz_Entrando = TRUE antes de cada desenho nao e enfeite: o Update_OLED pre-carrega os
 * dados do MOD em edicao quando ele esta de pe, e sem isso as telas do wizard desenham
 * com o que sobrou da anterior.
 *
 * E OS QUADROS DE gpc_main() ANTES DO DESENHO SAO OBRIGATORIOS, pago em erro: escolher a
 * tela em vez de navegar ate ela SALTA a funcao Mnu_* dela — e varias calculam, a cada
 * volta, o estado de que o desenho depende. A Mnu_Beta calcula o Bt_Cat (a categoria da
 * fonte) e o Bt_Max (quantos campos a tela tem). Sem rodar a volta, a tela BETA desenhava
 * com o Bt_Cat que sobrou de outra coisa, e as cinco categorias de fonte saiam IDENTICAS —
 * o que fazia parecer que a tela do aparelho ignora a categoria. Ela nao ignora.
 *
 * uso: DSIG_OLED=1 tela                (todas as telas, MOD vazio)
 *      DSIG_OLED=1 tela <A> <B> <C>    (todas as telas, com a trinca dada no MOD 1)
 *
 * SEMPRE TODAS, E ISSO E A SEGUNDA ARMADILHA PAGA AQUI: as telas do wizard HERDAM estado
 * das anteriores. A tela BETA desenha conforme Beta_Cat(Wz_Fonte_Tipo), e quem carrega o
 * Wz_Fonte_Tipo e a PRE-CARGA DA TELA 100. Pular direto para a 101 deixava o campo em
 * zero, a categoria saia CAT_NENHUMA, e as cinco categorias de fonte davam a MESMA tela —
 * o que parecia dizer que o aparelho ignora a categoria. Ele nao ignora. Quem filtra uma
 * tela e o mede_oled.py, DEPOIS da varredura inteira; o percurso e sempre completo.
 *
 * A trinca importa porque VARIAS TELAS MUDAM DE CONTEUDO conforme o MOD: a BETA esconde
 * campos que nao valem para a categoria da fonte, e isso e comportamento de tela, nao de
 * motor. Os inteiros saem do spvars() do app, pelo mede_oled.py.
 */
#include "gpcrt.h"
#include <string.h>
int IV[64], OV[64], PV[64], PT[64], RT=10, PVAR[128]; long OPS=0;
int RUMB=0, RUMBF=0, LEDS[4];
int SCREEN=0, CLS=0, PRINTS=0;
long NGET=0, NSET=0;
void gpc_init(void); void gpc_main(void); int Switch_Mode(int m);
int Update_OLED(void);
int Set_Spvar_A(int n,int v); int Set_Spvar_B(int n,int v); int Set_Spvar_C(int n,int v);
int Count_Instances(void); int Inicializar_Estado(void);
extern int MenuDin, MenuCursor, ScrollTop, WzSlot, Wz_Entrando, Wz_SubCursor;
extern int MenuLevel, Total_Inst, CurrentMode;

/* as telas, na ordem em que o Menu_Din_Telas as despacha */
static const int TELAS[] = {1, 36, 100, 101, 102, 103, 104, 105, 106, 107, 37, 38};
static const char *NOMES[] = {
  "1   LISTA DE MODs", "36  PL_HAB (dominios do MOD)", "100 ALFA (a fonte)",
  "101 BETA (as condicoes)", "102 GAMA (lista dos gatilhos)", "103 GAMA (config de um)",
  "104 DELTA (tipo)", "105 DELTA (destinos)", "106 ZETA (selecao de MODs)",
  "107 ZETA (lista das relacoes)", "37  CONFIRMAR", "38  DELETAR?"};
#define N_TELAS (int)(sizeof(TELAS)/sizeof(TELAS[0]))

/* quantas vezes apertar DOWN antes de desenhar, e em qual tela — para ver as linhas que
   a rolagem alcanca. Zero significa "nenhuma", que e a varredura normal. */
static int ROLA_TELA = 0, ROLA_N = 0;

static void volta(void){
  int i;
  for(i = 0; i < 64; i++){ if((IV[i]!=0)!=(PV[i]!=0)) PT[i]=0; else PT[i]+=RT; OV[i]=IV[i]; }
  gpc_main();
  for(i = 0; i < 64; i++) PV[i] = IV[i];
}
#define DOWN 11
static void aperta_down(void){ IV[DOWN]=1; volta(); volta(); IV[DOWN]=0; volta(); volta(); }

static void desenha(int qual, const char *nome){
  int k;
  MenuDin = qual; Wz_Entrando = TRUE; MenuCursor = 0; ScrollTop = 0; Wz_SubCursor = 0;
  /* tres voltas sem entrada nenhuma: a Mnu_* da tela roda e calcula o seu estado. O que
     ela imprimir aqui sai ANTES do cabecalho, e o mede_oled.py le so o que vem depois. */
  for(k = 0; k < 3; k++) volta();
  if(ROLA_TELA == qual) for(k = 0; k < ROLA_N; k++) aperta_down();
  printf("\n===== %s%s =====\n", nome,
         (ROLA_TELA == qual) ? " [rolado ate o fim]" : "");
  Update_OLED();
}

int main(int argc, char **argv){
  int i;
  int ta = (argc > 3) ? atoi(argv[1]) : 1;
  int tb = (argc > 3) ? atoi(argv[2]) : 0;
  int tc = (argc > 3) ? atoi(argv[3]) : 0;
  gpc_init();
  /* dois MODs semeados, para as listas terem linha e o ZETA ter com quem se relacionar.
     Os inteiros vem do spvars() do app por outra via; aqui basta o bit SLOT_USED e um
     destino, porque o assunto e o DESENHO e nao o comportamento. */
  Set_Spvar_A(1, ta); Set_Spvar_B(1, tb); Set_Spvar_C(1, tc);
  Set_Spvar_A(2, 1); Set_Spvar_B(2, 0); Set_Spvar_C(2, 0);
  Count_Instances(); Inicializar_Estado();
  Switch_Mode(1);
  WzSlot = 1;

  {
    printf("\n===== 0   SEM DOMINIO (Tela_Identidade) =====\n");
    CurrentMode = 0; MenuDin = 0; MenuLevel = 0; Update_OLED();
    CurrentMode = 1;
    printf("\n===== 0   COM DOMINIO (Tela_Dominio) =====\n");
    MenuDin = 0; MenuLevel = 0; Update_OLED();
    printf("\n===== 0   MENU DE STATUS (Tela_Status) =====\n");
    MenuDin = 0; MenuLevel = 1; Update_OLED();
    MenuLevel = 0;
  }
  for(i = 0; i < N_TELAS; i++) desenha(TELAS[i], NOMES[i]);
  /* segunda varredura: a mesma cadeia, rolando uma tela ate o fim. A cadeia tem de ser
     percorrida de novo porque as telas do wizard herdam estado das anteriores. */
  if(argc > 5){
    ROLA_TELA = atoi(argv[4]); ROLA_N = atoi(argv[5]);
    WzSlot = 1;
    for(i = 0; i < N_TELAS; i++) desenha(TELAS[i], NOMES[i]);
  }
  return 0;
}
