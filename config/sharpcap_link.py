"""
This module connects PWI4 Sequencer to SharpCap.

SharpCap has to run the observatory's bridge script (sharpcap_bridge.py of pwi4-dome-link, 0.8.1 or later).
The bridge listens on the PC SharpCap runs on; every request carries the token shown in its "Bridge" window.
When SharpCap runs on another PC, this PC also has to be allowed in that window.

The text between SHARPCAP and END SHARPCAP is written in the language of SharpCap's own sequencer and is
handed over as it is, except MOUNT GOTO and MOUNT SOLVEANDSYNC: the telescope is not connected to SharpCap,
so PWI4 Sequencer carries these two out itself. This is the same as at telescope.ssdlab.info.
"""

import http.client
import json
import math
import os
import re

DEFAULT_PORT = 8795
BRIDGE_NEEDED = (0, 8, 1)         # the first bridge that can run SharpCap sequences
SOLVE_MAX_OFFSET_DEG = 5.0        # a plate solve further than this from the mount's own position is not used
SOLVE_MOVED_ARCSEC = 30.0         # how far the mount may have moved between the start and the end of a solve

MODES = ("off", "local", "remote")

MESSAGES = {
    "unauthorized": "The bridge refused the token. Copy it again from the Bridge window of SharpCap",
    "no_camera": "No camera is open in SharpCap",
    "busy": "SharpCap is busy",
    "no_solver": "SharpCap offers no plate solver to scripts",
    "no_sequencer": "SharpCap offers no sequencer to scripts",
    "unknown": "The bridge script is too old for this command",
}


class LinkError(Exception):
    """SharpCap cannot be reached, or could not do what was asked."""


class LinkRefused(LinkError):
    """The bridge answered that it will not do it (busy, no camera, wrong token, ...)."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


# ------------------------------------------------------------------------------------------ settings

def settings_path(fallback_dir):
    """Each Windows user keeps their own settings; the program's folder is only used where there is no APPDATA."""
    base = os.environ.get("APPDATA")
    return os.path.join(base, "PWI4 Sequencer", "sharpcap-link.json") if base else \
        os.path.join(fallback_dir, "sharpcap-link.json")


def load_settings(file_path):
    """-> {"mode", "host", "port", "token"}; the link is off when nothing (readable) was saved."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            saved = json.load(f)
        return check_settings(saved.get("mode"), saved.get("host"), saved.get("port"), saved.get("token"))
    except (OSError, ValueError, AttributeError):
        return {"mode": "off", "host": "", "port": DEFAULT_PORT, "token": ""}


def check_settings(mode, host, port, token):
    """The settings as they are kept; ValueError says what is wrong with them."""
    mode, host, token = str(mode or "off"), str(host or "").strip(), str(token or "").strip()
    if mode not in MODES:
        raise ValueError("Unknown mode")
    try:
        port = int(str(port).strip() or DEFAULT_PORT) if port is not None else DEFAULT_PORT
    except ValueError:
        raise ValueError("Port must be a number")
    if not 1 <= port <= 65535:
        raise ValueError("Port must be between 1 and 65535")
    if mode == "remote":
        if not host or not re.match(r"^[A-Za-z0-9.-]+$", host):
            raise ValueError("Enter the address of the camera PC (without http:// and port)")
        if not token:
            raise ValueError("Enter the token shown in the Bridge window of SharpCap")
        if not re.match(r"^[\x21-\x7e]+$", token):
            raise ValueError("The token contains characters that cannot be used")
    return {"mode": mode, "host": host, "port": port, "token": token}


def save_settings(file_path, settings):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=4)


# ------------------------------------------------------------------------------------------ the bridge

class SharpCapLink:
    def __init__(self, settings):
        self.settings = settings

    @property
    def enabled(self):
        return self.settings["mode"] != "off"

    def _endpoint(self):
        if self.settings["mode"] == "remote":
            return self.settings["host"], self.settings["port"], self.settings["token"]
        # SharpCap on this PC: the bridge leaves its port and token in a file
        info_file = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"),
                                 "PWI4DomeLink", "camera-bridge.json")
        try:
            with open(info_file, "r", encoding="utf-8") as f:
                info = json.load(f)
            return "127.0.0.1", int(info["port"]), str(info["token"])
        except (OSError, ValueError, KeyError, TypeError):
            raise LinkError("The bridge script has not run in SharpCap on this PC yet")

    def _request(self, method, path, body=None, timeout=10.0):
        host, port, token = self._endpoint()
        conn = http.client.HTTPConnection(host, port, timeout=timeout)
        try:
            conn.request(method, path, None if body is None else json.dumps(body).encode("utf-8"),
                         {"X-Bridge-Token": token, "Content-Type": "application/json", "Connection": "close"})
            answer = json.loads(conn.getresponse().read().decode("utf-8"))
            if not isinstance(answer, dict):
                raise ValueError("not an object")
        except (OSError, ValueError, http.client.HTTPException) as e:
            # a PC that is not allowed is cut off without an answer, which looks the same from here
            raise LinkError("SharpCap cannot be reached at %s:%d (%s). Check that the bridge script is running in "
                            "SharpCap and that this PC is allowed in its Bridge window"
                            % (host, port, type(e).__name__))
        finally:
            conn.close()
        if answer.get("ok"):
            return answer
        code, text = str(answer.get("code") or ""), str(answer.get("error") or "")
        message = MESSAGES.get(code, "")
        raise LinkRefused(code, "%s (%s)" % (message, text) if message and text else message or text or "refused")

    def state(self):
        return self._request("GET", "/state", timeout=8.0).get("state") or {}

    def command(self, name, **params):
        return self._request("POST", "/command", dict(params, cmd=name), timeout=20.0).get("result") or {}

    def checked_state(self):
        """The state, after making sure that the bridge is new enough."""
        state = self.state()
        version = str((state.get("bridge") or {}).get("version") or "")
        try:
            too_old = tuple(int(p) for p in version.split(".")[:3]) < BRIDGE_NEEDED
        except ValueError:
            too_old = False
        if too_old:
            raise LinkError("The bridge script is too old (%s); %s or later is needed"
                            % (version, ".".join(str(p) for p in BRIDGE_NEEDED)))
        return state


def describe_state(state):
    """Which SharpCap this is, in one line."""
    bridge, camera = state.get("bridge") or {}, state.get("camera") or {}
    where = " / ".join(str(bridge[k]) for k in ("machine", "user") if bridge.get(k))
    return "%s, bridge %s, camera: %s" % (where or "SharpCap", bridge.get("version") or "?",
                                          camera.get("name") or "not open")


# ------------------------------------------------------------------------------------------ plate solve

def offset_arcmin(ra_a, dec_a, ra_b, dec_b):
    """Distance between two nearby positions (RA in hours, DEC in degrees)."""
    dra = ((ra_b - ra_a) * 15.0 + 540.0) % 360.0 - 180.0
    east = dra * math.cos(math.radians((dec_a + dec_b) / 2.0)) * 60.0
    return math.hypot(east, (dec_b - dec_a) * 60.0)


def read_solution(solve):
    """The bridge's plate solve result -> (RA hours, DEC degrees) in J2000; LinkError when it cannot be used."""
    summary = (solve or {}).get("summary") or {}
    if not summary.get("ok") or summary.get("ra_hours") is None or summary.get("dec_degs") is None:
        raise LinkError("SharpCap could not solve the picture%s"
                        % (" (%s)" % (summary.get("message") or summary.get("error"))
                           if summary.get("message") or summary.get("error") else ""))
    if summary.get("epoch") != "J2000" or summary.get("ra_unit_assumed"):
        raise LinkError("The epoch or the unit of the solved position is not certain")
    return float(summary["ra_hours"]), float(summary["dec_degs"])


# ------------------------------------------------------------------------------------------ SHARPCAP ... END SHARPCAP

MOUNT_OURS = re.compile(r"MOUNT\s+(GOTO|SOLVEANDSYNC)\b", re.I)
MOUNT_GOTO = re.compile(r'MOUNT\s+GOTO\s+"?\s*RA\s*=\s*(\d{2}:\d{2}:\d{2}(?:\.\d+)?)\s*,'
                        r'\s*DEC\s*=\s*([+-]?\d{1,2}:\d{1,2}:\d{1,2}(?:\.\d+)?)\s*"?\s*$', re.I)


def is_block_start(line):
    return line.split()[:1] == ["SHARPCAP"]


def is_block_end(line):
    return line.upper().split() == ["END", "SHARPCAP"]


def split_units(lines):
    """Group the lines of a sequence into what is run as one: -> [(index of the first line, [lines], closed)].

    Comments and empty lines outside SHARPCAP blocks are left out. `closed` is False for a block without END."""
    units, i = [], 0
    while i < len(lines):
        stripped = lines[i].strip()
        if not stripped or stripped.startswith("#"):
            i += 1
        elif is_block_start(stripped):
            end = next((k for k in range(i + 1, len(lines)) if is_block_end(lines[k])), None)
            # a second SHARPCAP before the END: the first one was not closed
            again = next((k for k in range(i + 1, len(lines)) if is_block_start(lines[k].strip())), None)
            if end is None or (again is not None and again < end):
                units.append((i, [lines[i]], False))
                i += 1
            else:
                units.append((i, list(lines[i:end + 1]), True))
                i = end + 1
        else:
            units.append((i, [lines[i]], True))
            i += 1
    return units


def read_block(body):
    """The lines inside a SHARPCAP block -> what to do, in order; ValueError says which line is wrong.

        ("script", text)        steps for SharpCap's sequencer
        ("goto", RA, DEC)       MOUNT GOTO "RA=hh:mm:ss, DEC=dd:mm:ss"
        ("solve",)              MOUNT SOLVEANDSYNC
        ("ignore", [...])       goto / solve written inside an IGNORE ERRORS block of their own
    """
    rows = [ln.strip() for ln in body if ln.strip() and not ln.strip().startswith("#")]
    if rows and rows[0].upper() == "SEQUENCE":
        if len(rows) < 2 or rows[-1].upper().split() != ["END", "SEQUENCE"]:
            raise ValueError("SEQUENCE without END SEQUENCE")
        rows = rows[1:-1]
    if not rows:
        raise ValueError("The SHARPCAP block is empty")

    # which rows open a block that a later END closes; nothing else of SharpCap's language is interpreted
    closes, open_rows = {}, []
    for k, row in enumerate(rows):
        words = " ".join(row.upper().split())
        if words.startswith("END "):
            j = next((c for c in reversed(open_rows) if " ".join(rows[c].upper().split()).startswith(words[4:])), None)
            if j is None:
                raise ValueError('"%s" closes nothing' % row)
            del open_rows[open_rows.index(j):]
            closes[j] = k
        else:
            open_rows.append(k)

    def ours(row):
        if MOUNT_OURS.match(row).group(1).upper() == "SOLVEANDSYNC":
            return ("solve",)
        found = MOUNT_GOTO.match(row)
        if not found:
            raise ValueError('Write "%s" as MOUNT GOTO "RA=hh:mm:ss.s, DEC=+dd:mm:ss"' % row)
        return ("goto", found.group(1), found.group(2))

    plan, pending = [], []

    def flush():
        if pending:
            plan.append(("script", "SEQUENCE\n" + "".join("    %s\n" % r for r in pending) + "END SEQUENCE\n"))
            del pending[:]
    k = 0
    while k < len(rows):
        if MOUNT_OURS.match(rows[k]):
            flush()
            plan.append(ours(rows[k]))
        elif k in closes:
            inner = rows[k + 1:closes[k]]
            mount = [r for r in inner if MOUNT_OURS.match(r)]
            if mount and len(mount) == len(inner) and rows[k].upper().split()[:2] == ["IGNORE", "ERRORS"]:
                flush()
                plan.append(("ignore", [ours(r) for r in inner]))
            elif mount:
                raise ValueError('"%s" has to stand outside the blocks of SharpCap, or in an IGNORE ERRORS block '
                                 'that holds nothing else' % mount[0])
            else:
                depth = 0                       # laid out as SharpCap's own editor does
                for q in range(k, closes[k] + 1):
                    if q in closes.values():
                        depth -= 1
                    pending.append("    " * depth + rows[q])
                    if q in closes:
                        depth += 1
            k = closes[k]
        else:
            pending.append(rows[k])
        k += 1
    flush()
    return plan


def block_summary(lines):
    """One line for the table of the editor."""
    head = " ".join(lines[0].split())
    steps = [ln.strip() for ln in lines[1:-1] if ln.strip() and not ln.strip().startswith("#")]
    first = " ; ".join(steps[:3])
    return "%s { %s%s }" % (head, first, " ; ... (%d steps)" % len(steps) if len(steps) > 3 else "")
