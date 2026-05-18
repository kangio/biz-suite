
import shutil
import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from .models import BackupRecord, SystemSetting


class AppConfigTests(TestCase):
    @override_settings(
        BIZSUITE_APP_NAME="BizSuite",
        BIZSUITE_APP_TITLE="企业经营管理平台",
        BIZSUITE_COMPANY_NAME="示例公司",
        BIZSUITE_APP_VERSION="9.9.9",
    )
    def test_app_config_returns_public_runtime_config(self):
        response = self.client.get("/api/system/app-config/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "app_name": "BizSuite",
                "app_title": "企业经营管理平台",
                "company_name": "示例公司",
                "version": "9.9.9",
            },
        )

    @override_settings(BIZSUITE_COMPANY_NAME="示例公司")
    def test_app_config_uses_initialized_company_name(self):
        SystemSetting.objects.create(key="company_name", value="初始化公司")

        response = self.client.get("/api/system/app-config/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["company_name"], "初始化公司")


class SetupTests(TestCase):
    def test_setup_status_is_false_before_initialization(self):
        response = self.client.get("/api/system/setup-status/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"initialized": False})

    def test_setup_creates_fixed_admin_and_company_setting(self):
        response = self.client.post(
            "/api/system/setup/",
            {
                "company_name": "测试公司",
                "app_title": "业务系统",
                "password": "secret123",
                "confirm_password": "secret123",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        admin = get_user_model().objects.get(username="admin")
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.check_password("secret123"))
        self.assertEqual(
            SystemSetting.objects.get(key="company_name").value,
            "测试公司",
        )
        self.assertEqual(
            SystemSetting.objects.get(key="setup_completed").value,
            "1",
        )


class BackupTests(TestCase):
    def setUp(self):
        self.backup_dir = Path(tempfile.mkdtemp())
        self.user = get_user_model().objects.create_user(
            username="backup-user",
            password="secret123",
        )
        self.client.force_login(self.user)

    def tearDown(self):
        shutil.rmtree(self.backup_dir, ignore_errors=True)

    def test_create_backup_writes_file_and_record(self):
        with override_settings(BACKUP_ROOT=self.backup_dir):
            response = self.client.post("/api/system/backups/")

        self.assertEqual(response.status_code, 201)
        record = BackupRecord.objects.get()
        self.assertEqual(record.status, BackupRecord.Status.SUCCESS)
        self.assertEqual(record.operator, self.user)
        self.assertGreater(record.file_size, 0)
        self.assertTrue((Path.cwd() / record.file_path).exists())

    def test_create_backup_requires_login(self):
        self.client.logout()

        response = self.client.post("/api/system/backups/")

        self.assertEqual(response.status_code, 401)

    def test_system_status_returns_latest_backup(self):
        BackupRecord.objects.create(
            backup_type=BackupRecord.BackupType.MANUAL,
            status=BackupRecord.Status.SUCCESS,
            file_path="data/backups/app_test.sqlite3",
            file_size=128,
        )

        response = self.client.get("/api/system/status/")

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["database"], "sqlite")
        self.assertEqual(payload["service"], "local")
        self.assertEqual(payload["latest_success_backup"]["file_size"], 128)
