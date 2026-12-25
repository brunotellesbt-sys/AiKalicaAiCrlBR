/* Boot each actual release in bundled mGBA and verify edition/save identity. */
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const ROOT = path.resolve(__dirname, '../..');
const gamesDir = process.env.PLAYABLE_GAMES_DIR;
const manifest = JSON.parse(fs.readFileSync(gamesDir ? path.join(gamesDir, 'versions.json') : path.join(ROOT, 'mods/hoenn/versions/versions.json')));
const releases = [...manifest.variants];
const includesTestEdition = ['atlas-surf-layout','atlas-route-pruning','pwt-complete-rosters','sootopolis-rescue','titan-story','crossover-badges','pwt-arena-positions','phione-frontier','atlas-approved-routes','gen1-4-atlas-campaign','extra-gyms','dewford-coast-safety','generated-area-review','coast-scenery-review','sevii-route-boundaries','game-continuity-review','arrival-coast-review','coastal-ecology','generated-world-audit','badge-story','coastal-closures','sevii-integrated-piers'].includes(manifest.validation_scope);
if (includesTestEdition) releases.push(JSON.parse(fs.readFileSync(gamesDir ? path.join(gamesDir, 'review.json') : path.join(ROOT,'roms/rom-de-teste/review.json'))));
const OUT = process.env.BROWSER_VALIDATION_OUTPUT || path.join(ROOT, 'mods/hoenn/versions-validation/browser');
const url = process.env.PLAYABLE_SITE_URL || 'http://127.0.0.1:8770/';

async function checkCatalogRecovery(browser) {
  const page = await browser.newPage();
  let lists = 0, reviews = 0, launches = 0;
  let unlock;
  const pending = new Promise(resolve => { unlock = resolve; });
  const json = (route, data) => route.fulfill({contentType: 'application/json', body: JSON.stringify(data)});
  try {
    // Inject failures only on this page. The real five boots below use the server.
    await page.route('**/games/versions.json', async route => {
      if (++lists === 1) {
        await pending;
        return route.abort('failed');
      }
      return json(route, manifest);
    });
    if (includesTestEdition) {
      await page.route('**/games/review.json', route => {
        if (++reviews < 3) return route.fulfill({status: 503});
        return json(route, releases.at(-1));
      });
    }
    await page.route('**/games/*.gba*', route => { launches++; return route.abort(); });
    await page.goto(url, {waitUntil:'domcontentloaded'});
    const download = page.locator('#download-rom');
    if (await download.isVisible() || await download.getAttribute('href') !== null) {
      throw new Error('A download was offered before the catalog loaded');
    }
    unlock();
    if (includesTestEdition) {
      await page.getByRole('button', {name: 'Retry editions'}).waitFor();
      if (lists !== 2 || reviews !== 2 || await page.locator('#edition-label').isVisible() ||
          await page.locator('#download-rom').isVisible()) throw new Error('Partial catalog became available');
      await page.locator('#play').click();
    }
    await page.locator('#edition-label').waitFor({state: 'visible'});
    if (lists !== (includesTestEdition ? 3 : 2) || reviews !== (includesTestEdition ? 3 : 0) ||
        launches || await page.evaluate(() => !!window.EJS_emulator)) throw new Error('Incorrect catalog retry');
    const game = releases.find(r => r.max_national === 493);
    await page.locator('#edition').selectOption(game.file);
    const link = page.locator('#download-rom');
    if (!await link.isVisible() || await link.getAttribute('href') !== 'games/' + game.file + '?sha256=' + game.sha256 ||
        !await page.getByRole('button', {name: 'Play', exact: true}).isEnabled()) {
      throw new Error('Cannot select a Gen 1–4 edition after recovery');
    }
  } finally { unlock(); await page.close(); }
}

(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH || (fs.existsSync('/usr/bin/chromium') ? '/usr/bin/chromium' : undefined),headless:true,
    args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  fs.mkdirSync(OUT,{recursive:true});
  try {
    const assets = await browser.newContext();
    const playerSources = {};
    let servedAtlas;
    try {
      for (const name of ['index.html','player.js','style.css']) {
        const response = await assets.request.get(new URL(name,url).href);
        if (!response.ok()) throw new Error('Published player asset unavailable: '+name);
        const hash = crypto.createHash('sha256').update(await response.body()).digest('hex');
        const expected = crypto.createHash('sha256').update(fs.readFileSync(path.join(ROOT,'web',name))).digest('hex');
        if (hash !== expected) throw new Error('Published player asset is stale: '+name);
        playerSources[name] = hash;
      }
      if (manifest.atlas) {
        const response = await assets.request.get(new URL(manifest.atlas.file, url).href);
        if (!response.ok()) throw new Error('Current atlas unavailable');
        const hash = crypto.createHash('sha256').update(await response.body()).digest('hex');
        if (hash !== manifest.atlas.sha256) throw new Error('Current atlas is stale');
        servedAtlas = {file: manifest.atlas.file, sha256: hash};
      }
    } finally { await assets.close(); }
    if (servedAtlas) {
      const map = await browser.newPage();
      await map.goto(new URL('world-map.html', url).href);
      await map.waitForURL(new URL(servedAtlas.file, url).href);
      await map.close();
    }
    await checkCatalogRecovery(browser);
    const missing = await browser.newPage();
    try {
      await missing.route('**/games/versions.json', route => route.fulfill({status: 404}));
      await missing.route('**/games/release.json', route => route.fulfill({
        json: {...releases[0], edition_catalog: 'versions.json'}
      }));
      await missing.goto(url);
      await missing.getByRole('button', {name: 'Retry editions'}).waitFor();
      if (await missing.locator('#download-rom').isVisible()) throw new Error('Exposed a fallback ROM');
      // A standalone release without an edition catalog still works.
      await missing.route('**/games/release.json', route => route.fulfill({json: releases[0]}));
      await missing.locator('#play').click();
      const link = missing.locator('#download-rom');
      await link.waitFor({state: 'visible'});
      if (await link.getAttribute('href') !== 'games/' + releases[0].file + '?sha256=' + releases[0].sha256) {
        throw new Error('Incorrect standalone release');
      }
    } finally { await missing.close(); }
    const invalid = await browser.newPage();
    await invalid.route('**/games/versions.json',route=>route.fulfill({contentType:'application/json',body:JSON.stringify({...manifest,validated:false})}));
    await invalid.goto(url);await invalid.locator('#play').click();
    await invalid.waitForFunction(()=>document.querySelector('#status').textContent.includes('unavailable'));
    if(await invalid.evaluate(()=>!!window.EJS_emulator))throw new Error('Unvalidated manifest booted');
    if(await invalid.locator('#play').isDisabled())throw new Error('Manifest rejection prevented retry');
    await invalid.close();
    if (includesTestEdition) {
      const stale = await browser.newPage();
      await stale.route('**/games/review.json', route=>route.fulfill({contentType:'application/json',body:JSON.stringify({...releases.at(-1),base_normal_sha256:'0'.repeat(64)})}));
      await stale.goto(url);await stale.locator('#play').click();
      await stale.waitForFunction(()=>document.querySelector('#status').textContent.includes('does not match'));
      if(await stale.evaluate(()=>!!window.EJS_emulator))throw new Error('Stale test edition booted');
      await stale.close();
    }
    const incomplete = await browser.newPage();
    await incomplete.route('**/games/*.gba?*',route=>route.fulfill({body:Buffer.alloc(192)}));
    await incomplete.goto(url);await incomplete.locator('#play').click();
    await incomplete.waitForFunction(()=>document.querySelector('#status').textContent.includes('incomplete'));
    if(await incomplete.evaluate(()=>!!window.EJS_emulator))throw new Error('Corrupt ROM booted');
    await incomplete.close();
    const checks=[];
    for(const row of releases){
      const page=await browser.newPage({viewport:{width:row.max_national===493?1280:390,height:844}});
      await page.goto(url);
      try {
        await page.locator('#edition-label').waitFor({state:'visible'});
      } catch (error) {
        const status = await page.locator('#status').textContent({timeout: 1000}).catch(() => '');
        throw new Error('Edition selector missing for ' + row.file + ' (' + (status || 'no player status') + ')', {cause: error});
      }
      await page.locator('#edition').selectOption(row.file);
      const download = await page.locator('#download-rom').getAttribute('href');
      if(download !== 'games/' + row.file + '?sha256=' + row.sha256)throw new Error('Wrong edition download');
      const version = page.locator('#rom-version');
      if (!await version.isVisible() || await version.textContent() !== 'SHA-256 ' + row.sha256.slice(0,8) + '…' ||
          await version.getAttribute('title') !== row.sha256) throw new Error('Wrong displayed ROM version');
      let downloadHash;
      if (row.max_national === 493 && manifest.validation_scope === 'gen1-4-atlas-campaign') {
        const event = page.waitForEvent('download');
        await page.locator('#download-rom').click();
        const file = await event;
        const downloadedFile = await file.path();
        if (!downloadedFile || file.suggestedFilename() !== row.file) throw new Error('Incorrect download filename');
        const data = fs.readFileSync(downloadedFile);
        downloadHash = crypto.createHash('sha256').update(data).digest('hex');
        if (downloadHash !== row.sha256 || data.length !== row.bytes) throw new Error('Download bytes differ from manifest');
        await file.delete();
      }
      const chart = row.atlas || manifest.atlas;
      if (chart) {
        const link = page.locator('#current-atlas');
        if (!await link.isVisible() || await link.getAttribute('href') !== chart.file + '?sha256=' + chart.sha256) {
          throw new Error('Current atlas not linked from the player');
        }
        if (row.atlas) {
          const response = await page.request.get(new URL(await link.getAttribute('href'), url).href);
          if (!response.ok() || crypto.createHash('sha256').update(await response.body()).digest('hex') !== chart.sha256) {
            throw new Error('Wrong edition map for ' + row.file);
          }
        }
      }
      // Hash the real server response and pass those same bytes to the player.
      // A 32 MiB ROM exceeds Chromium's response-inspection cache.
      let bytes;
      await page.route('**/games/' + row.file + '?*', async route => {
        const response = await route.fetch();
        bytes = await response.body();
        await route.fulfill({response, body:bytes});
      });
      const downloaded = page.waitForResponse(response => new URL(response.url()).pathname.endsWith('/games/' + row.file) && response.ok());
      await page.locator('#play').click();
      await downloaded;
      const observedHash = crypto.createHash('sha256').update(bytes).digest('hex');
      if (bytes.length !== row.bytes || observedHash !== row.sha256) throw new Error('Served ROM does not match the current edition');
      await page.waitForFunction(()=>window.EJS_emulator?.gameManager?.functions?.getFrameNum()>360,null,{timeout:120000});
      const actual=await page.evaluate(()=>({name:EJS_gameName,frames:EJS_emulator.gameManager.functions.getFrameNum(),
        state:EJS_emulator.gameManager.getState().length,controls:EJS_defaultControls[0]}));
      if(actual.name!==row.file||actual.state<1000)throw new Error('Wrong edition/save identity or native state unavailable');
      if(!await page.locator('#game canvas').count())throw new Error('Missing native renderer');
      if(!await page.locator('#edition').isDisabled())throw new Error('Edition changed during running game');
      await page.screenshot({path:path.join(OUT,row.file+'.png'),fullPage:true});
      checks.push({file:row.file,rom_sha256:observedHash,download_sha256:downloadHash,atlas:row.atlas,downloaded_bytes:bytes.length,actual_game_name:actual.name,native_frames:actual.frames,
        exported_native_state_bytes:actual.state,distinct_save_identity:true});
      console.log('Bundled mGBA boot passed:',row.file);
      await page.close();
    }
    if(new Set(checks.map(c=>c.actual_game_name)).size!==releases.length)throw new Error('Save identities collide');
    fs.writeFileSync(path.join(OUT,'browser-versions.json'),JSON.stringify({passed:true,checks,
      edition_catalog_recovered:true,invalid_manifest_rejected:true,incomplete_rom_rejected:true,bundled_mgba:true,
      stale_test_edition_rejected:includesTestEdition,
      served_atlas:servedAtlas,
      player_sources_sha256:playerSources,
      desktop_and_mobile_viewports:true,full_campaign_playthrough:false},null,2)+'\n');
  }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exit(1);});
