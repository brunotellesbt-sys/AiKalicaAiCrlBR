/* Somente a Poké Ball de Steven chama Beldum. Endereços do ELF da campanha. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define FN(addr,type) ((type)((addr) | 1))
#define RESULT (*(volatile u16 *)0x02001506)
enum { BELDUM = 374, ADAMANT = 3, SHINY = 11, LEVEL = 5, IV = 31 };

void Beldum(void)
{
    u32 mon[25]; /* struct Pokemon, 100 bytes, alinhamento de 4 */
    u32 on = 1;
    u32 personality = FN(0x081f637c, u32 (*)(void))();
    while (FN(0x081c8b48, u8 (*)(u32))(personality) != ADAMANT)
        ++personality;
    /* Nesta campanha o brilho tem campo próprio. Aplicar os IVs antes
     * do recálculo e respeitar o resultado nativo de equipe/PC/lotado. */
    FN(0x081c7084, void (*)(void *,u16,u8,u32,u32,u32))(mon,BELDUM,LEVEL,personality,0,0);
    FN(0x081cd244, void (*)(void *,u8))(mon,IV);
    FN(0x081c679c, void (*)(void *,u32,const void *))(mon,SHINY,&on);
    FN(0x081c7ce4, void (*)(void *))(mon);
    FN(0x081c6ce0, void (*)(void *))(mon);
    RESULT = FN(0x081ce580, u32 (*)(void *,u32))(mon,6);
}

/* Recarregar a planta e os personagens das três casas antigas pelo
 * caminho nativo de Continue. Um warp já pendente tem precedência. */
u32 Retomar(void)
{
    const u16 *save = *(u16 **)0x030052cc;
    if (FN(0x08188a5c, u32 (*)(void))()) return 1;
    const u8 *templates = (const u8 *)save + 0x1830;
    u32 x = 3;
    if (save[2] == 0x070e && templates[1] == 134) {
        x = 5; /* antigo Steven de Mossdeep */
    } else if (!((save[2] == 0x0056 && save[25] == 59) ||
                 (save[2] == 0x0156 && save[25] == 60))) {
        return 0;
    }
    FN(0x081a6b5c, void (*)(u32,u32,int,u32,u32))(save[2]&255, save[2]>>8, -1, x, 6);
    return 1;
}
