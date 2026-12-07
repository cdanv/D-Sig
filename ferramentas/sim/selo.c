/* selo.c — a pergunta da secao 8 do MANUAL.md, na LINHA ANTIGA (com EEPROM):
 * QUANDO o app sobrescreve o que foi ajustado no aparelho?
 *
 * A regra esta no init: a config do app entra quando Cfg_Selo != 0 E o selo gravado na
 * EEPROM nao bate com ele. Entao o selo e o arbitro, e e a mudanca do selo — nao o
 * reboot — que faz o app ganhar. Este programa mede isso.
 *
 * COMO SE SIMULA O DESLIGAMENTO: dois processos, como no zeta.c. Nao da para chamar
 * gpc_init() duas vezes no mesmo processo; a morte das globais E o desligamento. A
 * EEPROM (PVAR) atravessa em arquivo; tudo o mais nasce de novo.
 *
 *   fase A  PVAR zerado -> Cfg_Selo = S1 -> boot -> AJUSTA o DELAY do MOD 1 no aparelho
 *           (Set_Delay + Save_Instance, o mesmo par do menu), EMBARALHA a permutacao
 *           (o historico de delete/reordenar do aparelho) -> grava
 *   fase B  carrega PVAR -> Cfg_Selo = S1 (o MESMO selo) -> boot -> imprime
 *   fase C  carrega PVAR -> Cfg_Selo = S2 (selo NOVO)    -> boot -> imprime
 *
 * O QUE SE OBSERVA, e por que nao e o DELAY: no molde avulso o Config_Inicial() e VAZIO,
 * entao o ramo do selo novo nao tem valor de app com que sobrescrever o DELAY — uma cena
 * que olhasse so para ele nao poderia falhar. O ramo tem OUTRO efeito, e esse se ve: ele
 * chama Perm_Identidade(), que zera o historico do aparelho ("o app e autoridade"). A
 * permutacao embaralhada na fase A sobrevive ao selo IGUAL e e DESFEITA pelo selo NOVO.
 *
 * uso: selo A <arquivo_eeprom>
 *      selo B <arquivo_eeprom>
 *      selo C <arquivo_eeprom>
 */
#include "gpcrt.h"
#include <string.h>
int IV[64], OV[64], PV[64], PT[64], RT=10, PVAR[128]; long OPS=0;
int RUMB=0, RUMBF=0, LEDS[4];
int SCREEN=0, CLS=0, PRINTS=0;
long NGET=0, NSET=0;
void gpc_init(void); void gpc_main(void); int Switch_Mode(int m);
int Get_Delay(int n); int Set_Delay(int n, int v); int Save_Instance(int n);
int Perm_Carga(int s); int Perm_Grava(int s, int d); int Perm_Gravar(void);
extern int Cfg_Selo, Total_Inst;

#define SELO_A 12345
#define SELO_B 99999
#define DELAY_APARELHO 5          /* o valor que o "usuario" poe pelo OLED */

static void step(int n){int i,t; for(t=0;t<n;t++){
  for(i=0;i<64;i++){ if((IV[i]!=0)!=(PV[i]!=0))PT[i]=0; else PT[i]+=RT; OV[i]=IV[i]; }
  gpc_main();
  for(i=0;i<64;i++)PV[i]=IV[i]; }}

static void grava(const char *arq){
  FILE *f=fopen(arq,"wb"); if(!f){fprintf(stderr,"nao gravou %s\n",arq); exit(2);}
  fwrite(PVAR,sizeof(PVAR),1,f); fclose(f);
}
static void carrega(const char *arq){
  FILE *f=fopen(arq,"rb"); if(!f){fprintf(stderr,"nao abriu %s\n",arq); exit(2);}
  if(fread(PVAR,sizeof(PVAR),1,f)!=1){fprintf(stderr,"leitura curta\n"); exit(2);}
  fclose(f);
}

int main(int argc, char **argv){
  if(argc<3){fprintf(stderr,"uso: selo A|B|C <arquivo>\n"); return 2;}
  char fase=argv[1][0]; const char *arq=argv[2];
  if(fase=='A'){
    memset(PVAR,0,sizeof(PVAR));
    Cfg_Selo = SELO_A;
    gpc_init(); Switch_Mode(1); step(40);
    printf("A  apos o boot:        DELAY do MOD 1 = %d  (o que o app mandou)\n", Get_Delay(1));
    Set_Delay(1, DELAY_APARELHO); Save_Instance(1);   /* o mesmo par que o menu usa */
    /* o historico do aparelho: os slots 1 e 2 trocados de lugar */
    Perm_Grava(1, 2); Perm_Grava(2, 1); Perm_Gravar();
    step(40);
    printf("A  apos mexer no aparelho: DELAY=%d  perm(1)=%d perm(2)=%d\n",
           Get_Delay(1), Perm_Carga(1), Perm_Carga(2));
    grava(arq);
    return 0;
  }
  carrega(arq);
  Cfg_Selo = (fase=='C') ? SELO_B : SELO_A;
  gpc_init(); Switch_Mode(1); step(40);
  printf("%c  religando com selo %s: DELAY=%d  perm(1)=%d perm(2)=%d\n",
         fase, (fase=='C')?"NOVO ":"IGUAL", Get_Delay(1), Perm_Carga(1), Perm_Carga(2));
  return 0;
}
