export function onMapOpened(name) {
    if (name !== "JourneyCeladonChannel") return;
    if (map.getShowLocationName()) throw new Error("Canal já anuncia a entrada");
    map.setShowLocationName(true);
    utility.log("AVISO_OK " + map.getShowLocationName());
}
