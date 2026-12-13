from __future__ import annotations

import argparse
import ctypes
import json
import socket
import sys
import threading
import time
from typing import Any

import vgamepad as vg


BUTTONS = {
    "a": vg.XUSB_BUTTON.XUSB_GAMEPAD_A,
    "b": vg.XUSB_BUTTON.XUSB_GAMEPAD_B,
    "x": vg.XUSB_BUTTON.XUSB_GAMEPAD_X,
    "y": vg.XUSB_BUTTON.XUSB_GAMEPAD_Y,
    "start": vg.XUSB_BUTTON.XUSB_GAMEPAD_START,
    "select": vg.XUSB_BUTTON.XUSB_GAMEPAD_BACK,
    "back": vg.XUSB_BUTTON.XUSB_GAMEPAD_BACK,
    "lb": vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER,
    "rb": vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_SHOULDER,
    "ls": vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_THUMB,
    "rs": vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_THUMB,
    "guide": vg.XUSB_BUTTON.XUSB_GAMEPAD_GUIDE,
}

DPAD = {
    "up": vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_UP,
    "down": vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_DOWN,
    "left": vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_LEFT,
    "right": vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_RIGHT,
}
NAME_GRID = {
    letter: (row, col)
    for row, letters in enumerate(("ABCDEF", "GHIJKL", "MNOPQRS", "TUVWXYZ"))
    for col, letter in enumerate(letters)
}

BUTTON_ALIASES = {
    "cross": "a",
    "circle": "b",
    "square": "x",
    "triangle": "y",
    "enter": "start",
    "return": "start",
    "back": "select",
    "l1": "lb",
    "r1": "rb",
    "l3": "ls",
    "r3": "rs",
}

DPAD_ALIASES = {
    "w": "up",
    "s": "down",
    "a": "left",
    "d": "right",
}

TRIGGER_ALIASES = {
    "l2": "lt",
    "left": "lt",
    "r2": "rt",
    "right": "rt",
}

STICK_ALIASES = {
    "l": "left",
    "r": "right",
}

DEFAULT_MAPPING = {
    "j": "a",
    "k": "b",
    "u": "x",
    "i": "y",
    "w": "up",
    "s": "down",
    "a": "left",
    "d": "right",
    "q": "lb",
    "e": "rb",
    "1": "lt",
    "2": "rt",
    "enter": "start",
    "backspace": "select",
}

VK_SPECIAL = {
    "escape": 0x1B,
    "esc": 0x1B,
    "backspace": 0x08,
    "tab": 0x09,
    "enter": 0x0D,
    "return": 0x0D,
    "shift": 0x10,
    "ctrl": 0x11,
    "control": 0x11,
    "alt": 0x12,
    "space": 0x20,
    "pageup": 0x21,
    "pagedown": 0x22,
    "end": 0x23,
    "home": 0x24,
    "left": 0x25,
    "up": 0x26,
    "right": 0x27,
    "down": 0x28,
    "insert": 0x2D,
    "delete": 0x2E,
    "f1": 0x70,
    "f2": 0x71,
    "f3": 0x72,
    "f4": 0x73,
    "f5": 0x74,
    "f6": 0x75,
    "f7": 0x76,
    "f8": 0x77,
    "f9": 0x78,
    "f10": 0x79,
    "f11": 0x7A,
    "f12": 0x7B,
}


def normalize_name(value: str, aliases: dict[str, str]) -> str:
    key = str(value or "").strip().lower()
    return aliases.get(key, key)


def normalize_mapping_target(value: str) -> str:
    key = str(value or "").strip().lower()
    if key in BUTTONS or key in BUTTON_ALIASES:
        return normalize_name(key, BUTTON_ALIASES)
    if key in DPAD or key in DPAD_ALIASES:
        return normalize_name(key, DPAD_ALIASES)
    if key in {"lt", "rt"} or key in TRIGGER_ALIASES:
        return normalize_name(key, TRIGGER_ALIASES)
    return key


def normalize_source(value: str) -> str:
    key = str(value or "").strip().lower()
    aliases = {
        "space": "space",
        "esc": "escape",
        "return": "enter",
        "back": "backspace",
        "select": "backspace",
        "start": "enter",
    }
    return aliases.get(key, key)


class XboxController:
    def __init__(self) -> None:
        self.pad: Any = vg.VX360Gamepad()
        self.lock = threading.RLock()
        self.stop_event = threading.Event()
        self.mapping = dict(DEFAULT_MAPPING)
        self.pressed_buttons: set[str] = set()
        self.dpad: set[str] = set()
        self.bridge_enabled = False
        self.bridge_buttons: set[str] = set()
        self.bridge_dpad: set[str] = set()
        self.bridge_thread: threading.Thread | None = None
        self.user32 = None
        if sys.platform == "win32":
            self.user32 = ctypes.windll.user32

    def _require_pad(self) -> Any:
        if self.pad is None:
            raise RuntimeError("controle virtual está desativado")
        return self.pad

    def _send(self) -> None:
        self._require_pad().update()

    def _set_pressed(self, target: str, pressed: bool) -> dict[str, Any]:
        target = normalize_mapping_target(target)
        with self.lock:
            pad = self._require_pad()
            if target in BUTTONS:
                if pressed:
                    self.pressed_buttons.add(target)
                else:
                    self.pressed_buttons.discard(target)
                active = target in self.pressed_buttons or target in self.bridge_buttons
                operation = pad.press_button if active else pad.release_button
                operation(BUTTONS[target])
            elif target in DPAD:
                if pressed:
                    self.dpad.add(target)
                else:
                    self.dpad.discard(target)
                self._set_dpad(pad, self.dpad | self.bridge_dpad)
            elif target in {"lt", "rt"} and not pressed:
                self._set_trigger(pad, target, 0)
            elif target in {"lt", "rt"}:
                raise ValueError("use o comando trigger para LT/RT")
            else:
                raise ValueError(f"botão desconhecido: {target}")
            self._send()
        return {"ok": True, "action": "press" if pressed else "release", "target": target}

    def press(self, target: str) -> dict[str, Any]:
        return self._set_pressed(target, True)

    def release(self, target: str) -> dict[str, Any]:
        return self._set_pressed(target, False)

    def tap(self, target: str, duration: float = 0.12) -> dict[str, Any]:
        duration = min(max(float(duration), 0.01), 10.0)
        self.press(target)
        time.sleep(duration)
        self.release(target)
        return {"ok": True, "action": "tap", "target": normalize_mapping_target(target), "duration": duration}

    def _set_dpad(self, pad: Any, directions: set[str]) -> None:
        pad.report.wButtons &= ~0x000F
        for direction in directions:
            if direction in DPAD:
                pad.report.wButtons |= DPAD[direction]

    def set_dpad(self, direction: str) -> dict[str, Any]:
        direction = normalize_mapping_target(direction)
        with self.lock:
            pad = self._require_pad()
            if direction in ("none", "neutral", "center"):
                self.dpad.clear()
            elif direction in DPAD:
                self.dpad = {direction}
            else:
                raise ValueError(f"direção desconhecida: {direction}")
            self._set_dpad(pad, self.dpad | self.bridge_dpad)
            self._send()
        return {"ok": True, "action": "dpad", "direction": direction}

    def tap_dpad(self, direction: str, duration: float = 0.12) -> dict[str, Any]:
        duration = min(max(float(duration), 0.01), 10.0)
        self.set_dpad(direction)
        time.sleep(duration)
        self.set_dpad("none")
        return {"ok": True, "action": "dpad", "direction": normalize_mapping_target(direction), "duration": duration}

    def move_grid(self, current: str, target: str, duration: float = 0.12) -> dict[str, Any]:
        current, target = str(current).upper(), str(target).upper()
        if current not in NAME_GRID or target not in NAME_GRID:
            raise ValueError("grid_move exige letras A-Z em from/to")
        row, col = NAME_GRID[current]
        target_row, target_col = NAME_GRID[target]
        steps = []
        steps += ["up"] * max(0, row - target_row) + ["down"] * max(0, target_row - row)
        steps += ["left"] * max(0, col - target_col) + ["right"] * max(0, target_col - col)
        for direction in steps:
            self.tap_dpad(direction, duration)
        return {"ok": True, "action": "grid_move", "from": current, "to": target, "steps": steps}

    def _set_trigger(self, pad: Any, side: str, value: int) -> None:
        side = normalize_mapping_target(side)
        value = min(max(int(value), 0), 255)
        if side == "lt":
            pad.left_trigger(value)
        elif side == "rt":
            pad.right_trigger(value)
        else:
            raise ValueError(f"gatilho desconhecido: {side}")

    def set_trigger(self, side: str, value: int) -> dict[str, Any]:
        side = normalize_mapping_target(side)
        with self.lock:
            self._set_trigger(self._require_pad(), side, value)
            self._send()
        return {"ok": True, "action": "trigger", "side": side, "value": int(value)}

    def set_axis(self, stick: str, x: int, y: int) -> dict[str, Any]:
        stick = normalize_mapping_target(stick)
        x = min(max(int(x), -32768), 32767)
        y = min(max(int(y), -32768), 32767)
        with self.lock:
            pad = self._require_pad()
            if stick == "left":
                pad.left_joystick(x, y)
            elif stick == "right":
                pad.right_joystick(x, y)
            else:
                raise ValueError(f"analógico desconhecido: {stick}")
            self._send()
        return {"ok": True, "action": "axis", "stick": stick, "x": x, "y": y}

    def map_key(self, source: str, target: str) -> dict[str, Any]:
        source = normalize_source(source)
        target = normalize_mapping_target(target)
        if target not in BUTTONS and target not in DPAD and target not in {"lt", "rt"}:
            raise ValueError(f"alvo desconhecido: {target}")
        with self.lock:
            self.mapping[source] = target
            if self.bridge_enabled:
                self._reconcile_bridge_locked()
        return {"ok": True, "action": "map", "from": source, "to": target, "mapping": dict(self.mapping)}

    def unmap_key(self, source: str) -> dict[str, Any]:
        source = normalize_source(source)
        with self.lock:
            self.mapping.pop(source, None)
            if self.bridge_enabled:
                self._reconcile_bridge_locked()
        return {"ok": True, "action": "unmap", "from": source, "mapping": dict(self.mapping)}

    def reset(self) -> dict[str, Any]:
        with self.lock:
            pad = self._require_pad()
            pad.reset()
            self.pressed_buttons.clear()
            self.dpad.clear()
            self.bridge_buttons.clear()
            self.bridge_dpad.clear()
            self._send()
        return {"ok": True, "action": "reset"}

    def set_bridge(self, enabled: bool) -> dict[str, Any]:
        enabled = bool(enabled)
        with self.lock:
            self.bridge_enabled = enabled
            if enabled:
                self._reconcile_bridge_locked()
                if self.bridge_thread is None or not self.bridge_thread.is_alive():
                    self.bridge_thread = threading.Thread(target=self._bridge_loop, name="xbox-keyboard-bridge", daemon=True)
                    self.bridge_thread.start()
            else:
                self._release_bridge_locked()
        return {"ok": True, "action": "bridge", "enabled": enabled}

    def _apply_bridge_locked(self, buttons: set[str], dpad: set[str]) -> None:
        pad = self._require_pad()
        old_buttons = self.pressed_buttons | self.bridge_buttons
        new_buttons = self.pressed_buttons | buttons
        old_dpad = self.dpad | self.bridge_dpad
        new_dpad = self.dpad | dpad
        for target in old_buttons - new_buttons:
            pad.release_button(BUTTONS[target])
        for target in new_buttons - old_buttons:
            pad.press_button(BUTTONS[target])
        if old_dpad != new_dpad:
            self._set_dpad(pad, new_dpad)
        self.bridge_buttons, self.bridge_dpad = buttons, dpad
        # Soltar uma fonte de entrada preserva os botões mantidos pela outra.
        if old_buttons != new_buttons or old_dpad != new_dpad:
            self._send()

    def _release_bridge_locked(self) -> None:
        if self.bridge_buttons or self.bridge_dpad:
            self._apply_bridge_locked(set(), set())

    def _reconcile_bridge_locked(self) -> None:
        if not self.bridge_enabled or self.user32 is None:
            return
        targets = {
            normalize_mapping_target(target)
            for source, target in self.mapping.items()
            if self._key_down(source)
        }
        self._apply_bridge_locked(targets & BUTTONS.keys(), targets & DPAD.keys())

    def _bridge_loop(self) -> None:
        while not self.stop_event.wait(0.01):
            try:
                with self.lock:
                    if self.bridge_enabled:
                        self._reconcile_bridge_locked()
            except Exception as exc:
                print(json.dumps({"type": "bridge_error", "error": str(exc)}, ensure_ascii=False), flush=True)

    def _key_down(self, source: str) -> bool:
        vk = self._vk_for_name(source)
        if vk is None or self.user32 is None:
            return False
        return bool(self.user32.GetAsyncKeyState(vk) & 0x8000)

    def _vk_for_name(self, source: str) -> int | None:
        source = normalize_source(source)
        if source in VK_SPECIAL:
            return VK_SPECIAL[source]
        if len(source) == 1:
            return ord(source.upper()) & 0xFF
        return None

    def status(self) -> dict[str, Any]:
        with self.lock:
            return {
                "ok": True,
                "connected": self.pad is not None,
                "bridge": self.bridge_enabled,
                "mapping": dict(self.mapping),
                "pressed_buttons": sorted(self.pressed_buttons),
                "dpad": sorted(self.dpad),
            }

    def stop(self) -> dict[str, Any]:
        with self.lock:
            if self.pad is not None:
                self.pad.reset()
                self._send()
                pad = self.pad
                self.pad = None
                del pad
            self.stop_event.set()
        return {"ok": True, "action": "stop"}

    def handle(self, command: dict[str, Any]) -> dict[str, Any]:
        action = str(command.get("cmd", command.get("action", ""))).strip().lower()
        if action in {"press", "release", "tap"}:
            target = command.get("button", command.get("target", ""))
            if action == "tap":
                return self.tap(target, command.get("duration", 0.12))
            return getattr(self, action)(target)

        if action == "dpad":
            direction = command.get("direction", command.get("button", ""))
            if "duration" in command:
                return self.tap_dpad(direction, command["duration"])
            return self.set_dpad(direction)
        if action == "grid_move":
            return self.move_grid(command.get("from", ""), command.get("to", ""), command.get("duration", 0.12))
        if action == "trigger":
            return self.set_trigger(command.get("side", ""), command.get("value", 0))
        if action == "axis":
            return self.set_axis(command.get("stick", ""), command.get("x", 0), command.get("y", 0))
        if action == "map":
            return self.map_key(command.get("from", command.get("source", "")), command.get("to", command.get("target", "")))
        if action == "unmap":
            return self.unmap_key(command.get("from", command.get("source", "")))
        if action == "bridge":
            value = command.get("enabled", command.get("value", False))
            if isinstance(value, str):
                value = value.strip().lower() in {"1", "true", "yes", "on"}
            return self.set_bridge(value)
        if action == "reset":
            return self.reset()
        if action == "status":
            return self.status()
        if action == "stop":
            return self.stop()
        raise ValueError(f"comando desconhecido: {action}")


class ControllerServer:
    def __init__(self, controller: XboxController, host: str, port: int) -> None:
        self.controller = controller
        self.host = host
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((host, port))
        self.sock.listen(8)
        self.sock.settimeout(0.5)

    def serve(self) -> None:
        print(json.dumps({"type": "ready", "host": self.host, "port": self.port}, ensure_ascii=False), flush=True)
        try:
            while not self.controller.stop_event.is_set():
                try:
                    conn, addr = self.sock.accept()
                except socket.timeout:
                    continue
                threading.Thread(target=self._handle_connection, args=(conn, addr), daemon=True).start()
        finally:
            self.close()

    def _handle_connection(self, conn: socket.socket, addr: Any) -> None:
        try:
            conn.settimeout(5)
            raw = b""
            while b"\n" not in raw and len(raw) < 65536:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                raw += chunk
            if not raw:
                return
            command = json.loads(raw.decode("utf-8").splitlines()[0])
            result = self.controller.handle(command)
        except Exception as exc:
            result = {"ok": False, "error": str(exc)}
        try:
            conn.sendall((json.dumps(result, ensure_ascii=False) + "\n").encode("utf-8"))
        except OSError:
            pass
        finally:
            conn.close()

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass


def send_command(host: str, port: int, command: dict[str, Any], timeout: float = 3.0) -> dict[str, Any]:
    with socket.create_connection((host, port), timeout=timeout) as conn:
        conn.sendall((json.dumps(command, ensure_ascii=False) + "\n").encode("utf-8"))
        data = b""
        while b"\n" not in data:
            chunk = conn.recv(4096)
            if not chunk:
                break
            data += chunk
        if not data:
            raise RuntimeError("servidor não respondeu")
        return json.loads(data.decode("utf-8").splitlines()[0])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Controle Xbox 360 virtual via vgamepad/ViGEmBus")
    parser.add_argument("action", choices=["serve", "status", "tap", "press", "release", "dpad", "grid_move", "trigger", "axis", "map", "unmap", "bridge", "reset", "stop"])
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=18080)
    parser.add_argument("--target", default="")
    parser.add_argument("--button", default="")
    parser.add_argument("--duration", type=float, default=None)
    parser.add_argument("--direction", default="")
    parser.add_argument("--side", default="")
    parser.add_argument("--value", type=int, default=0)
    parser.add_argument("--stick", default="")
    parser.add_argument("--x", type=int, default=0)
    parser.add_argument("--y", type=int, default=0)
    parser.add_argument("--from", dest="source", default="")
    parser.add_argument("--to", dest="target_value", default="")
    parser.add_argument("--enabled", default="")
    parser.add_argument("--bridge-on-serve", action="store_true")
    return parser


def command_from_args(args: argparse.Namespace) -> dict[str, Any]:
    action = args.action
    if action == "serve":
        return {"cmd": "status"}
    if action in {"tap", "press", "release"}:
        return {"cmd": action, "button": args.button or args.target, "duration": args.duration if args.duration is not None else 0.12}
    if action == "dpad":
        command = {"cmd": "dpad", "direction": args.direction or args.target}
        if args.duration is not None:
            command["duration"] = args.duration
        return command
    if action == "grid_move":
        command = {"cmd": action, "from": args.source, "to": args.target}
        if args.duration is not None:
            command["duration"] = args.duration
        return command
    if action == "trigger":
        return {"cmd": "trigger", "side": args.side or args.target, "value": args.value}
    if action == "axis":
        return {"cmd": "axis", "stick": args.stick or args.target, "x": args.x, "y": args.y}
    if action == "map":
        return {"cmd": "map", "from": args.source, "to": args.target_value}
    if action == "unmap":
        return {"cmd": "unmap", "from": args.source}
    if action == "bridge":
        enabled = args.enabled.lower() in {"1", "true", "yes", "on"} if args.enabled else True
        return {"cmd": "bridge", "enabled": enabled}
    return {"cmd": action}


def main() -> int:
    args = build_parser().parse_args()
    if args.action == "serve":
        controller = XboxController()
        if args.bridge_on_serve:
            controller.set_bridge(True)
        server = ControllerServer(controller, args.host, args.port)
        try:
            server.serve()
        except KeyboardInterrupt:
            pass
        finally:
            controller.stop()
        return 0

    try:
        result = send_command(args.host, args.port, command_from_args(args))
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
