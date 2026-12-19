// GBA, modo 4. Só a tela inicial usa estas páginas de VRAM.
// O motor já descompactou o logotipo de Pokémon em BG2.
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef void (*Callback)(void);

#define CALL(addr, args) ((void (*)args)((addr) | 1))
#define gpu CALL(0x0815C25C, (u8, u16))
#define callback CALL(0x0818C2D8, (Callback))
#define vblank CALL(0x0818C3E0, (Callback))
#define load CALL(0x081A8AF4, (const void *, u16, u16))
#define decompress CALL(0x0810C6C4, (const void *, void *))
#define VRAM ((u16 *)0x06000000)
#define LOGO ((u8 *)0x0600A000)
#define OBJ ((u8 *)0x06010000)
#define ticks (*(volatile u16 *)0x03006D44) // task 0, só enquanto no título
#define RGB(r,g,b) ((r) | ((g)<<5) | ((b)<<10))

extern const u8 sky[], palette[], logoMap[];

static void pixel(int x, int y, u8 color)
{
    volatile u16 *pair = VRAM + y * 120 + (x >> 1);
    if (x & 1)
        *pair = (*pair & 255) | (color << 8);
    else
        *pair = (*pair & 0xFF00) | color;
}

// Os dois sprites vêm do próprio cartucho. Amostragem em ponto fixo,
// sem interpolação entre o fundo transparente e as cores do Pokémon.
static void monster(const void *front, const void *colors, int base, int left, int mirror)
{
    decompress(front, OBJ);
    load(colors, base, 32);
    for (int y = 0; y < (mirror ? 94 : 100); ++y) {
        int v = y * (mirror ? 174 : 164) >> 8;
        for (int x = 0; x < (mirror ? 94 : 100); ++x) {
            int u = x * (mirror ? 174 : 164) >> 8;
            if (mirror)
                u = 63 - u;
            int offset = ((v >> 3) * 8 + (u >> 3)) * 32 + (v & 7) * 4 + ((u & 7) >> 1);
            u8 color = (OBJ[offset] >> ((u & 1) * 4)) & 15;
            if (color)
                pixel(x + left, y + (mirror ? 58 : 56), base + color);
        }
    }
}

enum { F, I, R, E, M, A, L, D, P, S, T, SPACE };
static const u8 glyph[][7] = {
    {31,16,16,30,16,16,16}, {14,4,4,4,4,4,14},
    {30,17,17,30,20,18,17}, {31,16,16,30,16,16,31},
    {17,27,21,21,17,17,17}, {14,17,17,31,17,17,17},
    {16,16,16,16,16,16,31}, {30,17,17,17,17,17,30},
    {30,17,17,30,16,16,16}, {15,16,16,14,1,1,30},
    {31,4,4,4,4,4,4}, {0}
};
static const u8 title[] = {F,I,R,E,SPACE,E,M,E,R,A,L,D};
static const u8 prompt[] = {P,R,E,S,S,SPACE,S,T,A,R,T};
static const u16 accent[] = {
    RGB(2,2,7), RGB(30,31,31), RGB(31,29,12), RGB(31,18,3), RGB(31,7,2),
    RGB(14,31,27), RGB(2,28,19), RGB(0,21,14), RGB(31,31,29)
};

static void letters(const u8 *word, int length, int scale, int top, int border)
{
    for (int i = 0; i < length; ++i)
        for (int y = 0; y < 7 * scale; ++y) {
            int row = scale == 2 ? y >> 1 : y;
            int color = 248 + (i > 4 ? 3 : 0) + (row >= 2) + (row >= 4);
            if (border)
                color = border == 2 ? 247 : 246;
            else if (scale == 1)
                color = 254;
            for (int x = 0; x < 5 * scale; ++x) {
                int bit = scale == 2 ? x >> 1 : x;
                if (!(glyph[word[i]][row] & (16 >> bit)))
                    continue;
                int px = 120 - length * 3 * scale + i * 6 * scale + x + (scale == 2 ? 2 - (y >> 2) : 1);
                for (int dy = -border; dy <= border; ++dy)
                    for (int dx = -border; dx <= border; ++dx)
                        pixel(px + dx, top + y + dy, color);
            }
        }
}

// Feixes de fogo azul e energia verde convergem no clarão do céu.
static void clash(void)
{
    static const u16 colors[] = {
        RGB(1,8,28), RGB(0,23,31), RGB(8,31,31),
        RGB(0,14,9), RGB(9,29,8), RGB(27,31,9)
    };
    load(colors, 240, sizeof(colors));
    for (int side = 0; side < 2; ++side) {
        int base = side ? 243 : 240;
        for (int k = 0; k < (side ? 60 : 33); ++k) {
            int x = side ? 120 + k : 120 - k;
            int y = 108 - (side ? (k * 91 >> 8) : (k >> 2));
            int radius = 2 + (k < 24) + (k < 14) + (k < 7);
            if ((k ^ (k >> 2)) & 2)
                pixel(x, y - radius - 1, base + 1);
            for (int line = -radius; line <= radius; ++line) {
                int d = line < 0 ? -line : line;
                pixel(x, y + line, !d ? 247 : base + (d < radius) + (d < radius - 1));
            }
        }
    }
    for (int k = -13; k <= 13; ++k) {
        int d = k < 0 ? -k : k;
        int w = d < 3 ? 6 - d : d < 6 ? 2 : d < 9;
        for (int j = -w; j <= w; ++j)
            pixel(120 + j, 108 + k, (d > 4 || j < -3 || j > 3) ? 248 : 247);
        if (d < 9)
            pixel(120 + k, 108 + k, 247);
    }
}

static void run(void)
{
    u16 frame = ++ticks;
    if (!((u8 (*)(void))0x081A91CD)()) { // UpdatePaletteFade
        // Somente a cor de PRESS START pulsa. O SELECT do campo é independente.
        int a = frame & 63;
        if (a > 31)
            a = 63 - a;
        u16 c = RGB(15 + (a >> 1), 21 + (a >> 2), 31);
        load(&c, 254, 2);
        CALL(0x08225388,(u8))(0);
    }
}

__attribute__((section(".entry"))) void enter(void)
{
    vblank(0);
    CALL(0x08207678,(void))(); // ScanlineEffect_Stop
    CALL(0x082202E8,(void))(); // ResetTasks
    CALL(0x0821C3B8,(void))(); // ResetSpriteData
    CALL(0x081A8C14,(void))(); // ResetPaletteFade
    gpu(0, 0x80);
    *(volatile u16 *)0x04000000 = 0x80;
    for (int i = 0; i < 0x2000; i++)
        ((u16 *)LOGO)[i] = VRAM[i];

    register const void *src __asm__("r0") = sky;
    register void *dst __asm__("r1") = VRAM;
    __asm__ volatile("swi 0x12" : "+r"(src), "+r"(dst) : : "r2", "r3", "memory");
    load(palette, 0, 512);
    load(accent, 246, sizeof(accent));
    monster((void *)0x0905BDF0, (void *)0x0905BDD0, 208, 5, 1);
    monster((void *)0x08E49BEC, (void *)0x08E49900, 224, 133, 0);
    clash();
    for (int j = 0; j < 39; j++)
        for (int i = 0; i < 136; i++) {
            int y = 3 + (j * 371 >> 8), x = i * 5 >> 2;
            int at = ((y >> 3) * 32 + (x >> 3)) * 64 + (y & 7) * 8 + (x & 7);
            u8 index = LOGO[at];
            if (index && x >= 158 && y >= 53)
                pixel(i + 56, j - 6, logoMap[index]);
            else if (index)
                pixel(i + 52, j, logoMap[index]);
        }
    letters(title, sizeof(title), 2, 41, 3);
    letters(title, sizeof(title), 2, 41, 2);
    letters(title, sizeof(title), 2, 41, 1);
    letters(title, sizeof(title), 2, 41, 0);
    letters(prompt, sizeof(prompt), 1, 148, 1);
    letters(prompt, sizeof(prompt), 1, 148, 0);
    gpu(0x0C, 0);
    for (int i = 0x20; i < 0x30; i += 2)
        gpu(i, (i == 0x20 || i == 0x26) ? 256 : 0);
    gpu(0x50, 0);
    gpu(0x52, 0);
    gpu(0x54, 0);
    ticks = 0;
    vblank((Callback)0x081A8BB9); // TransferPlttBuffer
    CALL(0x081A988C,(u32,int,u8,u8,u16))(0xFFFFFFFF, 0, 16, 0, 0);
    gpu(0, 0x404);
    callback(run);
}
