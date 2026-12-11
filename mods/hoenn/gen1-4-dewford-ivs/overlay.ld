ENTRY(CounterIV)
SECTIONS {
    .service 0x09fd7680 : { *(.text*) *(.rodata*) }
    .menu 0x09ff1900 : { *(.menu) }
    /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
ASSERT(SIZEOF(.service) <= 0x980, "service overlaps the next coastal bank")
ASSERT(SIZEOF(.menu) <= 0x700, "counter overlaps the Atlas bank")
ConstantMod24 = 0x081c3c4c;  /* ARM */
GetMonData2 = 0x081c550d;
SetMonData = 0x081c679d;
CalculateMonStats = 0x081c7ce5;
CheckBagHasItem = 0x08167ca5;
RemoveBagItem = 0x08168869;
GetMonNickname = 0x081aec8d;
StringCopy = 0x0821f93d;
ConvertIntToDecimalStringN = 0x0821fa75;
gParties = 0x020365cc;
sSubstructOffsets = 0x08aaee30;
sStatNames = 0x088a9ba8;
gStringVar1 = 0x0203b4a8;
gStringVar2 = 0x0203b3a8;
gStringVar3 = 0x0203b2a8;
gSpecialVar_Result = 0x02001506;
gSpecialVar_0x8006 = 0x02001512;
gSpecialVar_0x8007 = 0x02001510;
gSpecialVar_0x8008 = 0x0200150e;
