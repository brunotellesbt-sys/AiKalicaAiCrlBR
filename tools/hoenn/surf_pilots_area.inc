// Reuse the existing 32 sprites. Keep LocationAvailable's order and edition,
// egg and habitat filters, even when a single species spans many maps.
static void WorldDexLoadPage(u16 page)
{
    u32 i, skip = page * ARRAY_COUNT(sWorldDex->sprites);

    for (i = 0; i < sWorldDex->count; i++)
        DestroySprite(&gSprites[sWorldDex->sprites[i]]);
    sWorldDex->page = page;
    sWorldDex->count = 0;
    sWorldDex->focus = 0;
    for (i = 0; i < ARRAY_COUNT(sWorldDexLocations); i++)
    {
        const struct JourneyWorldDexLocation *p = &sWorldDexLocations[i];
        u8 id;

        if (!LocationAvailable(p, sWorldDex->species))
            continue;
        if (skip)
        {
            skip--;
            continue;
        }
        id = CreateSprite(&sMarkerTemplate, p->x + 8, p->y + 24, 0);
        if (id == MAX_SPRITES)
            break;
        sWorldDex->sprites[sWorldDex->count++] = id;
        gSprites[id].data[2] = p->x;
        gSprites[id].data[3] = p->y;
        if (sWorldDex->count == ARRAY_COUNT(sWorldDex->sprites))
            break;
    }
}

static void WorldDexPageCaption(void)
{
    u8 label[40], *end;
    u8 window = sWorldDex->caption;

    if (window == WINDOW_NONE || sWorldDex->pages <= 1)
        return;

    end = StringCopy(label, COMPOUND_STRING("A: Zoom   Cima/baixo: "));
    end = ConvertIntToDecimalStringN(end, sWorldDex->page + 1, STR_CONV_MODE_LEFT_ALIGN, 3);
    end = StringCopy(end, COMPOUND_STRING("/"));
    ConvertIntToDecimalStringN(end, sWorldDex->pages, STR_CONV_MODE_LEFT_ALIGN, 3);
    FillWindowPixelRect(window, PIXEL_FILL(0), 0, 12, 224, 12);
    AddTextPrinterParameterized4(window, FONT_SMALL, 0, 10, 0, 0, sCaptionColors, 0, label);
    CopyWindowToVram(window, COPYWIN_GFX);
}

// At 1x, move by page. At 2x, visit one marker at a time across page edges.
static void WorldDexMove(bool32 previous)
{
    if (sWorldDex->zoom && previous && sWorldDex->focus > 0)
        sWorldDex->focus--;
    else if (sWorldDex->zoom && !previous && sWorldDex->focus + 1 < sWorldDex->count)
        sWorldDex->focus++;
    else
    {
        u16 next = sWorldDex->page + (previous ? sWorldDex->pages - 1 : 1);
        WorldDexLoadPage(next % sWorldDex->pages);
        if (sWorldDex->zoom && previous && sWorldDex->count)
            sWorldDex->focus = sWorldDex->count - 1;
        WorldDexPageCaption();
    }
    if (sWorldDex->zoom)
        WorldDexZoom();
}
