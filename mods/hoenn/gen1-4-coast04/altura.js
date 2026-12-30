// Porymap 6.3.1. Única mudança em J1525 e J9: elevação da água livre.
export function onMapOpened(name) {
    if (name === "EverGrandeCity" && map.getWidth() === 40 && map.getHeight() === 80) {
        const edge = [[38,70]];
        for (let y = 56; y <= 68; y++) edge.push([39, y]);
        for (const [x,y] of edge) {
            if (map.getBlock(x,y).rawValue !== 0x3170) throw new Error("J9 divergente");
            map.setBlock(x,y,0x1170,true,true);
            if (map.getBlock(x,y).rawValue !== 0x1170) throw new Error("Altura divergente");
            utility.log("CELULA " + x + " " + y + " " + map.getBlock(x, y).rawValue);
        }
        utility.log("EVER_OK 14");
        return;
    }
    if (name !== "JourneyAtlasCoast04" || map.getWidth() !== 8 || map.getHeight() !== 8) return;
    const cells = [];
    for (let y = 0; y < 8; y++) {
        for (let x = 0; x < 8; x++) {
            const old = map.getBlock(x, y).rawValue;
            if (old === 0x3170 || old === 0x0170) cells.push([x, y]);
            else if (old !== 0x1170 && old !== 0x15f9) throw new Error("J1525 divergente");
        }
    }
    if (cells.length !== 48) throw new Error("Número de casas divergente");
    for (const [x, y] of cells) {
        map.setBlock(x, y, 0x1170, true, true);
        if (map.getBlock(x, y).rawValue !== 0x1170) throw new Error("Altura divergente");
        utility.log("CELULA " + x + " " + y + " " + map.getBlock(x, y).rawValue);
    }
    utility.log("COAST04_OK 48");
}
