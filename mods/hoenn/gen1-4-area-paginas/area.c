/* Gen 1–4 campaign. Retain the native species, region and habitat filters.
 * The stock loader still builds page zero and the original caption. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef signed short s16;
enum { PAGE = 32, MAX_SPRITES = 64, NO_WINDOW = 255, COPY_GFX = 2, UP = 64 };

struct View {
    void *callback;
    u16 species;
    u8 sprites[PAGE], count, caption, zoom, focus, left, top;
    void *zoomTiles;
    u16 page, pages;
};
struct Location {
    u16 species, map;
    u8 x, y, fixed, cap;
};
struct Sprite {
    u8 before[50];
    s16 x, y;  /* data[2] and data[3], used by WorldDexZoom */
    u8 after[13], subpriority;
};
_Static_assert(sizeof(struct View) == 52 && __builtin_offsetof(struct View, page) == 48, "view layout");
_Static_assert(sizeof(struct Location) == 8 && sizeof(struct Sprite) == 68, "native layout");

extern struct View *sWorldDex;
extern const struct Location sWorldDexLocations[0x4f58 / 8];
extern struct Sprite gSprites[];
extern const u8 sMarkerTemplate[], sCaptionColors[], Label[];
extern u32 JourneyWorldDexLocationCount(u16);
extern u32 JourneyHabitatHasSpecies(u8, u8, u16);
extern u32 JourneySpeciesAllowed(u16);
extern void DestroySprite(struct Sprite *);
extern u8 CreateSprite(const void *, s16, s16, u8);
extern void WorldDexZoom(void);
extern void CopyWindowToVram(u8, u8);
extern void FillWindowPixelRect(u8, u8, u16, u16, u16, u16);
extern u8 *StringCopy(u8 *, const u8 *);
extern u8 *ConvertIntToDecimalStringN(u8 *, int, u8, u8);
extern void AddTextPrinterParameterized4(u8, u8, u8, u8, u8, u8, const u8 *, u8, const u8 *);

u32 Count(u16 species)
{
    u32 n = JourneyWorldDexLocationCount(species);
    sWorldDex->pages = (n + PAGE - 1) / PAGE;
    return n;
}

/* Draw before the existing full copy on entry, or refresh only the graphics
 * on a page change. Single-page entries keep the game's habitat or egg hint. */
void Caption(u8 window, u8 mode)
{
    const struct View *v = sWorldDex;
    if (window == NO_WINDOW)
        return;
    if (v->pages > 1) {
        u8 text[48], *p = StringCopy(text, Label);
        p = ConvertIntToDecimalStringN(p, v->page + 1, 0, 3);
        *p++ = 0xba;  /* slash */
        ConvertIntToDecimalStringN(p, v->pages, 0, 3);
        FillWindowPixelRect(window, 0, 0, 12, 224, 12);
        AddTextPrinterParameterized4(window, 0, 0, 10, 0, 0, sCaptionColors, 0, text);
    }
    CopyWindowToVram(window, mode);
}

__attribute__((noinline)) static void Load(struct View *v)
{
    u32 skip = v->page * PAGE;
    while (v->count)
        DestroySprite(&gSprites[v->sprites[--v->count]]);
    v->focus = 0;
    if (!JourneySpeciesAllowed(v->species))
        return;
    for (const struct Location *p = sWorldDexLocations; p != sWorldDexLocations + sizeof(sWorldDexLocations) / sizeof(*p); ++p) {
        if (p->species != v->species || (p->cap && p->cap != 4))
            continue;
        if (!p->fixed && !JourneyHabitatHasSpecies(p->map >> 8, (u8)p->map, v->species))
            continue;
        if (skip) {
            --skip;
            continue;
        }
        u8 id = CreateSprite(sMarkerTemplate, p->x + 8, p->y + 24, 0);
        if (id == MAX_SPRITES)
            break;
        v->sprites[v->count++] = id;
        gSprites[id].x = p->x;
        gSprites[id].y = p->y;
        if (v->count == PAGE)
            break;
    }
}

/* A neighbouring orange rim can hide the centre of the selected pin,
 * for example entry 32 behind entry 28. Draw the focus first in OAM. */
__attribute__((noinline)) static void Focus(void)
{
    const struct View *v = sWorldDex;
    for (u32 i = 0; i < v->count; ++i)
        gSprites[v->sprites[i]].subpriority = i != v->focus;
    WorldDexZoom();
}

void Move(u32 keys)
{
    struct View *v = sWorldDex;
    int previous = keys & UP;
    if (!v->count)
        return;
    if (v->zoom && previous && v->focus)
        --v->focus;
    else if (v->zoom && !previous && v->focus + 1 < v->count)
        ++v->focus;
    else if (v->pages > 1) {
        if (previous)
            v->page = v->page ? v->page - 1 : v->pages - 1;
        else
            v->page = v->page + 1 == v->pages ? 0 : v->page + 1;
        Load(v);
        if (v->zoom && previous && v->count)
            v->focus = v->count - 1;
        Caption(v->caption, COPY_GFX);
    } else if (v->zoom)
        v->focus = previous ? v->count - 1 : 0;
    if (v->zoom && v->count)
        Focus();
}
