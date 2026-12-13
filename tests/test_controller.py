import importlib.util
import json
from pathlib import Path
import socket
import sys
import threading
import types
import unittest
from unittest.mock import patch


class Pad:
    def __init__(self):
        self.report = types.SimpleNamespace(wButtons=0)
        self.updates = 0
        self.values = {}

    def update(self):
        self.updates += 1

    def press_button(self, button):
        self.report.wButtons |= button

    def release_button(self, button):
        self.report.wButtons &= ~button

    def reset(self):
        self.report.wButtons = 0
        self.values.clear()

    def left_trigger(self, value):
        self.values['lt'] = value

    def right_trigger(self, value):
        self.values['rt'] = value

    def left_joystick(self, x, y):
        self.values['left'] = (x, y)

    def right_joystick(self, x, y):
        self.values['right'] = (x, y)


names = ['DPAD_UP', 'DPAD_DOWN', 'DPAD_LEFT', 'DPAD_RIGHT', 'START', 'BACK',
         'LEFT_THUMB', 'RIGHT_THUMB', 'LEFT_SHOULDER', 'RIGHT_SHOULDER',
         'GUIDE', 'A', 'B', 'X', 'Y']
buttons = types.SimpleNamespace(**{'XUSB_GAMEPAD_' + name: 1 << i for i, name in enumerate(names)})
sys.modules['vgamepad'] = types.SimpleNamespace(VX360Gamepad=Pad, XUSB_BUTTON=buttons)


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


original = load('original', 'fixtures/xbox_virtual_controller.original.py')
updated = load('updated', '../Teste Gamepad/xbox_virtual_controller.py')


class ControllerTests(unittest.TestCase):
    def bridge(self):
        controller = updated.XboxController()
        controller.bridge_enabled = True
        controller.user32 = object()
        held = set()
        controller._key_down = lambda key: key in held
        return controller, held

    def test_target_aliases_compatible(self):
        targets = set(original.BUTTON_ALIASES) | set(original.DPAD_ALIASES) | set(original.TRIGGER_ALIASES)
        for target in targets | {'bad', '', 'none'}:
            for value in [target, target.upper(), ' ' + target + ' ']:
                self.assertEqual(original.normalize_mapping_target(value), updated.normalize_mapping_target(value))

    def test_all_cli_commands_compatible(self):
        examples = [
            ['serve', '--bridge-on-serve'], ['status'], ['tap', '--target', 'a', '--duration', '.2'],
            ['press', '--button', 'b'], ['release', '--target', 'b'], ['dpad', '--direction', 'up'],
            ['trigger', '--side', 'lt', '--value', '200'], ['axis', '--stick', 'left', '--x', '100', '--y', '-200'],
            ['map', '--from', 'f1', '--to', 'a'], ['unmap', '--from', 'f1'],
            ['bridge', '--enabled', 'false'], ['reset'], ['stop'],
        ]
        for argv in examples:
            old = original.command_from_args(original.build_parser().parse_args(argv))
            new = updated.command_from_args(updated.build_parser().parse_args(argv))
            self.assertEqual(old, new)

    def test_command_results_and_hardware_state_compatible(self):
        old, new = original.XboxController(), updated.XboxController()
        commands = [
            {'cmd': 'status'}, {'cmd': 'press', 'target': 'cross'},
            {'cmd': 'press', 'target': 'up'}, {'cmd': 'release', 'target': 'a'},
            {'cmd': 'dpad', 'direction': 'right'}, {'cmd': 'dpad', 'direction': 'none'},
            {'cmd': 'tap', 'target': 'start', 'duration': .01},
            {'cmd': 'trigger', 'side': 'lt', 'value': 999}, {'cmd': 'release', 'target': 'lt'},
            {'cmd': 'axis', 'stick': 'right', 'x': 99999, 'y': -99999},
            {'cmd': 'map', 'from': 'f1', 'to': 'a'}, {'cmd': 'unmap', 'from': 'f1'},
            {'cmd': 'bridge', 'enabled': False}, {'cmd': 'reset'}, {'cmd': 'status'},
        ]
        for command in commands:
            self.assertEqual(old.handle(command), new.handle(command), command)
            self.assertEqual(old.pad.report.wButtons, new.pad.report.wButtons, command)
            self.assertEqual(old.pad.values, new.pad.values, command)
        self.assertEqual(old.stop(), new.stop())

    def test_idle_and_held_key_do_not_send_repeated_updates(self):
        controller, held = self.bridge()
        for _ in range(1000):
            controller._reconcile_bridge_locked()
        self.assertEqual(controller.pad.updates, 0)
        held.add('j')
        for _ in range(1000):
            controller._reconcile_bridge_locked()
        self.assertEqual(controller.pad.updates, 1)
        held.clear()
        controller._reconcile_bridge_locked()
        self.assertEqual(controller.pad.updates, 2)
        self.assertEqual(controller.pad.report.wButtons, 0)

    def test_second_key_for_same_button_works(self):
        controller, held = self.bridge()
        controller.map_key('f1', 'a')
        held.add('f1')
        controller._reconcile_bridge_locked()
        self.assertEqual(controller.pad.report.wButtons, updated.BUTTONS['a'])
        held.add('j')
        held.remove('f1')
        controller._reconcile_bridge_locked()
        self.assertEqual(controller.pad.updates, 1)

    def test_keyboard_release_preserves_socket_inputs(self):
        controller, held = self.bridge()
        controller.press('a')
        controller.press('up')
        held.update({'j', 'w'})
        controller._reconcile_bridge_locked()
        held.clear()
        controller._reconcile_bridge_locked()
        self.assertEqual(controller.pad.report.wButtons, updated.BUTTONS['a'] | updated.DPAD['up'])
        controller.release('a')
        controller.release('up')
        self.assertEqual(controller.pad.report.wButtons, 0)

    def test_socket_release_and_bridge_disable_preserve_other_source(self):
        controller, held = self.bridge()
        held.update({'j', 'w'})
        controller._reconcile_bridge_locked()
        controller.press('a')
        controller.press('up')
        controller.release('a')
        controller.set_dpad('none')
        self.assertEqual(controller.pad.report.wButtons, updated.BUTTONS['a'] | updated.DPAD['up'])
        controller.press('right')
        controller.set_bridge(False)
        self.assertEqual(controller.pad.report.wButtons, updated.DPAD['right'])

    def test_remap_unmap_and_reset_release_buttons(self):
        controller, held = self.bridge()
        held.add('j')
        controller._reconcile_bridge_locked()
        controller.map_key('j', 'b')
        self.assertEqual(controller.pad.report.wButtons, updated.BUTTONS['b'])
        controller.unmap_key('j')
        self.assertEqual(controller.pad.report.wButtons, 0)
        controller.press('a')
        controller.reset()
        self.assertEqual(controller.pad.report.wButtons, 0)

    def test_invalid_commands_and_tap_limits(self):
        controller = updated.XboxController()
        for command in [{'cmd': 'unknown'}, {'cmd': 'press', 'target': 'bad'}, {'cmd': 'press', 'target': 'lt'}]:
            with self.assertRaises(ValueError):
                controller.handle(command)
        with patch.object(updated.time, 'sleep') as sleep:
            self.assertEqual(controller.tap('a', 999)['duration'], 10)
            sleep.assert_called_with(10)
            self.assertEqual(controller.tap('a', -1)['duration'], .01)
        self.assertEqual(controller.pad.report.wButtons, 0)

    def test_socket_round_trip_and_error_response(self):
        controller = updated.XboxController()
        server = updated.ControllerServer(controller, '127.0.0.1', 0)
        port = server.sock.getsockname()[1]
        thread = threading.Thread(target=server.serve, daemon=True)
        thread.start()
        try:
            result = updated.send_command('127.0.0.1', port, {'cmd': 'press', 'target': 'a'})
            self.assertTrue(result['ok'])
            self.assertEqual(controller.pad.report.wButtons, updated.BUTTONS['a'])
            self.assertFalse(updated.send_command('127.0.0.1', port, {'cmd': 'invalid'})['ok'])
            self.assertTrue(updated.send_command('127.0.0.1', port, {'cmd': 'stop'})['ok'])
        finally:
            controller.stop()
            thread.join(2)
            self.assertFalse(thread.is_alive())


if __name__ == '__main__':
    unittest.main(verbosity=2)
