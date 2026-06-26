import unittest

from storage import create_application, delete_application, list_applications, update_application


class StorageTest(unittest.TestCase):
    def test_create_update_delete_application(self) -> None:
        with self.subTest("create, update, delete"):
            import tempfile
            from pathlib import Path

            with tempfile.TemporaryDirectory() as tmp_dir:
                db_path = Path(tmp_dir) / "applications.db"

                application_id = create_application(
                    {
                        "company": "示例公司",
                        "position": "算法工程师",
                        "recruitment_batch": "提前批",
                        "applied_date": "2026-06-26",
                        "application_link": "https://jobs.example.com/apply",
                        "status": "进行中",
                        "stage": "一面",
                        "written_test": "笔试包含编程题。",
                        "interview_round": "第 1 轮",
                        "interview_date": "2026-06-30",
                        "experience": "主要问项目。",
                        "termination_reason": "",
                        "notes": "重点复盘。",
                    },
                    db_path,
                )

                rows = list_applications(db_path)
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0]["id"], application_id)
                self.assertEqual(rows[0]["company"], "示例公司")
                self.assertEqual(rows[0]["recruitment_batch"], "提前批")
                self.assertEqual(rows[0]["stage"], "一面")
                self.assertEqual(rows[0]["application_link"], "https://jobs.example.com/apply")

                update_application(
                    application_id,
                    {
                        "company": "示例公司",
                        "position": "算法工程师",
                        "recruitment_batch": "正式批",
                        "applied_date": "2026-06-26",
                        "application_link": "示例招聘公众号",
                        "status": "已终止",
                        "stage": "自定义终止阶段",
                        "written_test": "笔试包含编程题。",
                        "interview_round": "第 2 轮",
                        "interview_date": "2026-07-03",
                        "experience": "补充二面复盘。",
                        "termination_reason": "流程结束。",
                        "notes": "下次优化表达。",
                    },
                    db_path,
                )

                rows = list_applications(db_path)
                self.assertEqual(rows[0]["status"], "已终止")
                self.assertEqual(rows[0]["recruitment_batch"], "正式批")
                self.assertEqual(rows[0]["stage"], "自定义终止阶段")
                self.assertEqual(rows[0]["application_link"], "示例招聘公众号")
                self.assertEqual(rows[0]["termination_reason"], "流程结束。")

                delete_application(application_id, db_path)
                self.assertEqual(list_applications(db_path), [])


if __name__ == "__main__":
    unittest.main()
