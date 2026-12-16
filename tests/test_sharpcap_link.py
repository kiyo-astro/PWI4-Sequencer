"""SharpCap link of PWI4 Sequencer, against the real bridge script and a stand-in for SharpCap.

    python -m unittest discover -s tests

The bridge and the stand-in come from the pwi4-dome-link repository: its place is given by DOMELINK_DIR
(default: ~/Claude/pwi4-dome-link). The tests that need it are skipped when it is not there.
No telescope is involved: PWI4 is a small class in this file.
"""

import importlib.util
import os
import sys
import tempfile
import threading
import time
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
DOMELINK = os.environ.get("DOMELINK_DIR") or os.path.expanduser("~/Claude/pwi4-dome-link")
os.environ["APPDATA"] = tempfile.mkdtemp()          # never the settings of the person who runs the tests

spec = importlib.util.spec_from_file_location("sequencer_app", os.path.join(ROOT, "PWI4 Sequencer.py"))
app = importlib.util.module_from_spec(spec)
sys.modules["sequencer_app"] = app                  # dataclasses look their module up
spec.loader.exec_module(app)
link = app.sharpcap_link

try:
    sys.path.insert(0, DOMELINK)
    from domelink import sharpcap_bridge
    from domelink.fake_sharpcap import FakeApp
except ImportError:
    FakeApp = None


class FakePWI4:
    def __init__(self):
        self.mount = types.SimpleNamespace(
            altitude_degs=50.0, is_slewing=False, is_tracking=True, ra_j2000_hours=5.5881, dec_j2000_degs=-5.391,
            axis0=types.SimpleNamespace(dist_to_target_arcsec=0.0),
            axis1=types.SimpleNamespace(dist_to_target_arcsec=0.0))
        self.calls = []

    def status(self):
        return types.SimpleNamespace(mount=types.SimpleNamespace(**vars(self.mount)))     # as PWI4: a new one each time

    def mount_goto_ra_dec_j2000(self, ra, dec):
        self.calls.append("goto")
        self.mount.ra_j2000_hours, self.mount.dec_j2000_degs = ra, dec

    def mount_model_add_point(self, ra, dec):
        self.calls.append(("point", ra, dec))

    def mount_stop(self):
        self.calls.append("stop")


class Reading(unittest.TestCase):
    """What is written in a sequence."""

    def test_units_and_comments(self):
        lines = ["# c", "CONNECTPWI4", "", "SHARPCAP TO=ALT=15", "  # inside", "  SET GAIN TO 5", "end  sharpcap", "STOPMOUNT"]
        self.assertEqual([(i, len(u), c) for i, u, c in link.split_units(lines)], [(1, 1, True), (3, 4, True), (7, 1, True)])
        self.assertEqual(app.executable_indices(lines), [1, 3, 7])

    def test_unclosed_block_does_not_swallow_the_next(self):
        lines = ["SHARPCAP", "SET GAIN TO 5", "SHARPCAP", "SET GAIN TO 6", "END SHARPCAP"]
        self.assertEqual([(i, c) for i, _, c in link.split_units(lines)], [(0, False), (1, True), (2, True)])

    def test_plan(self):
        plan = link.read_block(["SEQUENCE", 'MOUNT GOTO "RA=05:35:17.3, DEC=-05:23:28"', "IGNORE ERRORS",
                                "MOUNT SOLVEANDSYNC", "END IGNORE ERRORS", "# c", "LOOP 2 TIMES", "CAPTURE 1 FRAMES",
                                "END LOOP", "END SEQUENCE"])
        self.assertEqual(plan, [("goto", "05:35:17.3", "-05:23:28"), ("ignore", [("solve",)]),
                                ("script", "SEQUENCE\n    LOOP 2 TIMES\n        CAPTURE 1 FRAMES\n    END LOOP\nEND SEQUENCE\n")])

    def test_wrong_blocks(self):
        for body in ([], ["# only a comment"], ["END LOOP"], ["SEQUENCE", "SET GAIN TO 5"], ["MOUNT GOTO 5 5"],
                     ["LOOP 2 TIMES", "MOUNT SOLVEANDSYNC", "END LOOP"]):
            with self.assertRaises(ValueError, msg=body):
                link.read_block(body)

    def test_settings(self):
        place = os.path.join(tempfile.mkdtemp(), "a", "link.json")
        self.assertEqual(link.load_settings(place)["mode"], "off")
        wanted = link.check_settings("remote", " 100.64.0.10 ", "8795", " abc ")
        link.save_settings(place, wanted)
        self.assertEqual(link.load_settings(place), {"mode": "remote", "host": "100.64.0.10", "port": 8795, "token": "abc"})
        for bad in (("remote", "", 8795, "x"), ("remote", "http://a", 8795, "x"), ("remote", "a", 0, "x"),
                    ("remote", "a", "x", "x"), ("remote", "a", 8795, ""), ("remote", "a", 8795, "a\r\nb")):
            with self.assertRaises(ValueError, msg=bad):
                link.check_settings(*bad)

    def test_blocks_of_the_editor(self):
        by_name = {b.command: b for b in app.BLOCKS}
        self.assertEqual(by_name["SCSOLVEANDSYNC"].builder({"confirm": "YES", "onfail": "ASK"}), "SCSOLVEANDSYNC")
        self.assertEqual(by_name["SCSOLVEANDSYNC"].builder({"confirm": "no", "onfail": "skip"}), "SCSOLVEANDSYNC CONFIRM=NO ONFAIL=SKIP")
        self.assertEqual(by_name["SHARPCAP"].builder({"from": "", "to": "ALT=15", "body": "A\n\n    B\n"}),
                         "SHARPCAP TO=ALT=15\n    A\n        B\nEND SHARPCAP")


class RunnerCase(unittest.TestCase):
    def setUp(self):
        self.logs, self.asked, self.answers = [], [], []
        for name in ("play_alert_sound", "play_complete_sound", "play_end_sound"):
            setattr(app, name, lambda: None)

    def ask(self, message, sound=""):
        self.asked.append(message)
        return self.answers.pop(0) if self.answers else False

    def runner(self, settings):
        r = app.SequenceRunner(lambda tag, msg: self.logs.append((tag, msg)), self.ask, None, lambda i, lines: None,
                               link.SharpCapLink(settings))
        r.pwi4 = FakePWI4()
        return r

    def errors(self):
        return [m for t, m in self.logs if t == "error"]

    def said(self, words):
        return any(words in m for _, m in self.logs)


class Examples(RunnerCase):
    def test_they_pass_the_check(self):
        folder = os.path.join(ROOT, "example")
        r = self.runner({"mode": "local", "host": "", "port": 8795, "token": ""})
        for name in os.listdir(folder):
            if name.endswith(".pws"):
                with open(os.path.join(folder, name), encoding="utf-8") as f:
                    self.assertEqual(r.check_sequence(f.read().splitlines()), [], name)


class WithoutLink(RunnerCase):
    OFF = {"mode": "off", "host": "", "port": 8795, "token": ""}

    def test_blocks_are_refused_before_anything_runs(self):
        r = self.runner(self.OFF)
        r.run_sequence(["STOPMOUNT", "SHARPCAP", "SET GAIN TO 5", "END SHARPCAP"])
        self.assertEqual(r.pwi4.calls, [])
        self.assertIn("Line 2: SHARPCAP needs the SharpCap link", self.errors()[0])

    def test_solve_by_hand_stays(self):
        r = self.runner(self.OFF)
        r.run_sequence(["SCSOLVEANDSYNC"])                   # the operator cancels the first question
        self.assertEqual(self.asked, ["Run plate solve script at SharpCap, then press OK"])
        self.assertEqual(r.pwi4.calls, [])

    def test_checks(self):
        r = self.runner(dict(self.OFF, mode="local"))
        for lines, words in ((["SHARPCAP", "A"], "without END"), (["END SHARPCAP"], "without SHARPCAP"),
                             (["SHARPCAP TO=ENTER", "A", "END SHARPCAP"], "neither"), (["SHARPCAP X=1", "A", "END SHARPCAP"], "Unknown option"),
                             (["SCLOADPROFILE"], "name of a profile"), (["SCSOLVEANDSYNC CONFIRM=MAYBE"], "CONFIRM"),
                             (["TRACKSAT 25544 FROM=ASAP TO=ALT=15 DO"], "not supported")):
            self.assertIn(words, "".join(p for _, p in r.check_sequence(lines)), lines)
        self.assertEqual(r.check_sequence(["TRACKSAT 25544 FROM=ASAP TO=ALT=15", "SHARPCAP FROM=2026-12-16T20:00:00+09:00 TO=FALSE", "A", "END SHARPCAP"]), [])


@unittest.skipIf(FakeApp is None, "pwi4-dome-link is not there")
class WithBridge(RunnerCase):
    def setUp(self):
        super().setUp()
        self.sharpcap = FakeApp(speed=40.0)
        self.sharpcap.SelectedCamera = self.sharpcap.Cameras[0]
        self.bridge = sharpcap_bridge.Bridge(self.sharpcap, port=0, write_info=False).start()
        self.bridge.create_folders = False
        self.bridge.profile_dir = self.sharpcap.ProfileFolder
        self.addCleanup(self.sharpcap.close)
        self.addCleanup(self.bridge.stop)
        self.settings = {"mode": "remote", "host": "127.0.0.1", "port": self.bridge.port, "token": self.bridge.token}
        self.r = self.runner(self.settings)

    def run_text(self, text):
        self.r.run_sequence(text.splitlines())

    def test_block(self):
        self.run_text("SHARPCAP\n    SET GAIN TO 77\n    CAPTURE 3 FRAMES REQUIREGUIDING False\nEND SHARPCAP\nSTOPMOUNT")
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.sharpcap.SelectedCamera.control("Gain").Value, 77)
        self.assertEqual(self.r.pwi4.calls, ["stop"])

    def test_failed_step_is_reported_and_the_sequence_goes_on(self):
        self.run_text("SHARPCAP\n    CAMERA OPEN NOTHERE\nEND SHARPCAP\nSTOPMOUNT")
        self.assertIn("SharpCap sequence failed", self.errors()[0])
        self.assertEqual(self.r.pwi4.calls, ["stop"])

    def test_to_altitude_cuts_the_capture_short(self):
        def sink():
            while self.r.pwi4.mount.altitude_degs > 5:
                time.sleep(0.5)
                self.r.pwi4.mount.altitude_degs -= 10
        threading.Thread(target=sink, daemon=True).start()
        self.run_text("SHARPCAP TO=ALT=20\n    CAPTURE 1000000 FRAMES REQUIREGUIDING False\nEND SHARPCAP\nSTOPMOUNT")
        self.assertTrue(self.said("below 20 deg"))
        self.assertEqual(self.errors(), [])
        self.assertFalse(self.sharpcap.Sequencer.IsRunning)
        self.assertFalse(self.sharpcap.SelectedCamera.Capturing)
        self.assertEqual(self.r.pwi4.calls, ["stop"])

    def test_time_that_is_over_starts_nothing(self):
        self.run_text("SHARPCAP TO=2020-01-01T00:00:00\n    SET GAIN TO 77\nEND SHARPCAP")
        self.assertEqual(self.sharpcap.Sequencer.ran, [])

    def test_stop_button_stops_sharpcap(self):
        threading.Timer(2.5, self.r.request_stop).start()
        self.run_text("SHARPCAP\n    CAPTURE 1000000 FRAMES REQUIREGUIDING False\nEND SHARPCAP\nSTOPMOUNT")
        self.assertFalse(self.sharpcap.Sequencer.IsRunning)
        self.assertFalse(self.sharpcap.SelectedCamera.Capturing)
        self.assertTrue(self.said("Sequence terminated"))
        self.assertEqual(self.r.pwi4.calls, [])

    def test_somebody_elses_capture_is_left_alone(self):
        other = link.SharpCapLink(self.settings)
        other.command("sequence_run", script="CAPTURE 1000000 FRAMES REQUIREGUIDING False")
        self.run_text("SHARPCAP\n    SET GAIN TO 77\nEND SHARPCAP")
        self.assertIn("SharpCap is busy", self.errors()[0])
        self.assertTrue(self.sharpcap.Sequencer.IsRunning)
        other.command("sequence_stop")

    def test_profile(self):
        self.run_text('SCLOADPROFILE "Plate Solve"\nSCLOADPROFILE nothere')
        self.assertEqual(self.sharpcap.SelectedCamera.control("Gain").Value, 120.0)
        self.assertEqual(len(self.errors()), 1)

    def test_solve_without_questions(self):
        self.run_text("SCSOLVEANDSYNC CONFIRM=NO ONFAIL=SKIP")
        self.assertEqual((self.errors(), self.asked), ([], []))
        (_, ra, dec), = self.r.pwi4.calls
        self.assertLess(link.offset_arcmin(ra, dec, 5.5881, -5.391), 10)

    def test_solve_asks_first(self):
        self.answers = [False]
        self.run_text("SCSOLVEANDSYNC")
        self.assertIn("Do you really want to sync", self.asked[0])
        self.assertEqual(self.r.pwi4.calls, [])

    def test_solve_far_away_or_not_tracking_is_not_used(self):
        self.r.pwi4.mount.dec_j2000_degs = 40.0
        self.run_text("SCSOLVEANDSYNC CONFIRM=NO ONFAIL=SKIP")
        self.assertIn("more than 5 deg", self.errors()[0])
        self.r.pwi4.mount.is_tracking = False
        self.run_text("SCSOLVEANDSYNC CONFIRM=NO ONFAIL=STOP\nSTOPMOUNT")
        self.assertIn("has to be tracking", self.errors()[1])
        self.assertEqual(self.r.pwi4.calls, [])              # ONFAIL=STOP: the next line is not reached

    def test_mount_moved_while_the_question_was_open(self):
        def ask(message, sound=""):
            self.r.pwi4.mount.ra_j2000_hours += 0.1
            return True
        self.r.ask = ask
        with self.assertRaises(link.LinkError):
            self.r.sc_solve_once(True)
        self.assertEqual(self.r.pwi4.calls, [])

    def test_mount_lines_of_satpass(self):
        self.run_text('SHARPCAP\n    MOUNT GOTO "RA=05:35:17.3, DEC=-05:23:28"\n    IGNORE ERRORS\n        MOUNT SOLVEANDSYNC\n'
                      "    END IGNORE ERRORS\n    SET GAIN TO 60\nEND SHARPCAP")
        self.assertEqual(self.errors(), [])
        self.assertEqual([c if isinstance(c, str) else c[0] for c in self.r.pwi4.calls], ["goto", "point"])
        self.assertEqual(self.sharpcap.SelectedCamera.control("Gain").Value, 60)

    def test_wrong_token_and_nobody_there(self):
        for change, words in (({"token": "wrong"}, "refused the token"), ({"port": 1}, "cannot be reached")):
            with self.assertRaises(link.LinkError) as caught:
                link.SharpCapLink(dict(self.settings, **change)).state()
            self.assertIn(words, str(caught.exception))
            self.assertNotIn(self.settings["token"], str(caught.exception))

    def test_bridge_lost_while_running(self):
        self.r.SHARPCAP_PATIENCE = 1.0
        threading.Timer(1.5, self.bridge.stop).start()
        self.run_text("SHARPCAP\n    CAPTURE 1000000 FRAMES REQUIREGUIDING False\nEND SHARPCAP")
        self.assertTrue(any("could not be stopped" in e for e in self.errors()), self.errors())
        self.assertTrue(any("No answer for" in e for e in self.errors()), self.errors())


if __name__ == "__main__":
    unittest.main()
