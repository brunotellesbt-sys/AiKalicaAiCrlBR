ENTRY(Move)
SECTIONS {
    .keys 0x0817a27c : { *(.keys) }
    .markers 0x09ff1068 : { *(.text.Load*) *(.text.Focus*) }
    .status 0x09ff1884 : { *(.text.Caption*) *(.text.Move*) }
    .counter 0x09ff12b8 : { *(.text.Count*) *(.label) }
    /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
ASSERT(ADDR(.keys) + SIZEOF(.keys) <= 0x0817a2aa, "Input handler overflow")
ASSERT(ADDR(.markers) + SIZEOF(.markers) <= 0x09ff1200, "Atlas migration overlap")
ASSERT(ADDR(.counter) + SIZEOF(.counter) <= 0x09ff1340, "Eon Ticket overlap")
ASSERT(ADDR(.status) + SIZEOF(.status) <= 0x09ff1a00, "Lavender overlap")
ToggleZoom = 0x0817a5b8;
OtherKeys = 0x0817a586;
FinishFrame = 0x0817a25a;
sWorldDex = 0x02009a74;
sWorldDexLocations = 0x0890495c;
gSprites = 0x02039d50;
sMarkerTemplate = 0x089048e4;
sCaptionColors = 0x08904910;
JourneyWorldDexLocationCount = 0x0817a0f9;
JourneyHabitatHasSpecies = 0x081755c5;
JourneySpeciesAllowed = 0x08179689;
DestroySprite = 0x0821b929;
CreateSprite = 0x0821c9ad;
WorldDexZoom = 0x08179e09;
CopyWindowToVram = 0x0824d1cd;
FillWindowPixelRect = 0x0824d5a5;
StringCopy = 0x0821f93d;
ConvertIntToDecimalStringN = 0x0821fa75;
AddTextPrinterParameterized4 = 0x081952a5;
