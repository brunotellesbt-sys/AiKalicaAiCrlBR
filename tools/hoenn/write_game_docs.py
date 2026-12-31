"""Generate encounter/item indices and the DOCX from actual native gym exports."""
import argparse,json,re,struct,subprocess,tempfile
from pathlib import Path
from collections import Counter
from docx import Document
from audit_battle_database import compiled
ROOT=Path(__file__).resolve().parents[2]
NATURES=['Hardy','Lonely','Brave','Adamant','Naughty','Bold','Docile','Relaxed','Impish','Lax','Timid','Hasty','Serious','Jolly','Naive','Modest','Mild','Quiet','Bashful','Rash','Calm','Gentle','Sassy','Careful','Quirky']


def label(name,prefix='SPECIES_'):
    if name == 'ITEM_KINGS_ROCK':
        return 'King’s Rock'
    return name.removeprefix(prefix).replace('_',' ').title().replace(' Of ', ' of ')


def special_encounter_index(source):
    source=Path(source)
    special=json.loads((source/'.journey-sanctuaries').read_text())
    captures=special['captures']+json.loads((source/'.journey-paradox-caves').read_text())['paradox_captures']
    body='# Lendários, míticos e Paradoxos\n\nAs capturas novas exigem as 16 insígnias, antes de qualquer Liga. Dialga, Palkia e Giratina exigem também concluir a missão Galactic no navio. A luta de Giratina nessa missão é obrigatória e não permite captura; a captura opcional ocorre posteriormente na caverna. Nas edições até a geração 4, espécies com número nacional acima de 493 ficam indisponíveis.\n\n'
    sites={x['map']:x for x in special['sites']}
    names={}
    marker=source/'.journey-dewford-competitive-shop'
    grouped=json.loads(marker.read_text()).get('legendary_caves') if marker.exists() else None
    if grouped:
        placements={p['national_dex']:p for p in grouped['placements']}
        for c in captures:
            if c['national_dex'] in placements:c['map']=placements[c['national_dex']]['map']
        names={g['map']:g['name'] for g in grouped['groups']}
        body+='[Distribuição atual em 48 câmaras por famílias e grupos relacionados](cavernas-lendarias.md).\n\n'
    body+='| Pokémon | Número nacional | Caverna | Acesso/ilha de origem |\n|---|---|---|---|\n'
    for c in sorted(captures,key=lambda c:c['national_dex']):
        site=sites.get(c['map'],{})
        if c['map'] in names and not site:
            m=json.loads((source/f'data/maps/{c["map"]}/map.json').read_text())
            site=dict(surface=m['warp_events'][0]['dest_map'].removeprefix('MAP_'),access='acesso existente')
        body+='| '+label(c['species'])+' | '+str(c['national_dex'])+' | '+names.get(c['map'],c['map'])+' | '+str(site.get('surface',c.get('parent','')))+'; '+str(site.get('access',''))+' |\n'
    if grouped:body+='\nA localização atual das capturas especiais também consta na AREA da Pokédex.\n'
    body+='\nOs encontros originais ligados à história são preservados. Este índice enumera os novos santuários; não substitui as localizações originais mostradas pela AREA da Pokédex.\n'
    return body


def generate(source,output,reports):
    source=Path(source);output=Path(output);reports=Path(reports);output.mkdir(parents=True,exist_ok=True)
    catalog=json.loads((ROOT/'tools/hoenn/catalog_metadata.json').read_text())['species']
    ecology=json.loads((source/'.journey-reproducible-water').read_text())['ecology']
    gen4=json.loads((source/'.journey-final-ecology').read_text())['generation4']
    events=None
    if (source/'.journey-special-encounter-workshop').exists():
        events=json.loads((source/'.journey-special-encounter-workshop').read_text())
        event_roots={f['root'] for f in events['event_families']}
        for location in ecology['locations_data']+gen4['locations']:
            location['families']=[f for f in location['families'] if f['root'] not in event_roots]
    species={int(k):label(v['name']) for k,v in catalog.items()}
    database=compiled(source)
    with tempfile.TemporaryDirectory(dir='/tmp') as temporary:
        p=Path(temporary);(p/'probe.c').write_text('#include "global.h"\n#include "pokemon.h"\n#include <stddef.h>\nconst u32 probe[]={offsetof(struct SpeciesInfo,abilities),sizeof(enum Ability)};\n')
        subprocess.run([str(ROOT/'.local/arm-gcc/usr/bin/arm-none-eabi-gcc'),'-S','-iquote',str(source/'include'),'-mabi=apcs-gnu',str(p/'probe.c'),'-o',str(p/'probe.s')],check=True)
        ability_offset,ability_bytes=map(int,re.findall(r'\.word\s+(\d+)',(p/'probe.s').read_text()))
    ability_names={int(v):label(n,'ABILITY_') for n,v in re.findall(r'\b(ABILITY_\w+)\s*=\s*(\d+)',(source/'include/constants/abilities.h').read_text())}
    rom=(source/'pokeemerald.gba').read_bytes();info=database['compiled_layout']['symbols']['gSpeciesInfo'];stride=database['compiled_layout']['abi'][0]
    def ability_name(mon):
        offset=info+mon['species']*stride+ability_offset+mon['ability_slot']*ability_bytes
        value=int.from_bytes(rom[offset:offset+ability_bytes],'little')
        return ability_names.get(value,str(value))+(' (Hidden)' if mon['ability_slot']==2 else '')
    items={int(v):label(n,'ITEM_') for n,v in re.findall(r'\b(ITEM_\w+)\s*=\s*(\d+)',(source/'include/constants/items.h').read_text())}
    moves={i:label(v['name'] or 'MOVE_'+str(i),'MOVE_') for i,v in database['moves'].items()}
    for cap,locations in [(9,ecology['locations_data']),(4,gen4['locations'])]:
        body=f'# Encontros por local — gerações 1–{cap}\n\n'
        body+='Cada família possui um local reservado. Os estágios encontrados acompanham a média das insígnias de Kanto e Hoenn: 0–2, básicos; 3–5, básicos e intermediários; 6–8, intermediários e finais. O nível fica entre a média da equipe menos 5 e mais 2, limitado a 1–100.\n\n'
        body+='Os membros de uma família listados abaixo não aparecem todos ao mesmo tempo. Formas, estágios e filtros aquáticos determinam quais podem aparecer naquele encontro. Lendários, míticos e Paradoxos estão no índice separado.\n\n'
        if events:body+='Rotom, Spiritomb, Unown, Gimmighoul, Castform, Porygon e as famílias fósseis saíram dos encontros aleatórios. Consulte [encontros especiais e mudanças de forma](encontros-especiais-e-formas.md).\n\n'
        for location in locations:
            body+='## '+label(location['section'],'MAPSEC_')+'\n\n'
            body+='Mapas: '+', '.join(label(m,'MAP_') for m in location['maps'])+'.\n\n'
            body+='| Família | Membros elegíveis | Raridade da família |\n|---|---|---|\n'
            for family in location['families']:
                body+='| '+label(family['name'])+' | '+', '.join(label(s['name']) for s in family['species'])+' | '+str(family['rarity'])+' |\n'
            body+='\n'
        (output/f'encontros-gen1-{cap}.md').write_text(body.rstrip()+'\n')
    (output/'lendarios-miticos-paradoxos.md').write_text(special_encounter_index(source))
    supplies=json.loads((source/'.journey-evolution-supplies').read_text())
    body='# Itens de evolução e Mega Stones\n\nO fornecedor de cada Centro Pokémon abaixo vende as pedras obtidas em suas expedições. Mega Stones custam 25.000; itens de evolução mantêm o preço original, ou 6.000 quando originalmente não tinham preço de venda. A Mega Ring é entregue ao visitar um fornecedor depois de duas insígnias somadas entre as regiões.\n\n'
    body+='As evoluções por pedra do jogador continuam normais. Troca foi substituída por nível 36; troca com item, por nível 30 segurando o item. Os níveis mínimos 30/35/40 por força da evolução são uma regra adicional dos treinadores, não do jogador.\n\n'
    body+='Na Gen 1–4, [Eevee evolui por oito pedras](design/familias-385/README.md). Use **Dawn Stone** para Espeon, **Dusk Stone** para Umbreon e **Shiny Stone** para Sylveon em qualquer horário. Leafeon e Glaceon usam **Leaf Stone** e **Ice Stone**. Para Milotic, equipe **Prism Scale** em Feebas antes de subir para o nível 30 ou superior. Consulte o [guia de compras e evoluções por pedra](design/locais-385/README.md).\n\n'
    body+='Na Gen 1–4, consulte a [tabela de evoluções especiais](design/evolucoes-385/README.md) para ver qual item equipar, onde comprá-lo e como obter Shedinja e Mantine.\n\n'
    body+='| Local | Estoque |\n|---|---|\n'
    for shop in supplies['shops']:body+='| '+shop['map']+' | '+', '.join(label(n,'ITEM_') for n in shop['items'])+' |\n'
    body+='\n## Mega: espécie e pedra\n\n| Mega | Pedra |\n|---|---|\n'
    for row in supplies['mega_species_items']:body+='| '+label(row['species'])+' | '+label(row['item'],'ITEM_')+' |\n'
    body+='\nRayquaza usa Dragon Ascent, sem pedra. Nos laboratórios de Oak e Birch, os tutores pedem confirmação antes de ensinar esse golpe, que pode substituir o quarto quando não há espaço. Na Gen 1–4, [as evoluções seguem requisitos fixos](design/mordida/README.md). A preferência regional de partidas antigas não altera o resultado. O seletor regional permanece apenas na Gen 1–9.\n\nNa Gen 1–4, a missão Galactic entrega Adamant Orb para Dialga, Lustrous Orb para Palkia e Griseous Orb para Giratina. A Gen 1–9 mantém Adamant Crystal, Lustrous Globe e Griseous Core.\n\n## Alternativas por nível\n\n'
    for row in supplies['converted_evolutions']:body+='- '+label(row['target'])+': nível '+str(row['level'])+'.\n'
    body+='- Gholdengo: nível 36, sem a coleta de 999 moedas.\n- Urshifu Rapid Strike: nível 36 segurando Mystic Water; Single Strike: nível 36 sem esse item. Os scrolls também permanecem disponíveis.\n'
    (output/'itens-e-evolucoes.md').write_text(body)
    doc=Document();doc.add_heading('Pokémon Journey — equipes dos ginásios',0)
    doc.add_paragraph('Equipes extraídas diretamente das quatro ROMs, usando o gerador nativo de adversários. A ordem significa a posição do ginásio dentro da própria região, independentemente da outra região. As amostras cobrem as duas possibilidades de tamanho nos quatro primeiros ginásios e a equipe completa a partir do quinto.')
    doc.add_paragraph('1º: 2 adversários para 1–2 Pokémon do jogador, ou 3 para 3–6. 2º: 3 para 1–3, ou 4 para 4–6. 3º: 4 para 1–4, ou 5 para 5–6. 4º: 5 para 1–5, ou 6 para 6. 5º–8º: 6. Tate e Liza continuam em dupla; é necessário ter dois Pokémon aptos para uma batalha dupla.')
    doc.add_paragraph('Esta extração usa média 30 na equipe do jogador. O principal tem nível 35; os demais variam entre 29 e 35. A ordem regional define a quantidade, não fixa o nível. Em outra média, o jogo recalcula níveis, formas legais e golpes. Nature, EVs, IVs e golpes desta tabela são uma amostra efetiva da ROM.')
    doc.add_paragraph('EVs na ordem HP/Atk/Def/SpA/SpD/Spe; orçamento 510. Hard: IVs 31. Normal: IVs aleatórios; os valores extraídos são amostras, não IVs fixos do líder. Golpes de TM, tutor e breeding são permitidos cedo; level-up respeita o nível. Evoluções de treinadores respeitam a cadeia e os mínimos por item.')
    for name in ['Gen1-4-Normal','Gen1-4-Hard','Gen1-9-Normal','Gen1-9-Hard']:
        report=json.loads((reports/name/'gym-teams.json').read_text())
        doc.add_heading(name,1);doc.add_paragraph('SHA-256: '+report['rom_sha256'])
        grouped={}
        for row in report['checks']:grouped.setdefault(row['leader'],[]).append(row)
        for leader,rows in grouped.items():
            doc.add_heading(label(leader,'TRAINER_'),2)
            for row in rows:
                rank=row['rank'];count=len(row['mons'])
                doc.add_heading(f'{rank}º ginásio — equipe de {count}',3)
                table=doc.add_table(rows=1,cols=6);table.style='Light Shading Accent 1'
                for cell,text in zip(table.rows[0].cells,['Pokémon / Lv','Golpes','Nature','Item','EVs','Habilidade']):cell.text=text
                for mon in row['mons']:
                    cells=table.add_row().cells
                    values=[species[mon['species']]+' / '+str(mon['level']),', '.join(moves.get(m,'—') for m in mon['moves'] if m),NATURES[mon['nature']],items.get(mon['item'],'—'),'/'.join(map(str,mon['evs'])),ability_name(mon)]
                    for cell,text in zip(cells,values):cell.text=text
    doc.save(output/'equipes-ginasios-quatro-versoes.docx')
    (output/'gym-teams-native.json').write_text(json.dumps({name:json.loads((reports/name/'gym-teams.json').read_text()) for name in ['Gen1-4-Normal','Gen1-4-Hard','Gen1-9-Normal','Gen1-9-Hard']},indent=2)+'\n')
    print('Documentation and native gym DOCX generated:',output)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--output',required=True);p.add_argument('--reports',required=True)
    a=p.parse_args();generate(a.source,a.output,a.reports)
