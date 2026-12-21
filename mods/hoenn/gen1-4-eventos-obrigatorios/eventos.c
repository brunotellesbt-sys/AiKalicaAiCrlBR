/* Gen 1–4, dupla #348. A fila é derivada do progresso já salvo. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define BYTE(p) (*(volatile u8 *)(p))
#define HALF(p) (*(volatile u16 *)(p))
#define WORD(p) (*(volatile u32 *)(p))
#define FlagGet ((u32 (*)(u16))0x0811ea69)
#define VarGet ((u16 (*)(u16))0x0811e4a1)
#define Total ((u32 (*)(void))0x081749bd)
#define Count ((u32 (*)(u32))0x08175461)
#define Regional ((u32 (*)(u32))0x081728a1)
#define Circuit ((u32 (*)(void))0x084eb601)
#define RivalHere ((u32 (*)(void))0x084eb681)
#define NextVisit ((u32 (*)(u32, u16))0x08173eb5)
#define Qualified ((u32 (*)(void))0x08171335)
#define Header ((const u8 *(*)(u8, u8))0x081a66cd)
#define Refresh ((void (*)(u8 *, u32 (*)(void)))0x0847ac71)

/* Só nas rotinas das missões. Silph é pré-requisito de Archie e todo o
 * arco de Hoenn é pré-requisito do navio. Nunca alterar a contagem real. */
u32 storyCount(u32 kanto)
{
    u32 actual = Count(kanto);
    if (kanto && actual < 6 && Count(0) >= 7)
        return 6;
    if (!kanto && actual < 7 && Total() >= 22)
        return 7;
    return actual;
}

/* 1..24 já têm diálogos do guia em inglês. Demais índices em montar.py. */
u32 pending(void)
{
    u32 event = Regional(1);
    if (event) return event;
    event = Regional(0);
    if (event) return event;

    u32 total = Total();
    u32 visits = VarGet(0x40ff);
    for (u32 hero = 0; hero < 2; hero++) {
        /* A rotina do encontro também reconhece as máscaras antigas. */
        u32 i = NextVisit(hero, visits);
        if (i < 8 && total >= BYTE(0x088a9bdc + 12*i + 8))
            return 25 + i;
    }
    event = Circuit();
    if (event) return 32 + event;
    if (total >= 6) {
        /* A vitória conta mesmo antes de retirar o prêmio. */
        if ((VarGet(0x409d) & 0xff40) != 0xc140) return 37;
        if ((VarGet(0x40a1) & 0xff40) != 0xc140) return 38;
    }
    if (VarGet(0x40e5) == 4) {
        u32 titan = VarGet(0x409b);
        if (titan < 8) return 39 + titan;
    }
    if (total >= 18 && !Qualified()) return 47;
    u32 wins = VarGet(0x407f);
    if ((wins & ~7u) != 0x6d60) wins = 0;
    for (u32 i = 0; i < 3; i++)
        if (total >= 19 + i && !(wins & (1 << i))) return 48 + i;

    u32 ship = VarGet(0x40fe);
    if (total >= 22) {
        /* A patrulha Galactic da Diglett's Cave tem dois treinadores próprios. */
        if (!FlagGet(0x500+1568) || !FlagGet(0x500+1569)) return 66;
        if (ship < 7) return 51 + ship;
    }
    u32 prayer = VarGet(0x4083);
    if (ship >= 7 && prayer < 8) return 58 + prayer;
    return 0;
}

void explain(void)
{
    HALF(0x02001506) = pending();
}

/* O gancho recebe o endereço de flagId, 20 bytes após o início do objeto. */
u32 hidden(const u8 *flag)
{
    if (flag[-19] == 0xfd && flag[-18] == 0x3e) return !RivalHere();
    u16 id = *(const u16 *)flag;
    if (id == 0x1ab9 || id == 0x1aba) return !pending();
    return FlagGet(id);
}

/* Continue restaura tanto os modelos de NPC quanto os objetos ativos.
 * Migrar só o guia e o rival, preservando o resto da sala. */
void resume(u8 *save, u32 (*active)(void))
{
    Refresh(save, active);
    u32 map = save[4]*256 + save[5];
    static const u16 maps[] = {
        #include "maps.inc"
    };
    u32 i;
    for (i = 0; i < sizeof(maps)/sizeof(*maps); ++i)
        if (maps[i] == map) break;
    if (i == sizeof(maps)/sizeof(*maps)) return;
    u32 events = WORD(Header(save[4], save[5]) + 4);
    for (i = 0; i < BYTE(events); ++i) {
        u32 src = WORD(events + 4) + 24*i;
        if (WORD(src+16) != 0x083e178d && (BYTE(src+1) != 0xfd || BYTE(src+2) != 0x3e)) continue;
        for (u32 j = 0; j < 24; j += 4)
            WORD(save+0x1830+24*i+j) = WORD(src+j);
        for (u32 k = 0; k < 16; ++k) {
            u32 obj = 0x02001590 + 36*k;
            if ((BYTE(obj)&1) && BYTE(obj+8)==BYTE(src) && BYTE(obj+9)==save[5]
                && BYTE(obj+10)==save[4] && hidden((const u8 *)(src+20)))
                BYTE(obj) &= ~1u;
        }
    }
}

/* Chamar após reconstruir os sprites, inclusive num Continue da versão anterior. */
void redraw(void)
{
    ((void (*)(int,int))0x08129fb9)(0,0);
}

/* Em três cidades o rival e o guia ficam no mesmo mapa. */
void afterWin(void)
{
    if (pending()) return;
    u32 save = WORD(0x030052cc);
    u32 events = WORD(0x02001aa4);
    for (u32 i = 0; i < BYTE(events); ++i) {
        u32 obj = WORD(events+4) + 24*i;
        if (WORD(obj+16) == 0x083e178d) {
            ((void (*)(u8,u8,u8))0x0812a4b9)(BYTE(obj), BYTE(save+5), BYTE(save+4));
            break;
        }
    }
}
