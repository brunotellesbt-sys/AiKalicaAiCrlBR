// Duas faces completas na emenda. Preservar as alturas e colisões.
export function onMapOpened(name) {
    const city = name === "MossdeepCity";
    if (!city && name !== "Route127") return;
    const y = city ? 39 : 0;
    const old = city ? [0x17a,0x071,0x06b,0x06d,0x17c] : [0x17a,0x071,0x073,0x075,0x0be];
    const face = city ? [0x17d,0x079,0x079,0x079,0x17e] : [0x172,0x173,0x173,0x173,0x173];
    if (map.getWidth() !== 80 || map.getHeight() !== (city ? 40 : 80)) throw new Error(name);
    for (let i=0; i<5; ++i) {
        const x=73+i, before=map.getBlock(x,y).rawValue;
        if ((before & 1023) !== old[i]) throw new Error(name + " divergente");
        const after=(before & 0xfc00) | face[i];
        map.setBlock(x,y,after,true,true);
        if (map.getBlock(x,y).rawValue !== after) throw new Error("Face divergente");
        utility.log("CELULA " + x + " " + y + " " + after);
    }
    utility.log(name + "_OK 5");
}
