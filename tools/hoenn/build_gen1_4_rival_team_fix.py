#!/usr/bin/env python3
"""Repair the native Trainer.partySize and gender fields in the two rival circuits."""

import argparse
import json
from pathlib import Path
import runpy
import struct

from build_gen1_4_good_rod import BASE, apply, bps, sha
from build_gen1_4_rival_reunions import FIRST_TRAINER as REUNION_FIRST, TEAMS
from build_gen1_4_third_rival import FIRST_TRAINER as PORT_FIRST, HERO_TEAMS, TRAINER_BANK, TRAINER_RECORD_SIZE, compose

ROOT = Path(__file__).resolve().parents[2] / 'mods/hoenn'


def manifest(folder):
    return json.loads((ROOT / folder / 'validation.json').read_text())


def checked(data, expected, label):
    if sha(data) != expected:
        raise ValueError(f'Unexpected bytes for {label}')
    return data


def apply_release(source, folder, filename, patch_sha, result_sha):
    patch = checked((ROOT / folder / filename).read_bytes(), patch_sha, filename)
    return checked(apply(patch, source), result_sha, folder)


def prepare(public, edition):
    """Authenticate the already merged patches before composing their disjoint changes."""
    start = manifest('gen1-4-lavender-campaign')[edition]
    checked(public, start['parent_sha256'], 'public #161')
    campaign = apply_release(public, 'gen1-4-lavender-campaign', start['patch'],
                             start['patch_sha256'], start['rom_sha256'])
    gate = manifest('gen1-4-third-rival-gates')['editions'][edition]
    checked(campaign, gate['input_sha256'], '#176 input')
    gated = apply_release(campaign, 'gen1-4-third-rival-gates', gate['patch'],
                          gate['patch_sha256'], gate['output_sha256'])
    reunion = manifest('gen1-4-rival-reunions')['with_gym_gates'][edition]
    checked(gated, reunion['input_sha256'], '#182 input')
    rival_base = apply_release(gated, 'gen1-4-rival-reunions', reunion['patch'],
                          reunion['patch_sha256'], reunion['output_sha256'])

    coast = manifest('atlas-reef-seams')['campaign'][edition]
    coasted = apply_release(public, 'atlas-reef-seams', coast['patch'], coast['patch_sha256'], coast['sha256'])
    ports = manifest('gen1-4-third-rival')['editions'][edition]
    checked(coasted, ports['input_sha256'], '#174 input')
    port_circuit = apply_release(coasted, 'gen1-4-third-rival', ports['patch'],
                               ports['patch_sha256'], ports['output_sha256'])
    repair_four_island = runpy.run_path(str(ROOT / 'gen1-4-four-island/build.py'))['build']
    four = manifest('gen1-4-four-island')[edition]['rivais']
    checked(port_circuit, four['parent_sha256'], '#175 input')
    port_repair = checked(repair_four_island(port_circuit), four['rom_sha256'], '#175 with #174')

    vendor = manifest('gen1-4-dewford-training')[edition]
    ev = apply_release(public, 'gen1-4-dewford-training', f'{edition}.bps',
                       vendor['patch_sha256'], vendor['rom_sha256'])
    rooms = manifest('gen1-4-fiery-victory')[edition]
    coast_with_counter = checked(compose(public, port_repair, ev), rooms['combined_parent_sha256'], '#177 input with EVs')
    chambers = apply_release(public, 'gen1-4-fiery-victory', rooms['patch'],
                             rooms['patch_sha256'], rooms['rom_sha256'])
    iv = manifest('gen1-4-dewford-ivs')['editions'][edition]
    checked(port_repair, iv['parent_sha256'], '#179 input')
    service = apply_release(port_repair, 'gen1-4-dewford-ivs', f'{edition}.bps',
                            iv['patch_sha256'], iv['candidate_sha256'])
    service = checked(compose(coast_with_counter, campaign, service), iv['alternate_inputs']['PR178']['candidate_sha256'],
                      '#179 with #178')
    integrated = compose(campaign, rival_base, compose(coast_with_counter, service, chambers))
    return rival_base, integrated


def repair_teams(source):
    target = bytearray(source)
    for first, heroes in ((PORT_FIRST, HERO_TEAMS), (REUNION_FIRST, TEAMS)):
        team_count = len(heroes[0][1])
        for hero, (_, teams) in enumerate(heroes):
            gender = (hero & 1) << 5
            for stage, team in enumerate(teams):
                trainer = first + hero * team_count + stage
                start = TRAINER_BANK + TRAINER_RECORD_SIZE * trainer
                if source[start + 29:start + 32] != bytes((0, gender, len(team) << 3)):
                    raise ValueError(f'Unexpected old flags for trainer {trainer}')
                party = struct.unpack_from('<I', source, start + 8)[0] - BASE
                lineup = tuple(struct.unpack_from('<H', source, party + 36 * i + 20)[0]
                               for i in range(len(team)))
                if lineup != team:
                    raise ValueError(f'Unexpected team for trainer {trainer}')
                # Byte 29 carries music, gender and battle type. Byte 30
                # carries mugshot color and the three native party-size bits.
                target[start + 29:start + 32] = bytes((gender, len(team) << 3, 0))
    return bytes(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public', type=Path, required=True, help='Directory with both Gen 1–4 public #161 ROMs')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--candidate-roms', type=Path, help='Write just the two fully composed candidates')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.candidate_roms:
        args.candidate_roms.mkdir(parents=True, exist_ok=True)

    results = {}
    for edition in ('Normal', 'Hard'):
        name = f'Pokemon-Journey-Gen1-4-{edition}.gba'
        rival_base, campaign = prepare((args.public / name).read_bytes(), edition)
        results[edition] = {}
        for profile, source in [('rivais', rival_base), ('campanha', campaign)]:
            corrected = repair_teams(source)
            patch = bps(source, corrected)
            if apply(patch, source) != corrected:
                raise ValueError(f'BPS round trip failed for {edition} {profile}')
            filename = f'{edition}-{profile}.bps'
            (args.out / filename).write_bytes(patch)
            results[edition][profile] = dict(input_sha256=sha(source), output_sha256=sha(corrected),
                                             patch=filename, patch_sha256=sha(patch))
            if args.candidate_roms and profile == 'campanha':
                (args.candidate_roms / name).write_bytes(corrected)
    (args.out / 'validation.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
