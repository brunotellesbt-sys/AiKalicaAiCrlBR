const manager = () => EJS_emulator.gameManager;
const clock = () => manager().getFrameNum();
const wait = ms => new Promise(done => setTimeout(done, ms));
const button = (key, value) => manager().simulateInput(0, key, value);
const keys = {A: 8, B: 0, start: 3, up: 4, down: 5, left: 6, right: 7};

window.pilot = {
    async frames(count) {
        const start = clock();
        const deadline = performance.now() + Math.max(12500, count * 130);
        while (clock() - start < count) {
            if (performance.now() > deadline) throw Error('Emulator frame counter stalled');
            await wait(3);
        }
    },
    speed(multiplier) {
        manager().setFastForwardRatio(4);
        manager().toggleFastForward(Number(multiplier === 4));
    },
    async press(key, release = 18) {
        button(keys[key], 1);
        try { await this.frames(5); }
        finally { button(keys[key], 0); }
        await this.frames(release);
    },
    async boot() {
        const data = new Uint8Array(await (await fetch('fixture.sav')).arrayBuffer());
        manager().writeFile(manager().getSaveFilePath(), data);
        manager().loadSaveFiles();
        manager().functions.restart();
        this.speed(4);
        await this.frames(1200);
        await this.press('start', 360);
        for (let i = 0; i < 3; i++) await this.press('A', 330);
        await this.frames(1050);
        this.speed(1);
    },
    locate() {
        const s = manager().getState();
        // Only inspect live external work RAM inside the mGBA state.
        const headers = [];
        for (let i = 0; i < 1024; i++) {
            if (s[i+3] === 1 && !s[i+1] && !s[i+2] && s[i] < 64 &&
                s.slice(i+16, i+28).every((v,j) => v === window.romTitle[j])) headers.push(i);
        }
        if (headers.length !== 1) throw Error('Native mGBA state header: ' + JSON.stringify(headers));
        const base = headers[0], candidates = [], refs = [];
        const view = new DataView(s.buffer,s.byteOffset,s.byteLength);
        const sig = [2,0,22,0,0,45,255,0,255,255,255,255];
        for (let off = 0; off < 0x40000 - sig.length; off += 4) {
            const idx = base + 0x21000 + off;
            if (!sig.every((v,j) => s[idx+j] === v)) continue;
            candidates.push(idx);
            for (let j = base+0x19000; j < base+0x21000; j+=4) {
                if (view.getUint32(j,true) === 0x02000000 + off) {refs.push(idx); break;}
            }
        }
        const found = refs.length === 1 ? refs : candidates;
        if (found.length !== 1) throw Error('SaveBlock1 candidates: ' + JSON.stringify({candidates,refs}));
        this.saveOffset = found[0];
        return this.position();
    },
    position() {
        const s = manager().getState(), at = this.saveOffset;
        const view = new DataView(s.buffer,s.byteOffset,s.byteLength);
        return [s[at+4], s[at+5], view.getInt16(at,true), view.getInt16(at+2,true)];
    },
    async move(key, target) {
        let observed;
        const start = clock();
        button(keys[key], 1);
        try {
            do {
                observed = this.position();
                if (target.every((v,i) => v === observed[i])) return;
                await wait(3);
            } while (clock() - start < 160);
            throw Error('Movement ' + key + ' towards ' + target + ' ended at ' + observed);
        } finally { button(keys[key], 0); }
    },
    async route({crossing, rate, delay = 0}) {
        this.speed(1);
        manager().loadState(this.field);
        await this.frames(35 + delay);
        const origin = [0,45,2,22];
        if (this.position().join() !== origin.join()) throw Error('Starting tile changed');
        this.speed(rate);
        const f0 = clock(), t0 = performance.now();
        const target = crossing ? [0,46,59,22] : [0,45,0,22];
        await this.move('left',target);
        await this.frames(45);
        const turn = this.position();
        await this.move('right',origin);
        await this.frames(45);
        const elapsed = (performance.now()-t0)/1000, frames = clock()-f0;
        this.speed(1);
        const end = this.position();
        if (turn.join()!==target.join() || end.join()!==origin.join()) throw Error('Round trip: '+[turn,end]);
        return {rate,crossing,origin,turn,end,seconds:elapsed,frames,seconds_per_100_frames:100*elapsed/frames};
    }
};
