/* ABI da Journey Gen 1-4. Cada casa tem um placar próprio, salvo com a partida. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define R8(a) (*(volatile u8 *)(a))
#define R16(a) (*(volatile u16 *)(a))
#define R32(a) (*(volatile u32 *)(a))
#define FN(a,t) ((t)((a)|1))
#define RESULT R16(0x02001506)
#define ACTOR R16(0x02001504)
#define OPPONENT R16(0x0200081A)
#define CALLBACK R32(0x030067DC)
#define FIRST(city) ((city)?1660u:819u)
#define TAG 0xC100
#define STARTED 0x100
#define WON 0x40
#define PAID 0x80
static u32 shop(void)
{
    u32 s=R32(0x030052CC);
    u32 m=R8(s+4)*256+R8(s+5);
    return m==0x0A01 ? 0 : m==0x2906 ? 1 : 2;
}
static u32 score(void)
{
    u16 n=FN(0x0811e4a0,u16 (*)(u16))(shop()?0x40A1:0x409D);
    return (n&0xFF00)==TAG ? n&0x1FF : 0;
}
static void record(u32 state)
{
    FN(0x0811e534,u32 (*)(u16,u16))(shop()?0x40A1:0x409D,TAG|state);
}
static u32 badges(void) {return FN(0x081749bc,u32 (*)(void))();}
static u32 party_out(void) {return FN(0x080a8c88,u32 (*)(void))();}
static u32 bit(void) {return ACTOR==1 ? WON : 1u<<(ACTOR-2);}
void Info(void)
{
    u32 state=score();
    if (shop()>1 || ACTOR<1 || ACTOR>7 || badges()<6) RESULT=0;
    else if (state&PAID) RESULT=1;
    else if (state&WON) RESULT=ACTOR==1 ? 2 : 3;
    else if (!state) RESULT=4;
    else if (state&bit()) RESULT=5;
    else if (ACTOR==1 && (state&63)!=63) RESULT=6;
    else if (party_out()) RESULT=7;
    else RESULT=ACTOR==1 ? 8 : 9;
}
void Accept(void)
{
    if (shop()<2 && !score() && badges()>=6) record(STARTED);
}
void Paid(void)
{
    if (shop()<2 && ACTOR==1 && (score()&WON)) record(score()|PAID);
}
static void Finish(void)
{
    u32 city=shop(), id=OPPONENT;
    CALLBACK=0;
    RESULT=0;
    if (city<2 && id>=FIRST(city) && id<FIRST(city)+7 && R8(0x02000148)==1) {
        u32 state=score()|(1u<<(id-FIRST(city)));
        record(state);
        RESULT=state&WON ? 3 : (state&63)==63 ? 2 : 1;
    }
    if (!RESULT && party_out()) FN(0x0818c2d8,void (*)(u32))(0x081A7CCD);
    else {
        FN(0x080b5cb8,void (*)(void))();
        FN(0x0818c2d8,void (*)(u32))(0x081A7F51);
    }
}
/* Somente durante este duelo, escolher os registros exclusivos no banco alternativo.
 * Fora dele, preservar o seletor de dificuldade já instalado pelos rivais. */
u32 Bank(u16 id)
{
    if (((id>=819 && id<826) || (id>=1660 && id<1667)) && OPPONENT==id && CALLBACK==(u32)Finish) return 0;
    return FN(0x084ED3EC,u32 (*)(u16))(id);
}
static const u8 defeat[]={0xCD,0xD9,0xE2,0xE7,0xD5,0xD7,0xDD,0xE3,0xE2,0xD5,0xE0,0xAB,0xFF};
void Race(void)
{
    Info();
    if (RESULT!=8 && RESULT!=9) {RESULT=0;return;}
    u32 id=FIRST(shop())+(ACTOR==1 ? 6 : ACTOR-2);
    FN(0x080b7360,void (*)(void))();
    R8(0x02000819)=ACTOR;
    OPPONENT=id;
    R32(0x02000820)=(u32)defeat;
    R32(0x020000c8)=8;
    CALLBACK=(u32)Finish;
    u16 transition=FN(0x080b6e3c,u32 (*)(void))();
    u8 task=FN(0x08220348,u8 (*)(u32,u8))(0x080B5BED,1);
    R16(0x03006d3c+40*task+10)=transition;
    FN(0x081ca4d4,void (*)(u16))(0);
    RESULT=1;
    FN(0x0820bc8c,void (*)(void))();
}
