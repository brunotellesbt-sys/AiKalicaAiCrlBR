export function onMapOpened(name) {
    if (name !== "Oficina") return;
    const original = map.getBlock(4, 4);
    map.setBlock(4, 4, 3, 1, 4);
    const changed = map.getBlock(4, 4);
    map.setBlock(4, 4, original.rawValue);
    if (original.rawValue === 0x3002 && changed.rawValue === 0x4403
        && map.getBlock(4, 4).rawValue === original.rawValue) {
        utility.log("OFICINA_OK " + map.getWidth() + "x" + map.getHeight());
    }
}
