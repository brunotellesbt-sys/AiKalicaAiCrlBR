#include <stdint.h>

struct Layout {
    int width, height;
    const void *border;
    const uint16_t *blocks;
};
struct Edge {
    const struct Layout *neighbor;
    const uint16_t *graphics;
    int16_t left, top;
    uint16_t reef, padding;
};
struct Group {
    const struct Layout *host;
    uint16_t first, end;
};

#include "atlas_addresses.h"

typedef void (*Draw)(int, const uint16_t *, uint16_t);
typedef void (*Renderer)(const struct Layout *, uint16_t, int, int);

void render(const struct Layout *layout, uint16_t offset, int x, int y)
{
    int lx = x - 7, ly = y - 7;
    if ((unsigned)lx >= (unsigned)layout->width || (unsigned)ly >= (unsigned)layout->height) {
        const struct Group *groups = (const struct Group *)GROUPS_ADDRESS;
        const struct Edge *edges = (const struct Edge *)EDGES_ADDRESS;
        unsigned lo = 0, hi = GROUP_COUNT;
        while (lo < hi) {
            unsigned mid = lo + (hi - lo) / 2;
            if ((uintptr_t)groups[mid].host < (uintptr_t)layout)
                lo = mid + 1;
            else
                hi = mid;
        }
        if (lo < GROUP_COUNT && groups[lo].host == layout) {
            for (unsigned i = groups[lo].first; i < groups[lo].end; ++i) {
                const struct Edge *edge = &edges[i];
                int nx = lx - edge->left, ny = ly - edge->top;
                const struct Layout *neighbor = edge->neighbor;
                if ((unsigned)nx >= (unsigned)neighbor->width || (unsigned)ny >= (unsigned)neighbor->height)
                    continue;
                uint16_t word = neighbor->blocks[ny * neighbor->width + nx];
                if ((word & 0xc00) && (word & 0x3ff) == edge->reef) {
                    ((Draw)0x08135959)(1, edge->graphics, offset);
                    return;
                }
            }
        }
    }
    ((Renderer)PREVIOUS_RENDERER)(layout, offset, x, y);
}
