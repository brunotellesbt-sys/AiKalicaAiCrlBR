#include "../../../tools/rom_hacks/mgba_bridge.c"

int checkpoint_size(void) {
    return core->stateSize(core);
}

int save_checkpoint(void *buffer) {
    return core->saveState(core, buffer);
}

int load_checkpoint(void *buffer) {
    return core->loadState(core, buffer);
}
