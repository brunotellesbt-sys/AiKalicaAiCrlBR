typedef unsigned short u16;

typedef struct {
    int width, height;
    const void *border;
    const u16 *blocks;
} Layout;

typedef struct {
    const Layout *host, *neighbor;
    const u16 *graphics;
    short origin_x, origin_y;
    u16 reef;
} Face;

#ifndef COASTAL_DATA_DELTA
#define COASTAL_DATA_DELTA 0
#endif
#ifndef COASTAL_PRIVATE_DELTA
#define COASTAL_PRIVATE_DELTA 0
#endif
#define PRIVATE_DATA(address) ((address) + COASTAL_PRIVATE_DELTA)
#define NATIVE_DATA(address) ((address) + COASTAL_DATA_DELTA)

static const Face active[] = {
#include "rules.inc"
};

extern void original(const Layout *layout, u16 offset, int x, int y);
typedef void (*DrawLayers)(int layer_type, const u16 *tiles, u16 offset);

void render(const Layout *layout, u16 offset, int x, int y)
{
    /* The engine grid includes seven border cells above and to the left. */
    int local_x = x - 7, local_y = y - 7;
    if ((unsigned)local_x >= (unsigned)layout->width ||
        (unsigned)local_y >= (unsigned)layout->height) {
        for (unsigned i = 0; i < sizeof(active) / sizeof(*active); i++) {
            const Face *face = &active[i];
            if (face->host != layout)
                continue;
            int nx = local_x - face->origin_x, ny = local_y - face->origin_y;
            if ((unsigned)nx >= (unsigned)face->neighbor->width ||
                (unsigned)ny >= (unsigned)face->neighbor->height)
                continue;
            if ((face->neighbor->blocks[ny * face->neighbor->width + nx] & 0x3ff) == face->reef) {
                ((DrawLayers)0x08135959)(1, face->graphics, offset);
                return;
            }
        }
    }
    original(layout, offset, x, y);
}
