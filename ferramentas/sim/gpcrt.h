#include <stdio.h>
#include <stdlib.h>
#define LED_1 0
#define LED_2 1
#define LED_3 2
#define LED_4 3
#define TRUE 1
#define FALSE 0
extern int IV[64], OV[64], PV[64], PT[64], RT, PVAR[128];
extern long OPS;
#define get_ival(b) (IV[b])
#define get_val(b) (OV[b])
#define set_val(b,v) (OV[b]=(v))
#define event_press(b) (IV[b] && !PV[b])
#define event_release(b) (!IV[b] && PV[b])
#define get_ptime(b) (PT[b])
#define get_rtime() (RT)
extern long NGET, NSET;
#define get_pvar(i,a,b,c) (NGET++, PVAR[i])
#define set_pvar(i,v) (NSET++, PVAR[i]=(v))
extern int SCREEN, CLS, PRINTS;
/* O OLED, RELATADO. Antes o print so contava: os contadores diziam QUANTO se desenhou e
 * nada sobre O QUE. E "o que cada tela mostra" era a unica coluna do MANUAL.md que ficava
 * sem instrumento — lida no codigo, nao medida.
 *
 * COMO O TEXTO E RECUPERADO: no GPC toda chamada e print(x, y, fonte, fundo, NOME[0]), e o
 * gpc2c transpila "const string" para "const char *". Entao o 5o argumento e um char, e a
 * string se perdia. Com o print virando MACRO, &(e) devolve &NOME[0] — o ponteiro da
 * string. E isso nao e um truque: &NOME[i] e exatamente a semantica do GPC, que imprime a
 * partir do indice dado. Conferido: as 311 chamadas do script usam a forma NOME[0].
 *
 * POR QUE ATRAS DE UMA VARIAVEL DE AMBIENTE: ha nove instrumentos compartilhando este
 * cabecalho, e nenhum deles deve mudar de saida por causa disto. Sem DSIG_OLED no
 * ambiente, o comportamento e byte a byte o de antes. O estado e um static DENTRO da
 * funcao, entao nao ha simbolo novo para os instrumentos definirem. */
static inline int oled_ligado(void) {
    static int m = -1;
    if(m < 0) m = getenv("DSIG_OLED") ? 1 : 0;
    return m;
}
static inline int oled_print(int x,int y,int f,int d,const char *s){
    SCREEN=1; PRINTS++;
    if(oled_ligado()) printf("@T %d %d %d %s\n", x, y, f, s ? s : "");
    return 0;
}
static inline int oled_cls(void){
    SCREEN=0; CLS++;
    if(oled_ligado()) printf("@CLS\n");
    return 0;
}
#define print(a,b,c,d,e) oled_print((a),(b),(c),(d),&(e))
#define cls_oled(x) oled_cls()
#define rect_oled(a,b,c,d,e,f) 0
#define line_oled(a,b,c,d,e,f) 0
#define pixel_oled(a,b,c) 0
#define image_oled(a,b,c,d,e) 0
#define OLED_WHITE 1
#define OLED_BLACK 0
extern int RUMB, RUMBF, LEDS[4];
#define set_rumble(a,b) (RUMB=(a)+1,RUMBF=(b))
#define reset_rumble() (RUMB=0,RUMBF=0)
#define wait(x) 0
#define combo_run_(x) 0
#define combo_stop_(x) 0
#define combo_running_(x) 0
#define block(a,b) 0
#define set_led(a,b) (LEDS[a]=(b))
#define vm_tctrl(x) 0
#define PS5_L1 0
#define PS5_L2 1
#define PS5_L3 2
#define PS5_R1 3
#define PS5_R2 4
#define PS5_R3 5
#define PS5_CROSS 6
#define PS5_CIRCLE 7
#define PS5_SQUARE 8
#define PS5_TRIANGLE 9
#define PS5_UP 10
#define PS5_DOWN 11
#define PS5_LEFT 12
#define PS5_RIGHT 13
#define PS5_TOUCH 14
#define PS5_SHARE 15
#define PS5_OPTIONS 16
#define PS5_PS 17
#define PS5_LX 18
#define PS5_LY 19
#define PS5_RX 20
#define PS5_RY 21
#define PS5_FINGER1 22
#define PS5_FINGER2 23
#define PS5_FINGER1X 24
#define PS5_FINGER1Y 25
#define PS5_FINGER2X 26
#define PS5_FINGER2Y 27
#define PS5_MUTE 28
#define SPVAR_1 1
#define SPVAR_2 2
#define SPVAR_3 3
#define SPVAR_4 4
#define SPVAR_5 5
#define SPVAR_6 6
#define SPVAR_7 7
#define SPVAR_8 8
#define SPVAR_9 9
#define SPVAR_10 10
#define SPVAR_11 11
#define SPVAR_12 12
#define SPVAR_13 13
#define SPVAR_14 14
#define SPVAR_15 15
#define SPVAR_16 16
#define SPVAR_17 17
#define SPVAR_18 18
#define SPVAR_19 19
#define SPVAR_20 20
#define SPVAR_21 21
#define SPVAR_22 22
#define SPVAR_23 23
#define SPVAR_24 24
#define SPVAR_25 25
#define SPVAR_26 26
#define SPVAR_27 27
#define SPVAR_28 28
#define SPVAR_29 29
#define SPVAR_30 30
#define SPVAR_31 31
#define SPVAR_32 32
#define SPVAR_33 33
#define SPVAR_34 34
#define SPVAR_35 35
#define SPVAR_36 36
#define SPVAR_37 37
#define SPVAR_38 38
#define SPVAR_39 39
#define SPVAR_40 40
#define SPVAR_41 41
#define SPVAR_42 42
#define SPVAR_43 43
#define SPVAR_44 44
#define SPVAR_45 45
#define SPVAR_46 46
#define SPVAR_47 47
#define SPVAR_48 48
#define SPVAR_49 49
#define SPVAR_50 50
#define SPVAR_51 51
#define SPVAR_52 52
#define SPVAR_53 53
#define SPVAR_54 54
#define SPVAR_55 55
#define SPVAR_56 56
#define SPVAR_57 57
#define SPVAR_58 58
#define SPVAR_59 59
#define SPVAR_60 60
#define SPVAR_61 61
#define SPVAR_62 62
#define SPVAR_63 63
#define SPVAR_64 64
#define RUMBLE_A 0
#define RUMBLE_B 1
