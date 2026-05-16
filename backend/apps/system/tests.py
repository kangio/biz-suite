
from django.test import TestCase, override_settings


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
