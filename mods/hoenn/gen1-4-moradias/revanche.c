/* Mesmo caminho de batalhas avulsas do circuito de ciclismo. Os IDs são
 * os dos líderes da campanha. Não há troca de banco, prêmio ou nova insígnia. */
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
#define TWINS 0x10f
#define CHALLENGER R16(0x02001516)

static void Finish(void)
{
    CALLBACK=0;
    RESULT=R8(0x02000148)==1;
    if (!RESULT && FN(0x080a8c88,u32 (*)(void))())
        FN(0x0818c2d8,void (*)(u32))(0x081A7CCD);
    else {
        FN(0x080b5cb8,void (*)(void))();
        FN(0x0818c2d8,void (*)(u32))(0x081A7F51);
    }
}

void Rematch(void)
{
    const u16 id=CHALLENGER;
    u32 twins=id==TWINS;
    RESULT=0;
    if (FN(0x0811d514,u16 (*)(void))() < 1+twins) return;
    FN(0x080b7360,void (*)(void))();
    R8(0x02000819)=ACTOR;
    OPPONENT=id;
    /* "Well played!" */
    static const u8 defeat[]={0xd1,0xd9,0xe0,0xe0,0,0xe4,0xe0,0xd5,0xed,0xd9,0xd8,0xab,0xff};
    R32(0x02000820)=(u32)defeat;
    R32(0x020000c8)=8|twins;
    CALLBACK=(u32)Finish;
    u16 transition=FN(0x080b6e3c,u32 (*)(void))();
    u8 task=FN(0x08220348,u8 (*)(u32,u8))(0x080B5BED,1);
    R16(0x03006d3c+40*task+10)=transition;
    FN(0x081ca4d4,void (*)(u16))(0);
    RESULT=1;
    FN(0x0820bc8c,void (*)(void))();
}

/* A janela 15x14 do Continue pode conter a fachada antiga. A tabela vem
 * das mesmas células lidas no Porymap. Preservar alterações de eventos. */
typedef struct {
    u8 x, y;
    u16 before, after;
    u8 safe_x, safe_y;
} Cell;

static void player(u8 *p, int x, int y)
{
    for (int i=0; i<16; ++i,p+=36) {
        if (!(p[0]&1) || p[8]!=255) continue;
        for (int j=12; j<=20; j+=4) {
            *(u16 *)(p+j)=x+7;
            *(u16 *)(p+j+2)=y+7;
        }
        p[11]=0x33;
    }
}
void Restore(void)
{
    u16 *save=*(u16 **)0x030052CC;
    u16 *grid=save+0x34/2;
    if (!grid[7*15+7]) return;
    const u16 *p=(const u16 *)0x09546000;
    while (*p!=0xffff && *p!=save[2]) p+=2+p[1]*4;
    if (*p==0xffff) return;
    const Cell *c=(const Cell *)(p+2);
    for (int j=p[1];j;--j,++c) {
        unsigned x=c->x-save[0]+7, y=c->y-save[1]+7;
        if (x>=15 || y>=14 || grid[y*15+x]!=c->before) continue;
        grid[y*15+x]=c->after;
        if (x!=7 || y!=7 || c->safe_x==255) continue;
        /* Apenas um antigo piso caminhável que virou parede. */
        save[0]=c->safe_x;
        save[1]=c->safe_y;
        player((u8 *)0x02001590,save[0],save[1]);
        player((u8 *)save+0x15f0,save[0],save[1]);
        for (int i=0;i<256;++i) grid[i]=0;
        return;
    }
}
