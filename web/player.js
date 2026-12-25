'use strict';
const status = document.querySelector('#status');
const play = document.querySelector('#play');
const fileInput = document.querySelector('#local-rom');
const dataPath = 'emulator/';
let launched = false;
let launching = false;
let objectUrl;
const edition = document.querySelector('#edition');
let editions;
let defaultAtlas;
let singleRelease;
let editionError;
let editionsReady = loadEditions().catch(showCatalogError);

// Bound each small JSON request independently. A failed validation never
// becomes a successful catalog just because the network is back.
async function catalogJson(file) {
  for (let attempt = 0; attempt < 2; attempt++) {
    if (attempt) await new Promise(resolve => setTimeout(resolve, 300));
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 6000);
    try {
      const response = await fetch('games/' + file, {cache: 'no-store', signal: controller.signal});
      if (response.ok) return await response.json();
      // Legacy single-ROM sites only have release.json.
      if (response.status === 404 && file === 'versions.json') {
        if (attempt) return undefined;
      } else if (response.status !== 408 && response.status < 500) {
        break;
      }
    } catch (error) {
      if (error.name !== 'AbortError' && error.name !== 'TypeError') throw error;
    } finally {
      clearTimeout(timer);
    }
  }
  throw new Error('Could not load ' + file + '. Please retry.');
}

function showCatalogError(error) {
  editionError = error;
  play.textContent = 'Retry editions';
  document.querySelector('#download').hidden = true;
  status.textContent = error.message;
}

async function loadEditions() {
  const info = await catalogJson('versions.json');
  if (info === undefined) {
    // Only a legacy single-edition site can offer this download.
    const legacy = await catalogJson('release.json');
    if (legacy.edition_catalog) throw new Error('The edition list is unavailable. Please retry.');
    singleRelease = validateRelease(legacy);
    showDownload(singleRelease);
    return;
  }
  if (info.validated !== true || !Array.isArray(info.variants) || info.variants.length !== 4) {
    throw new Error('The four editions are unavailable.');
  }
  for (const row of info.variants) validateRelease(row);
  const names = new Set(info.variants.map(row => row.file));
  if (names.size !== 4 || [...edition.options].filter(option => !option.disabled).some(option => !names.has(option.value))) {
    throw new Error('The edition list is invalid.');
  }
  const rows = [...info.variants];
  if (['atlas-surf-layout','atlas-route-pruning','pwt-complete-rosters','sootopolis-rescue','titan-story','crossover-badges','pwt-arena-positions','phione-frontier','atlas-approved-routes','gen1-4-atlas-campaign','extra-gyms','dewford-coast-safety','generated-area-review','coast-scenery-review','sevii-route-boundaries','game-continuity-review','arrival-coast-review','coastal-ecology','generated-world-audit','badge-story','coastal-closures','sevii-integrated-piers'].includes(info.validation_scope)) {
    const review = validateRelease(await catalogJson('review.json'));
    const normal = rows.find(row => row.file === review.base_normal_file);
    if (review.file !== 'Pokemon-Journey-TESTE.gba' || !normal ||
        review.base_normal_sha256 !== normal.sha256 || review.automatic_trainer_approaches !== false ||
        review.random_wild_encounters !== false || review.separate_save_identity !== true) {
      throw new Error('The test edition does not match the current game.');
    }
    rows.push(review);
    const option = edition.querySelector('[value="Pokemon-Journey-TESTE.gba"]');
    option.disabled = false;
    option.hidden = false;
  }
  editions = rows;
  document.querySelector('#edition-label').hidden = false;
  document.querySelector('#edition-description').hidden = false;
  if (info.atlas?.file === 'atlas-atual.png') {
    defaultAtlas = info.atlas;
  }
  updateDownload();
}

function validateRelease(info) {
  if (!/^Pokemon-Journey-[A-Za-z0-9-]+\.gba$/.test(info.file) ||
      !/^[a-f0-9]{64}$/.test(info.sha256) || !Number.isInteger(info.bytes) ||
      info.bytes < 192 || info.bytes > 32 * 1024 * 1024) {
    throw new Error('The release information is invalid.');
  }
  return info;
}
function editionUrl(row) {
  return 'games/' + row.file + '?sha256=' + row.sha256;
}
function showDownload(row) {
  document.querySelector('#download-rom').href = editionUrl(row);
  const version = document.querySelector('#rom-version');
  version.textContent = 'SHA-256 ' + row.sha256.slice(0, 8) + '…';
  version.title = row.sha256;
  document.querySelector('#download').hidden = false;
}
function updateDownload() {
  const row = editions?.find(row => row.file === edition.value);
  if (!row) return;
  showDownload(row);
  const chart = row.atlas?.file === 'atlas-gen1-4.png' ? row.atlas : defaultAtlas;
  if (chart) {
    const link = document.querySelector('#current-atlas');
    link.href = chart.file + '?sha256=' + chart.sha256;
    link.hidden = false;
  }
}
edition.addEventListener('change', updateDownload);

async function sha256(bytes) {
  return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)),
    byte => byte.toString(16).padStart(2, '0')).join('');
}

async function release() {
  await editionsReady;
  if (editionError) throw editionError;
  return editions ? editions.find(row => row.file === edition.value) : singleRelease;
}

async function launch(localFile) {
  if (launched || launching) return;
  launching = true;
  play.disabled = true;
  fileInput.disabled = true;
  edition.disabled = true;
  status.textContent = 'Loading and checking the game…';
  try {
    let bytes;
    let name;
    let expected;
    if (localFile) {
      if (!/\.gba$/i.test(localFile.name) || localFile.size < 192 || localFile.size > 32 * 1024 * 1024) {
        throw new Error('Choose a .gba ROM, up to 32 MiB.');
      }
      bytes = await localFile.arrayBuffer();
      const hash = await sha256(bytes);
      // A matching downloaded release uses the same save slot as Play.
      try { expected = await release(); } catch (_) { expected = null; }
      const matching = editions?.find(row => row.sha256 === hash) || (expected && hash === expected.sha256 ? expected : null);
      name = matching ? matching.file : 'Local-' + hash + '.gba';
      if (matching && editions) { edition.value = matching.file; updateDownload(); }
    } else {
      expected = await release();
      const response = await fetch(editionUrl(expected));
      if (!response.ok) throw new Error('The game download failed. Please try again.');
      bytes = await response.arrayBuffer();
      if (bytes.byteLength !== expected.bytes || await sha256(bytes) !== expected.sha256) {
        throw new Error('The game download is incomplete or belongs to a different release. Please retry.');
      }
      name = expected.file;
    }
    objectUrl = URL.createObjectURL(new Blob([bytes], { type: 'application/octet-stream' }));
    window.EJS_player = '#game';
    window.EJS_core = 'gba';
    window.EJS_gameUrl = objectUrl;
    window.EJS_gameName = name;
    window.EJS_pathtodata = dataPath;
    window.EJS_DEBUG_XX = true;
    window.EJS_startOnLoaded = true;
    window.EJS_defaultControls = { 0: {
      0: { value: 'z', value2: 'BUTTON_2' },
      8: { value: 'x', value2: 'BUTTON_1' },
      2: { value: 'shift', value2: 'SELECT' },
      3: { value: 'enter', value2: 'START' },
      4: { value: 'up arrow', value2: 'DPAD_UP' },
      5: { value: 'down arrow', value2: 'DPAD_DOWN' },
      6: { value: 'left arrow', value2: 'DPAD_LEFT' },
      7: { value: 'right arrow', value2: 'DPAD_RIGHT' },
      10: { value: 'a', value2: 'LEFT_TOP_SHOULDER' },
      11: { value: 's', value2: 'RIGHT_TOP_SHOULDER' }
    }, 1: {}, 2: {}, 3: {} };
    window.EJS_language = 'en-US';
    window.EJS_onGameStart = () => { status.textContent = 'Game started. Save in the game and export your save from the emulator menu.'; };
    await new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = dataPath + 'loader.js';
      script.onload = resolve;
      script.onerror = () => { script.remove(); reject(new Error('The emulator could not load. Please retry.')); };
      document.body.appendChild(script);
    });
    launched = true;
  } catch (error) {
    status.textContent = error.message;
    if (objectUrl) { URL.revokeObjectURL(objectUrl); objectUrl = undefined; }
    play.disabled = false;
    fileInput.disabled = false;
    edition.disabled = false;
    fileInput.value = '';
  } finally {
    launching = false;
  }
}

play.addEventListener('click', async () => {
  if (!editionError) return launch();
  // Restore the selector first. Never start the default game on a retry.
  play.disabled = true;
  fileInput.disabled = true;
  status.textContent = 'Loading editions…';
  editionError = undefined;
  editionsReady = loadEditions().catch(showCatalogError);
  await editionsReady;
  if (!editionError) {
    play.textContent = 'Play';
    status.textContent = editions ? 'Choose an edition, then press Play.' : '';
  }
  play.disabled = false;
  fileInput.disabled = false;
});
fileInput.addEventListener('change', () => {
  const file = fileInput.files[0];
  if (file) launch(file);
});
window.addEventListener('pagehide', () => { if (objectUrl) URL.revokeObjectURL(objectUrl); });
