import tempfile
import unittest
from pathlib import Path

import backend


class BackendTest(unittest.TestCase):
    def test_application_crud_api(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            backend.DEFAULT_DB_PATH = Path(tmp_dir) / "applications.db"

            self.assertEqual(backend.health(), {"status": "ok"})

            payload = backend.ApplicationIn(
                company="后端测试公司",
                position="后端开发工程师",
                recruitmentBatch="提前批",
                appliedDate="2026-06-26",
                applicationLink="https://jobs.example.com/backend",
                status="进行中",
                stage="笔试",
                writtenTest="SQL 和算法。",
                interviewRound="",
                interviewDate="",
                experience="",
                terminationReason="",
                notes="API 测试。",
            )

            created = backend.create(payload)
            self.assertEqual(created["company"], "后端测试公司")
            self.assertEqual(created["recruitmentBatch"], "提前批")
            self.assertEqual(created["stage"], "笔试")
            self.assertEqual(created["applicationLink"], "https://jobs.example.com/backend")

            application_id = created["id"]
            updated = backend.update(
                application_id,
                backend.ApplicationIn(
                    **{
                        **payload.model_dump(by_alias=True),
                        "recruitmentBatch": "正式批",
                        "status": "已终止",
                        "stage": "自定义阶段",
                    }
                ),
            )
            self.assertEqual(updated["status"], "已终止")
            self.assertEqual(updated["recruitmentBatch"], "正式批")
            self.assertEqual(updated["stage"], "自定义阶段")

            listed = backend.applications()
            self.assertEqual(len(listed), 1)

            deleted = backend.delete(application_id)
            self.assertEqual(deleted.status_code, 204)
            self.assertEqual(backend.applications(), [])


if __name__ == "__main__":
    unittest.main()
