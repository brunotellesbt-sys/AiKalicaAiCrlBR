/* Thumb-1 overlay for the #170 Dewford counter. Symbols come from the campaign ELF. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;

struct Pokemon {
    u32 personality, ot;
    u8 identity[20];
    u16 checksum, hpLost;
    u32 secure[12];
    u8 partyData[20];
};
_Static_assert(sizeof(struct Pokemon) == 100, "campaign Pokemon layout");

extern struct Pokemon gParties[];
extern const u8 sSubstructOffsets[4][24];
extern const u8 *const sStatNames[6];
extern u8 gStringVar1[], gStringVar2[], gStringVar3[];
extern u16 gSpecialVar_Result, gSpecialVar_0x8006, gSpecialVar_0x8007, gSpecialVar_0x8008;
extern u32 GetMonData2(struct Pokemon *, u32);
extern void SetMonData(struct Pokemon *, u32, const void *);
extern void CalculateMonStats(struct Pokemon *);
extern u32 CheckBagHasItem(u16, u16), RemoveBagItem(u16, u16);
extern u8 *StringCopy(u8 *, const u8 *);
extern u8 *ConvertIntToDecimalStringN(u8 *, int, u8, u8);
extern u8 *GetMonNickname(struct Pokemon *, u8 *);
extern u32 ConstantMod24(u32);

enum { SPECIES = 18, HP_IV = 48, IS_EGG = 54, LEVEL = 64, HYPER_HP = 90, CAP = 133 };
enum { READY = 1, TOO_YOUNG, UNCHANGED, INVALID, NO_CAP };
enum { RESTORE, ZERO };

/* In the growth block, bits 16..25 hold the item. The following six bits were
 * reserved and cleared by native mon creation. They travel with the boxed mon. */
static u32 *growthWord(struct Pokemon *mon)
{
    return &mon->secure[3 * sSubstructOffsets[0][ConstantMod24(mon->personality)]];
}

static u32 zeroBit(struct Pokemon *mon, u32 stat)
{
    return ((*growthWord(mon) ^ mon->personality ^ mon->ot) >> (26 + stat)) & 1;
}

static void setZeroBit(struct Pokemon *mon, u32 stat, u32 enabled)
{
    u32 *word = growthWord(mon);
    u32 bit = 1u << (26 + stat);
    u32 plain = *word ^ mon->personality ^ mon->ot;
    if (!!(plain & bit) == enabled)
        return;
    /* Native checksum sums decrypted halfwords modulo 65536. Only one high
     * halfword changes, and the same XOR flips the encrypted bit in place. */
    mon->checksum += enabled ? (bit >> 16) : -(bit >> 16);
    *word ^= bit;
}

/* Called only by the battle-stat calculation and cap eligibility sites.
 * Breeding, Hidden Power and generic Get(Box)MonData keep their native IVs. */
u32 ReadUntrainedIV(struct Pokemon *mon, u32 field)
{
    return zeroBit(mon, field - HP_IV) ? 0 : GetMonData2(mon, field);
}

u32 EffectiveIV(struct Pokemon *mon, u32 stat)
{
    return GetMonData2(mon, HYPER_HP + stat) ? 31 : ReadUntrainedIV(mon, HP_IV + stat);
}

void ExtractIVs(struct Pokemon *mon, u16 *summary)
{
    static const u8 index[] = {16,18,19,22,20,21}; /* HP, Atk, Def, Spe, SpA, SpD */
    for (u32 stat = 0; stat < 6; stat++)
        summary[index[stat]] = EffectiveIV(mon, stat);
}

static u32 eligible(void)
{
    u32 slot = gSpecialVar_0x8008, stat = gSpecialVar_0x8007, mode = gSpecialVar_0x8006;
    if (slot >= 6 || stat >= 6 || mode > ZERO)
        return INVALID;
    struct Pokemon *mon = &gParties[slot];
    if (!GetMonData2(mon, SPECIES) || GetMonData2(mon, IS_EGG))
        return INVALID;
    if (GetMonData2(mon, LEVEL) < 50)
        return TOO_YOUNG;
    if (mode == RESTORE)
        return (GetMonData2(mon, HYPER_HP + stat) || zeroBit(mon, stat)) ? READY : UNCHANGED;
    if (EffectiveIV(mon, stat) == 0)
        return UNCHANGED;
    return CheckBagHasItem(CAP,1) ? READY : NO_CAP;
}

void PreviewAdjustment(void)
{
    gSpecialVar_Result = eligible();
    if (gSpecialVar_Result != READY)
        return;
    u32 stat = gSpecialVar_0x8007;
    struct Pokemon *mon = &gParties[gSpecialVar_0x8008];
    GetMonNickname(mon, gStringVar1);
    u8 *end = gStringVar1;
    while (*end != 0xff)
        end++;
    *end++ = 0; /* game space */
    StringCopy(end,sStatNames[stat]);
    ConvertIntToDecimalStringN(gStringVar2, EffectiveIV(mon,stat), 0, 2);
    u32 target = gSpecialVar_0x8006 == ZERO ? 0 : GetMonData2(mon,HP_IV + stat);
    ConvertIntToDecimalStringN(gStringVar3, target, 0, 2);
}

void ApplyAdjustment(void)
{
    gSpecialVar_Result = eligible();
    if (gSpecialVar_Result != READY)
        return;
    u32 zero = gSpecialVar_0x8006 == ZERO;
    if (zero && !RemoveBagItem(CAP,1)) {
        gSpecialVar_Result = NO_CAP;
        return;
    }
    struct Pokemon *mon = &gParties[gSpecialVar_0x8008];
    u32 stat = gSpecialVar_0x8007;
    u8 off = 0;
    SetMonData(mon,HYPER_HP + stat,&off);
    setZeroBit(mon,stat,zero);
    CalculateMonStats(mon);
}
