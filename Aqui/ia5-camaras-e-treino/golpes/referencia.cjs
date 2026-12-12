// Export a temporary Gen 9 comparison set from the pinned @pkmn/dex package.
const { Dex } = require('@pkmn/dex')
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const meta = JSON.parse(readFileSync(join(require.resolve('@pkmn/dex'), '../../package.json'), 'utf8'))
if (meta.version !== '0.11.2') throw new Error('Use @pkmn/dex 0.11.2')
const root = join(__dirname, '../../../tools/hoenn')
const load = name => JSON.parse(readFileSync(join(root, name + '.json'), 'utf8'))
const catalog = load('catalog_metadata')
const reference = load('data/scarlet-violet-database')
const dex = Dex.forGen(9)

async function extract() {
  const species = {}
  const moves = {}
  for (const m of dex.moves.all()) {
    if (m.num <= 0 || m.isNonstandard != null) continue
    moves[m.id] = {
      type: m.type, category: m.category, power: m.basePower,
      accuracy: m.accuracy === true ? 0 : m.accuracy, pp: m.pp, priority: m.priority
    }
  }
  for (const [sid, native] of Object.entries(catalog.species)) {
    if (native.national_dex > 493) continue
    const key = reference.species[sid]?.key
    if (!key) {
      species[sid] = {status: 'sem_chave'}
      continue
    }
    const s = dex.species.get(key)
    if (!s.exists || s.num !== native.national_dex) {
      species[sid] = {status: 'revisar_id', key}
      continue
    }
    if (s.isNonstandard != null) {
      species[sid] = {status: s.isNonstandard, key}
      continue
    }
    const data = await dex.learnsets.get(s.id)
    const methods = {}
    for (const [id, tags] of Object.entries(data.learnset || {})) {
      const sv = tags.filter(t => /^9(L\d+|[MET])$/.test(t))
      if (sv.length) methods[id] = sv
    }
    species[sid] = {status: Object.keys(methods).length ? 'direto' : 'sem_tabela', key, methods}
  }
  process.stdout.write(JSON.stringify({species, moves}) + '\n')
}
extract().catch(e => { console.error(e); process.exitCode = 1 })
