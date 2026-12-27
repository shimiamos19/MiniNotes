"""Task completion and notification regression tests."""
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import app


class TaskCompletionTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 27, 12, 0)
        self.clock = patch.object(app, "now_in_app_timezone", return_value=self.now)
        self.clock.start()
        self.addCleanup(self.clock.stop)

    def task(self, minutes, completed=False, note_id="task"):
        return {
            "id": note_id,
            "title": note_id,
            "due_datetime": (self.now + timedelta(minutes=minutes)).isoformat(timespec="minutes"),
            "completed": completed,
        }

    def window(self, notes):
        window = SimpleNamespace(
            notes=notes, settings={"notifications_enabled": True},
            notified=set(), floating_windows={}, tray=Mock(),
            save_notes=Mock(), refresh_notes=Mock(), refresh_all_floating_windows=Mock(),
        )
        window.tray.isVisible.return_value = True
        window.get_note_by_id = lambda note_id: app.MiniNotes.get_note_by_id(window, note_id)
        window.get_finished_task_ids = lambda now: app.MiniNotes.get_finished_task_ids(window, now)
        window.finished_task_ids = window.get_finished_task_ids(self.now)
        return window

    def test_task_status_and_column(self):
        notes = [
            self.task(60, note_id="pending"),
            self.task(60, True, "done_early"),
            self.task(-60, note_id="late"),
            self.task(0, note_id="due_now"),
            {"id": "plain", "title": "plain"},
        ]
        self.assertEqual([app.task_status(n, self.now) for n in notes],
                         ["pending", "completed", "overdue", "overdue", "note"])
        self.assertEqual(self.window(notes).finished_task_ids,
                         {"done_early", "late", "due_now"})

    def test_completion_persists_through_reload(self):
        note = self.task(60)
        window = self.window([note])
        app.MiniNotes.toggle_task_completion(window, "task")
        self.assertTrue(note["completed"])
        window.save_notes.assert_called_once()
        window.refresh_notes.assert_called_once()
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(app, "NOTES_FILE", str(Path(tmp) / "notes.json")):
                app.save_notes([note])
                reloaded = app.load_notes()
        self.assertTrue(reloaded[0]["completed"])
        app.MiniNotes.toggle_task_completion(window, "task")
        self.assertFalse(note["completed"])
        self.assertEqual(app.task_status(note, self.now), "pending")

    def test_old_notes_are_not_marked_done(self):
        old = self.task(-1)
        old.pop("completed")
        self.assertIs(app.normalize_note(old)["completed"], False)
        self.assertEqual(app.task_status(old, self.now), "overdue")
        self.assertIs(app.normalize_note({"completed": True})["completed"], False)

    def test_completed_task_does_not_notify_even_after_deadline(self):
        note = self.task(1)
        window = self.window([note])
        app.MiniNotes.toggle_task_completion(window, "task")
        with patch.object(app, "now_in_app_timezone", return_value=self.now + timedelta(minutes=2)):
            app.MiniNotes.check_notifications(window)
        window.tray.showMessage.assert_not_called()

    def test_incomplete_due_task_notifies_once(self):
        window = self.window([self.task(0)])
        app.MiniNotes.check_notifications(window)
        app.MiniNotes.check_notifications(window)
        window.tray.showMessage.assert_called_once()

    def test_overdue_column_updates_even_when_notifications_disabled(self):
        window = self.window([self.task(1)])
        window.settings["notifications_enabled"] = False
        with patch.object(app, "now_in_app_timezone", return_value=self.now + timedelta(minutes=2)):
            app.MiniNotes.check_notifications(window)
        window.refresh_notes.assert_called_once()
        window.tray.showMessage.assert_not_called()

    def test_plain_note_cannot_be_completed(self):
        note = {"id": "plain", "title": "plain"}
        window = self.window([note])
        app.MiniNotes.toggle_task_completion(window, "plain")
        self.assertNotIn("completed", note)
        window.save_notes.assert_not_called()


if __name__ == "__main__":
    unittest.main()
