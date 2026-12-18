"""Retirar conteúdo exclusivo das bases sem renumerar o save ou os golpes."""

from pathlib import Path
from functools import cache
import lzma
import re
from runpy import run_path
from struct import pack, unpack_from

JOINT = Path(__file__).resolve().parent.parent / "gen1-4-joint"


@cache
def index():
    """Limites do ELF versionado da própria campanha, sem procurar opcodes por padrão."""
    raw = lzma.decompress((JOINT / "symbols.xz").read_bytes())
    sections = run_path(str(JOINT / "elf.py"))["headers"](raw)[2]
    (table,) = [s for s in sections if s[1] == 2]
    names = sections[table[6]][4]
    result = {}
    for i in range(table[4], table[4] + table[5], table[9]):
        key, addr, size = unpack_from("<III", raw, i)
        if not size or not 0x8000000 <= addr < 0xA000000:
            continue
        name = raw[names + key : raw.index(b"\0", names + key)].decode()
        if raw[i + 12] & 15 == 2:
            addr &= ~1
        result[addr - 0x8000000] = (name, size)
    return result


def encode(text):
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    spec = {" ": 0, ".": 0xAD, "!": 0xAB, "?": 0xAC, "/": 0xFE}
    return (
        bytes(spec[c] if c in spec else 0xBB + chars.index(c) for c in text) + b"\xff"
    )


def ref(at):
    return pack("<I", at + 0x08000000)


def put(buf, at, end, content=b""):
    if end - at < len(content):
        raise ValueError(hex(at))
    buf[at:end] = content.ljust(end - at, b"\0")


def replace(buf, addr, value):
    put(buf, addr, addr + index()[addr][1], value)


def retired(buf):
    # Retirar os recursos exclusivos. Os pontos públicos Thumb devolvem
    # falso em chamadas legadas. Os nomes de mapa continuam habilitados.
    assets = re.compile(
        r"^(?:gTileset(?:Tiles|Palettes|Pointer)?_(?:Unknown)?SecretBase|gMetatile(?:Attributes|s)_SecretBase|gDecorIcon|DecorGfx_|gDecorations$|sSecretBase(?:Entrance|Owner|Facility)|SecretBase_|gFieldEffectScript_(?:(?:Use|Show)SecretPower|SecretBase)|(?:gTV|TV)SecretBase|.*_PokemartDecor|LilycoveCity_DepartmentStore_5F_Pokemart|Route104_PrettyPetalFlowerShop_Pokemart_Plants)"
    )
    # Remover as descrições próprias do catálogo sem limpar texto compartilhado.
    descriptions = {
        unpack_from("<I", buf, 0x5532C8 + 40 * i + 24)[0] - 0x8000000
        for i in range(121)
    }
    if len(descriptions) != 110:
        raise ValueError("Revisar os itens")
    for addr in descriptions:
        if not (0x402853 <= addr <= 0x403B3D):
            raise ValueError("Descrição fora do catálogo")
        replace(buf, addr, b"\xff")
    # O menu de depuração também oferecia mobília.
    put(buf, 0x5525B4, 0x5525FC, bytes(buf[0x5525C0:0x5525FC]))
    for addr, (name, size) in index().items():
        if name.startswith("gText_") and "Decor" in name or addr == 0x421207:
            replace(buf, addr, b"\xff")
        if assets.match(name):
            put(buf, addr, addr + size)
        if (
            0x20FC64 <= addr < 0x21286C
            or 0x10CB80 <= addr < 0x10FFC0
            or 0x1100C4 <= addr < 0x110328
            or 0x22D9B4 <= addr < 0x22DDF8
            or name
            in {
                "TryPutSecretBaseVisitOnAir",
                "TryPutSecretBaseSecretsOnAir",
                "SetUpFieldMove_SecretPower",
                "IsFieldMoveUnlocked_SecretPower",
                "GetSecretBaseNearbyMapName",
                "OverrideSecretBaseDecorationSpriteScript",
                "PlayerPC_Decoration",
                "CreateDecorationShop1Menu",
                "CreateDecorationShop2Menu",
                "CreateSecretBaseEnemyParty",
                "GetSecretBaseTrainerClass",
                "GetSecretBaseTrainerPicIndex",
                "Debug_Display_DecorationInfo",
                "DebugAction_Give_Decoration",
                "DebugAction_Give_Decoration_SelectId",
            }
            or name.startswith(
                (
                    "MetatileBehavior_IsSecretBase",
                    "MetatileBehavior_IsOpenSecretBase",
                    "MetatileBehavior_IsRecordMixingSecretBase",
                    "FldEff_UseSecretPower",
                    "FldEff_SecretPower",
                )
            )
        ):
            if size < 4:
                raise ValueError(name)
            replace(
                buf,
                addr,
                bytes([int(name == "SecretBaseMapPopupEnabled"), 0x20, 0x70, 0x47]),
            )
    # 24 listas contíguas de objetos, warps e eventos do grupo 25.
    put(buf, 0x12AD3C0, 0x12AF820)
    # Um MOVE_NONE seria igual ao slot vazio de um integrante da equipe.
    # Usar um ID inalcançável só na lista de ações de campo.
    put(buf, 0x6E5284, 0x6E5290, bytes(8) + b"\xff\xff")
    # BedroomPC abre diretamente PlayerPC. Itens, correio e sair.
    replace(buf, 0x1B8A24, bytes.fromhex("18e0"))
    put(buf, 0xAAA000, 0xAAA004, bytes([0, 1, 3]))
    put(buf, 0xAA9F10, 0xAA9F18)
    for start, warp in [(0x2B1FB3, 0x2B202F), (0x2B2E63, 0x2B2EDF)]:
        # Manter os gatilhos de relógio e rival de ambos os quartos.
        put(buf, start + 33, start + 44, b"\x02")
        put(buf, warp, warp + 23)
        put(buf, start - 6, start)
    # Os slots de objetos decorativos dos quartos não recebem mais sprites.
    from campanha import Campaign

    game = Campaign(bytes(buf))
    for key, name in game.names.items():
        if name not in (
            "LittlerootTown_BrendansHouse_2F",
            "LittlerootTown_MaysHouse_2F",
        ):
            continue
        game.map(key)
        slots = game.offsets[key, "object_events"]
        if [unpack_from("<H", buf, q + 20)[0] for q in slots[1:13]] != list(
            range(174, 186)
        ):
            raise ValueError(name)
        e = unpack_from("<I", buf, game.headers[key] + 4)[0] - 0x8000000
        buf[e] -= 12
        put(buf, slots[1], slots[-1] + 24, bytes(buf[slots[13] : slots[-1] + 24]))


def scripts(buf):
    # Os vendedores passam a orientar o jogador. Não chamar o sistema
    # de decoração nem abrir uma loja vazia. Textos no idioma da campanha.
    cursor = 0x2F65FC

    def npc(addresses, text, mode=2):
        nonlocal cursor
        raw = encode(text)
        assert cursor + len(raw) <= 0x2F68F6
        buf[cursor : cursor + len(raw)] = raw
        for addr in addresses:
            replace(buf, addr, b"\x0f\x00" + ref(cursor) + bytes([9, mode, 2]))
        cursor += len(raw)

    npc([0x2D1DDE, 0x2D1DF0], "The wind is strong up here!")
    npc([0x2D1DE7, 0x2D1E1C], "Cross the bridges to explore/FORTREE CITY.")
    npc([0x2D9D8A, 0x2D9EA0], "Looking for supplies?/Try the second floor.")
    npc([0x2D9DC0, 0x2D9E50], "You can buy vitamins/on the third floor.")
    npc([0x2D9DEE, 0x2D9E59], "We sell TMs on the fourth floor.")
    npc([0x2D9E1E, 0x2DA013, 0x2DA04C], "The rooftop has vending machines.")
    npc([0x2942E6, 0x294314], "The harbor is east of the market.")
    npc([0x2DCD57, 0x2DCD76], "You can see the stars from/the SPACE CENTER.")
    npc([0x2AD78A], "Tall grass can hide a TRAINER!")
    npc([0x2AD793], "TRAINER TIPS/Walk through tall grass.", 3)
    npc(
        [0x31A370, 0x31A4CE, 0x31A7E4, 0x31A801],
        "Trade BP for vitamins or/held items at the counter.",
    )
    npc([0x2C99FA, 0x2C9E40], "Trade your coins for TMs/at the next counter.")
    npc([0x2E1118], "I saw a WAILMER out at sea!")
    npc([0x3A70A4], "Every trip gives me a new story!")
    # Remover o desvio de Slateport e reaproveitar a explicação de berries.
    put(buf, 0x29400D, 0x294020, bytes(buf[0x294016:0x294020]))
    replace(buf, 0x2E4697, b"\x05" + ref(0x2E4665))
    # Lanette ainda libera o PC. A conclusão da galeria conserva sua flag.
    replace(buf, 0x2E559D, bytes.fromhex("6a5a29a10b29830005") + ref(0x2E55CA))
    replace(buf, 0x2D36BA, bytes.fromhex("29ec00686b02"))
    replace(buf, 0x31E19D, b"\x05" + ref(0x31E295))
    # A oitava sala mantém a entrega, a tentativa com bolsa cheia e a saída.
    # Reutilizar giveitem RARE CANDY, como na primeira sala.
    for addr in (0x324741, 0x325676):
        put(buf, addr, addr + 42, bytes(buf[0x3245C0:0x3245CC]) + b"\x03")
    replace(buf, 0x3256D3, bytes(buf[0x3256C0:0x3256D3]))
    put(buf, 0x324733, 0x324737, ref(0x38C50A))
    replace(buf, 0x32528E, encode("Come back with room in your BAG."))
    # Oficina de cinzas. Cinco flautas mais sair, sem cadeira ou mesa.
    buf[0x1496D6] = 6
    put(buf, 0x6E6648, 0x6E6654, bytes(buf[0x6E6650:0x6E6654]))
    for addr in (0x32990A, 0x32994B):
        replace(buf, addr, b"\x05" + ref(0x32998C))
    for addr in (0x329B07, 0x329B1B):
        # Recibo pendente de uma versão anterior. Usar a entrega de flauta azul.
        replace(
            buf,
            addr,
            b"\x05"
            + ref(
                next(
                    a
                    for a, (n, _) in index().items()
                    if n == "Route113_GlassWorkshop_EventScript_GiveBlueFlute"
                )
            ),
        )
    for addr, text in {
        0x391033: "This move changes with the/terrain in battle. Want the TM?",
        0x3910D8: "Try SECRET POWER in battle!/Its effect depends on the terrain.",
        0x3251FD: "YOUR REWARD IS READY!",
        0x325B56: "You solved my last puzzle!/You earned this prize!",
        0x39D224: "Our rival TRAINER is out/exploring HOENN today!",
        0x39F5D2: "We love the way our TRAINER/battles!",
        0x55AE38: "OUTDOORS",
        0x404A4D: "OUTDOORS",
        0x1095740: "OUTDOORS",
        0x3A7ECC: "On the road",
        0x3A7EE4: "Taking trips",
        0x3A7EFA: "I love exploring new places!",
    }.items():
        replace(buf, addr, encode(text))
    for addr, (name, sz) in index().items():
        if name.startswith("GiddyText_SecretBases"):
            replace(buf, addr, encode("I love the outdoors!"))
        if name.endswith("House4_Text_Skitty"):
            continue
        if name.startswith(
            (
                "FortreeCity_DecorationShop_Text_",
                "LilycoveCity_DepartmentStore_5F_Text_",
                "SootopolisCity_House6_Text_",
                "MossdeepCity_House4_Text_",
                "Route119_Text_CanYourMonMakeSecretBase",
                "Route119_Text_TrainerTipsDecoration",
                "gText_ComeBackWithSecretPower",
                "SlateportCity_Text_BuyBricks",
                "BattleFrontier_ExchangeServiceCorner_Text_WishIHadAllDolls",
                "BattleFrontier_ExchangeServiceCorner_Text_GoGetYourOwnDoll",
            )
        ):
            replace(buf, addr, b"\xff")
    put(buf, 0x3A6D81, 0x3A70A4, b"\xff")
    for addr in (0x329A1F, 0x329A41):
        replace(buf, addr, b"\x03")
    # Anular também o texto de compra se um save veio de uma versão anterior.
    for addr in (0x2D36E1, 0x2DCD93, 0x29430A, 0x2E1169):
        replace(buf, addr, b"\x6c\x02")
    # Listas de prêmios exclusivas, sem atingir a loja de TMs ou as vitaminas.
    for lo, hi in [
        (0x2C9A16, 0x2C9BA8),
        (0x2C9E85, 0x2C9F26),
        (0x31A382, 0x31A4CE),
        (0x31A4CE + index()[0x31A4CE][1], 0x31A5AA),
    ]:
        put(buf, lo, hi)


def remove(buf):
    retired(buf)
    scripts(buf)
