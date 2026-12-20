export function onMapOpened(name) {
    if (name !== "TwoIsland_Frlg") return;
    map.setBorderDimensions(width, height);
    if (map.getBorderWidth() !== width || map.getBorderHeight() !== height)
        throw new Error("Dimensões incorretas");
    for (let y = 0; y < height; y++) {
        const line = [];
        for (let x = 0; x < width; x++) {
            const id = cells[y * width + x] & 1023;
            map.setBorderMetatileId(x, y, id, false, false);
            line.push(map.getBorderMetatileId(x, y));
        }
        utility.log("BORDA " + line.join(","));
    }
    utility.log("BORDA_OK");
}
