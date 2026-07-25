import tempfile
import unittest
from pathlib import Path

import app.models.session as sessions


class SessionStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_path = sessions.DB_PATH
        sessions.DB_PATH = Path(self.temp_dir.name) / "sessions.db"
        sessions.init_db()

    def tearDown(self) -> None:
        sessions.DB_PATH = self.original_path
        self.temp_dir.cleanup()

    def test_session_lifecycle(self) -> None:
        created = sessions.create_session(
            sessions.SessionCreate(user_id="user-1", biz_type="diet", name="新对话")
        )
        self.assertEqual(sessions.get_session(created.thread_id), created)
        self.assertEqual(len(sessions.get_sessions(user_id="user-1")), 1)

        sessions.rename_session(created.thread_id, "  西红柿   鸡蛋  ")
        renamed = sessions.get_session(created.thread_id)
        self.assertIsNotNone(renamed)
        self.assertEqual(renamed.name, "西红柿 鸡蛋")

        self.assertTrue(sessions.delete_session(created.thread_id))
        self.assertIsNone(sessions.get_session(created.thread_id))
        self.assertFalse(sessions.delete_session(created.thread_id))

    def test_filters_do_not_mix_users_or_business_types(self) -> None:
        sessions.create_session(
            sessions.SessionCreate(user_id="a", biz_type="diet", name="A")
        )
        sessions.create_session(
            sessions.SessionCreate(user_id="a", biz_type="email", name="B")
        )
        sessions.create_session(
            sessions.SessionCreate(user_id="b", biz_type="diet", name="C")
        )

        result = sessions.get_sessions(user_id="a", biz_type="diet")
        self.assertEqual([item.name for item in result], ["A"])


if __name__ == "__main__":
    unittest.main()
