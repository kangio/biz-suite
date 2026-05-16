from django.contrib.auth.models import User
from django.test import TestCase


class AuthApiTests(TestCase):
    def test_login_and_me(self):
        user = User.objects.get(username="admin")
        user.set_password("secret123")
        user.save()

        login_response = self.client.post(
            "/api/auth/login/",
            {"username": "admin", "password": "secret123"},
            content_type="application/json",
        )
        self.assertEqual(login_response.status_code, 200)
        self.assertEqual(login_response.json()["username"], "admin")

        me_response = self.client.get("/api/auth/me/")
        self.assertEqual(me_response.status_code, 200)
        self.assertEqual(me_response.json()["username"], "admin")

    def test_admin_can_create_user_account(self):
        admin = User.objects.get(username="admin")
        admin.set_password("secret123")
        admin.save()
        self.client.post(
            "/api/auth/login/",
            {"username": "admin", "password": "secret123"},
            content_type="application/json",
        )

        response = self.client.post(
            "/api/auth/users/",
            {
                "username": "operator",
                "password": "operator123",
                "is_staff": False,
                "is_active": True,
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.filter(username="operator").exists())

    def test_authenticated_user_can_change_own_password(self):
        user = User.objects.get(username="admin")
        user.set_password("secret123")
        user.save()
        self.client.post(
            "/api/auth/login/",
            {"username": "admin", "password": "secret123"},
            content_type="application/json",
        )

        response = self.client.post(
            "/api/auth/change-password/",
            {
                "old_password": "secret123",
                "new_password": "newsecret123",
                "confirm_password": "newsecret123",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.check_password("newsecret123"))
