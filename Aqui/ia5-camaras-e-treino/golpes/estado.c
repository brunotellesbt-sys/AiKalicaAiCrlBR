#include "../../../tools/rom_hacks/mgba_bridge.c"

// In-memory rewind between stat controls only. Persistence tests use battery saves.
size_t state_size(void) { return core->stateSize(core); }
int get_state(void *data) { return core->saveState(core, data); }
int put_state(const void *data) { return core->loadState(core, data); }
