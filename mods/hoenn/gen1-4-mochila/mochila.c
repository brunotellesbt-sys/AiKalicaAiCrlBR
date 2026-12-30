// Gen 1–4. Quantidades cifradas e posições originais dos cinco bolsos.
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef struct { u16 id, quantity; } Slot;
typedef struct { Slot *slots; u16 capacityAndId; u16 padding; } Pocket;

#define POCKETS ((Pocket *)0x02006B74)
#define KEY (*(u16 *)(*(u8 **)0x030052D0 + 0xB4))
#define ITEM_COUNT 876
#define MAX_ITEM 999

// O catálogo tem menos tipos do que posições em cada bolso. Só um save
// antigo com pilhas repetidas pode ocupar todas as posições de um bolso.
// Reunir apenas um par, priorizando o que ainda cabe numa pilha normal.
// A nova aquisição ocupa a posição liberada. Nenhum saldo antigo é cortado.
static Slot *compactLegacy(Slot *slots, unsigned size)
{
    u16 *first = ((void *(*)(unsigned, const char *))0x0818F791)(ITEM_COUNT * sizeof(u16), "bag");
    if (!first) return 0;
    unsigned key = KEY, best = 32768;
    Slot *source = 0, *target = 0;
    for (unsigned i = 0; i < size; i++) {
        unsigned id = slots[i].id;
        if (id >= ITEM_COUNT) continue;
        if (first[id]) {
            Slot *old = slots + first[id] - 1;
            unsigned a = old->quantity ^ key, b = slots[i].quantity ^ key;
            if (a + b < best) {
                source = slots + i;
                target = old;
                best = a + b;
                if (best <= MAX_ITEM) break;
            }
            if (a <= b) continue;
        }
        first[id] = i + 1;
    }
    ((void (*)(void *))0x0818F7D9)(first);
    if (target) target->quantity = best ^ key;
    return source;
}

// A consulta e a entrega somam todas as pilhas, inclusive as antigas.
// Nunca abrir outra pilha nem conceder parcialmente um lote recusado.
static unsigned available(Pocket *pocket, unsigned id, unsigned amount)
{
    if (!id || id >= ITEM_COUNT || !*(u32 *)(0x088937B0 + id * 48)) return 0;
    Slot *slots = pocket->slots, *found = 0, *empty = 0;
    unsigned size = pocket->capacityAndId & 1023;
    unsigned key = KEY, total = 0;
    for (unsigned i = 0; i < size; i++) {
        if (slots[i].id == id) {
            total += slots[i].quantity ^ key;
            if (total >= MAX_ITEM) return 0;
            if (!found) found = slots + i;
        } else if (!slots[i].id && !empty) {
            empty = slots + i;
        }
    }
    if (!amount) return MAX_ITEM - total;
    if (amount > MAX_ITEM - total) return 0;
    if (found) {
        found->quantity = ((found->quantity ^ key) + amount) ^ key;
    } else {
        if (!empty) empty = compactLegacy(slots, size);
        if (!empty) return 0;
        empty->id = id;
        empty->quantity = amount ^ key;
    }
    return 1;
}

unsigned space(unsigned id)
{
    if (id >= ITEM_COUNT) return 0;
    unsigned p = *((u8 *)0x088937BA + id * 48) >> 3;
    return p < 5 ? available(POCKETS + p, id, 0) : 0;
}

unsigned add(Pocket *pocket, unsigned id, unsigned amount)
{
    return !amount || available(pocket, id, amount);
}

// Apenas para quem já tinha excedente na versão anterior. O seletor
// de venda, depósito e descarte tem três casas.
void selection(Slot *out, Pocket *p, unsigned index)
{
    ((void (*)(Slot *, Pocket *, unsigned))0x08167721)(out, p, index);
    if (out->quantity > MAX_ITEM) out->quantity = MAX_ITEM;
}

// Manter a largura original nas mochilas atuais. Mostrar o saldo herdado
// por inteiro se a recuperação de espaço precisou reunir pilhas antigas.
u8 *quantity(u8 *dst, unsigned qty, unsigned mode, unsigned width)
{
    return ((u8 *(*)(u8 *, unsigned, unsigned, unsigned))0x0821FA75)
        (dst, qty, mode, qty > MAX_ITEM ? 5 : width);
}
