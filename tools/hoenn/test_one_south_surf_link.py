"""Validate the recorded One Island crossing and return."""
import copy
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


BEACH = 'OneIsland_TreasureBeach_Frlg'
SEA = 'JourneyKantoSeviiTransit'
NEW = 'JourneyOneSouthPassage'


class OneSouthNativeReport(unittest.TestCase):
    """Test orchestration checks; pixel/cold verifiers retain their own suites."""
    def setUp(self):
        import validate_one_south_surf_link as native
        self.native = native
        self.folder = tempfile.TemporaryDirectory(prefix='one-south-proof-', dir='/tmp')
        self.addCleanup(self.folder.cleanup)
        self.directory = Path(self.folder.name)
        for name in ('verify_pixels', 'verify_native_avatar_pixels', 'verify_cold'):
            mock = patch.object(native, name, return_value=True)
            mock.start()
            self.addCleanup(mock.stop)
        mock = patch.object(native, 'verify_captures', side_effect=lambda rows, directory: {r['file']: object() for r in rows})
        mock.start()
        self.addCleanup(mock.stop)

    def report(self):
        native = self.native
        captures = []
        def capture(name):
            item = dict(file=name+'.png', sha256='c'*64)
            captures.append(item)
            return item
        def player(point):
            surfing = point[0]+':'+','.join(map(str, point[1:])) not in native.DRY_GOALS
            return dict(map=point[0], tile=point[1:], surfing=surfing,
                        elevation=1 if surfing else 3, active_surf_blobs=int(surfing),
                        sprite_visible=True, object_visible=True)
        arrivals = [dict(goal=point, player=player(point), avatar_pixels={}, capture=capture(f'route-{i:02d}'))
                    for i, point in enumerate(native.GOALS)]
        transitions = [dict(source=[BEACH, 4, 47], destination=[NEW, 4, 0]),
                       dict(source=[NEW, 4, 31], destination=[SEA, 66, 0]),
                       dict(source=[SEA, 66, 0], destination=[NEW, 4, 31]),
                       dict(source=[NEW, 4, 0], destination=[BEACH, 4, 47])]
        # Adjacent synthetic controller observations exercise this report's
        # trajectory contract, independently of emulator and pixel fixtures.
        path = [native.START.copy()]
        def segment(goal):
            while path[-1][1:] != goal[1:]:
                point = path[-1].copy()
                axis = 1 if point[1] != goal[1] else 2
                point[axis] += 1 if goal[axis] > point[axis] else -1
                path.append(point)
        crossings = iter(transitions)
        for goal in native.GOALS:
            if path[-1][0] != goal[0]:
                crossing = next(crossings)
                segment(crossing['source'])
                path.append(crossing['destination'].copy())
            segment(goal)
        gps = []
        for i, point in enumerate(path):
            item = dict(map=point[0], tile=point[1:], marker=[135, 53],
                        seam=i > 0 and path[i-1][0] != point[0])
            if i:
                item['delta'] = 0
            gps.append(item)
        bumps = []
        for x, key in ((0, 32), (7, 16)):
            before = player([NEW, 1 if x == 0 else 6, 16])
            bumps.append(dict(reef_cell=[x, 16], direction_key=key, before=before, after=copy.deepcopy(before),
                              observation_player=player([NEW, 2 if x == 0 else 5, 16]), collision=1,
                              held_input_frames=120, native_directional_input_blocked=True,
                              pixels={}, capture=capture('reef-'+str(x))))
        view_cells = {
            'west-cliff': ([BEACH, 4, 39], 4), 'east-cliff': ([BEACH, 35, 39], 4),
            'top-from-beach': ([BEACH, 4, 45], 3), 'top-from-passage': ([NEW, 4, 2], 3),
            'bottom-from-passage': ([NEW, 4, 29], 3), 'bottom-from-sea': ([SEA, 66, 2], 4)}
        views = [dict(label=label, player=player(point), pixels=dict(map=point[0], cells=[{} for _ in range(count)]),
                      capture=capture(label)) for label, (point, count) in view_cells.items()]
        hashes = [format(index, '064x') for index in range(8)]
        animation = dict(phases_observed=list(range(8)), source_frames_sha256=hashes,
                         samples=[dict(matches=[i % 8], vram_sha256=hashes[i % 8],
                                       capture=capture('water-'+str(i))) for i in range(16)])
        saves = []
        for i, point in enumerate(([NEW, 4, 16], [BEACH, 20, 6])):
            battery = self.directory/('save-'+str(i)+'.sav')
            battery.write_bytes(bytes(131072))
            folder = self.directory/('cold-'+str(i))
            folder.mkdir(exist_ok=True)
            component = folder/'cold-boot.json'
            component.write_text('{}\n')
            saves.append(dict(file=battery.name, bytes=131072, sha256=hashlib.sha256(battery.read_bytes()).hexdigest(),
                              player=player(point), map_id=[50, 67 if i == 0 else 2], saved_with_controllers=True,
                              save_menu_callbacks=['SaveReturnSuccessCallback'], cold_continue={},
                              cold_directory=folder.name, cold_report_sha256=hashlib.sha256(component.read_bytes()).hexdigest(),
                              capture=capture('saved-'+str(i))))
        return dict(kind='one-south-surf-link-native', passed=True, rom_sha256='a'*64, elf_sha256='b'*64,
                    native_validation_performed=True, full_campaign_playthrough=False,
                    initial_party_progress_encounter_suppression_and_placement_are_fixtures=True,
                    after_placement_movement_controllers_only=True, gameplay_scripts_not_injected_after_placement=True,
                    native_hardware_bg_oam_vram_palette_and_scanout_checked=True, old_source_and_rom_unchanged=True,
                    source_overlay_inputs_checked=14, source_overlay_marker_sha256='e'*64,
                    fixtures=[dict(map=native.START[0], tile=native.START[1:], surfing=True)], goals=native.GOALS,
                    arrivals=arrivals, transitions=transitions, walked_tiles=len(path)-1, gps_samples=gps,
                    maximum_gps_step=0, maximum_seam_delta=0, surf_prompts=[[BEACH, 24, 21], [BEACH, 20, 6]],
                    boundary_bumps=bumps, terrain_views=views, water_animation=animation,
                    inputs=[dict(frames=1, key=key) for key in (0, 1, 8, 16, 32, 64, 128)],
                    queries=[dict(function='JourneyWorldMapPosition')], saves=saves, captures=captures,
                    components=[dict(file=row['cold_directory']+'/cold-boot.json', sha256=row['cold_report_sha256']) for row in saves],
                    battery_saves=[{key: row[key] for key in ('file', 'bytes', 'sha256')} for row in saves])

    def verify(self, report):
        return self.native.verify_report(report, self.directory, 'a'*64)

    def rejects(self, change):
        report = self.report()
        change(report)
        with self.assertRaises((AssertionError, KeyError)):
            self.verify(report)

    def test_complete_orchestration_contract_passes_with_delegated_pixel_checks(self):
        self.assertTrue(self.verify(self.report()))

    def test_walk_count_and_ordered_trajectory_are_bound_to_the_actual_route(self):
        self.rejects(lambda report: report.update(walked_tiles=report['walked_tiles']+1))
        self.rejects(lambda report: report['gps_samples'].__delitem__(8))

    def test_cold_verifier_receives_each_real_battery_path(self):
        report = self.report()
        self.verify(report)
        self.assertEqual([call.args[2] for call in self.native.verify_cold.call_args_list],
                         [self.directory/row['file'] for row in report['saves']])

    def test_stale_hashes_missing_fixture_and_uncontrolled_claims_are_rejected(self):
        for key, value in (('rom_sha256', 'd'*64), ('elf_sha256', 'z'*64), ('passed', False),
                           ('after_placement_movement_controllers_only', False), ('fixtures', [])):
            with self.subTest(key=key):
                self.rejects(lambda report, key=key, value=value: report.update({key: value}))

    def test_wrong_physical_crossing_and_gps_seam_or_teleport_are_rejected(self):
        self.rejects(lambda report: report['transitions'][1]['destination'].__setitem__(1, 65))
        self.rejects(lambda report: report['gps_samples'][1].update(tile=[12, 43]))
        self.rejects(lambda report: report['gps_samples'][1].update(seam=True))
        self.rejects(lambda report: report['gps_samples'][1].update(delta=3, marker=[138, 53]))

    def test_missing_horizontal_turn_arrival_and_wrong_surf_state_are_rejected(self):
        self.rejects(lambda report: report['arrivals'].pop(12))
        self.rejects(lambda report: report['arrivals'][12]['player'].update(tile=[60, 6]))
        self.rejects(lambda report: report['arrivals'][22]['player'].update(surfing=True))

    def test_distant_reef_bump_and_wrong_terrain_camera_are_rejected(self):
        def distant(report):
            report['boundary_bumps'][0]['before']['tile'] = [2, 16]
            report['boundary_bumps'][0]['after']['tile'] = [2, 16]
        self.rejects(distant)
        self.rejects(lambda report: report['boundary_bumps'][1]['observation_player'].update(tile=[6, 16]))
        self.rejects(lambda report: report['terrain_views'][0]['player'].update(tile=[4, 45]))
        self.rejects(lambda report: report['terrain_views'][-1]['pixels']['cells'].pop())

    def test_missing_animation_phase_injected_gameplay_and_unsaved_battery_are_rejected(self):
        self.rejects(lambda report: report['water_animation'].update(phases_observed=list(range(7))))
        self.rejects(lambda report: report['queries'].append(dict(function='SetPlayerAvatarTransitionFlags')))
        self.rejects(lambda report: report['saves'][1].update(saved_with_controllers=False))
        self.rejects(lambda report: report['saves'][0].update(sha256='d'*64))


if __name__ == '__main__':
    unittest.main()
