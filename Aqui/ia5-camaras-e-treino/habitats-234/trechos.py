"""Separately version the field lanes and the two #233 controls."""

# Packed map, habitat, west end of lane, east end. Coordinates are zero-based.
LANES = {
    "12-item": (0x251E, 1, 20, 36, 23),
    "12-casa": (0x251E, 1, 20, 86, 23),
    "114-queda": (29, 1, 9, 13, 12),
    "12-mar": (0x251E, 1, 20, 57, 23),
    "12-terra": (0x251E, 0, 8, 114, 11),
    "114-mar": (29, 1, 0, 16, 7),
    "114-terra": (29, 0, 18, 42, 24),
    "Pallet": (0x2500, 1, 11, 25, 17),
    "Cinnabar": (0x2508, 1, 4, 16, 8),
    "115-mar": (30, 1, 7, 40, 13),
    "115-terra": (30, 0, 4, 6, 8),
    "104-terra": (19, 0, 2, 7, 8),
    "104-mar": (19, 1, 14, 15, 22),
    "10-terra": (0x251C, 0, 7, 7, 13),
    "10-mar": (0x251C, 1, 17, 46, 21),
    "Lavender": (0x4C11, 1, 20, 42, 26),
    "Vermilion": (0x2505, 1, 26, 32, 31),
    "Slateport": (1, 1, 29, 21, 33),
    "One-mar": (0x252E, 1, 30, 6, 36),
    "One-terra": (0x252E, 0, 18, 33, 21),
}

LUNAR = {"lua-inicio": (0x6006, 1, 33, 42, 35), "lua-final": (0x6006, 1, 33, 42, 35)}

# Keep the secondary consumers of the actor in case 13 distinct from the encounter samples.
SHARED = (0x250D, 0x2539, 0x2328, 0x233C, 0x233D, 0x233E, 0x2351, 0x2352, 0x2C09, 0x2E00, 0x2E03)
TARGETS = tuple(sorted({lane[0] for lane in LANES.values()}))
CONTROLS = (13, 0x250A, 0x5703)
EXTRA_GYMS = tuple(range(0x5700, 0x5708))
PRIMARY = sorted(set(TARGETS + CONTROLS + EXTRA_GYMS + SHARED))

# The three outdoor maps changed by #248. Do not expand the historical #230 sample.
COAST = (30, 0x2500, 0x2538)
