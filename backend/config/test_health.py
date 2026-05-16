from pathlib import Path

from django.test import TestCase, override_settings

from config.settings import ROOT_DIR, root_relative_path


class HealthCheckTests(TestCase):
    def test_health_check_returns_ok(self):
        response = self.client.get("/api/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_root_relative_path_resolves_relative_values_from_project_root(self):
        db_path = Path(root_relative_path("data/app.sqlite3"))

        self.assertTrue(db_path.is_absolute())
        self.assertEqual(db_path, ROOT_DIR / "data" / "app.sqlite3")


class FrontendIndexTests(TestCase):
    def test_frontend_index_returns_built_app(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<div id="app"></div>')

    @override_settings(FRONTEND_DIST_DIR=Path("__missing_dist__"))
    def test_frontend_index_reports_missing_build(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 503)
        self.assertContains(response, "Frontend build not found", status_code=503)
