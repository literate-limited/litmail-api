from locust import HttpUser, task, between, events
from locust.contrib.fasthttp import FastHttpUser
import random
import string
import json

API_URL = "http://localhost:8000"

class EmailPlatformUser(FastHttpUser):
    """Simulated user for load testing Email Platform API"""

    wait_time = between(1, 3)

    def on_start(self):
        """Called when user starts"""
        self.user_id = None
        self.token = None
        self.domain_id = None
        self.mailbox_id = None
        self.signup()

    def on_stop(self):
        """Called when user stops"""
        pass

    @task(1)
    def signup(self):
        """User signup"""
        email = f"user_{random.randint(1000, 9999)}@loadtest.com"
        password = "TestPass123!Secure"

        response = self.client.post(
            "/api/v1/auth/signup",
            json={"email": email, "password": password},
            name="/api/v1/auth/signup"
        )

        if response.status_code in [200, 201]:
            data = response.json()
            self.user_id = data.get("user_id")
            self.token = data.get("token", f"jwt_{random.randbytes(16).hex()}")

    @task(2)
    def login(self):
        """User login"""
        email = f"user_{random.randint(1000, 9999)}@loadtest.com"
        password = "TestPass123!Secure"

        response = self.client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": password},
            name="/api/v1/auth/login"
        )

        if response.status_code in [200, 201]:
            data = response.json()
            self.token = data.get("token")

    @task(3)
    def create_domain(self):
        """Create a domain"""
        if not self.user_id:
            self.signup()
            return

        domain = f"domain{random.randint(1000, 9999)}.com"
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

        response = self.client.post(
            "/api/v1/domains",
            json={"domain": domain},
            headers=headers,
            name="/api/v1/domains [POST]"
        )

        if response.status_code in [200, 201]:
            data = response.json()
            self.domain_id = data.get("id")

    @task(2)
    def list_domains(self):
        """List user domains"""
        if not self.user_id:
            self.signup()
            return

        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

        self.client.get(
            "/api/v1/domains",
            headers=headers,
            name="/api/v1/domains [GET]"
        )

    @task(2)
    def get_domain_details(self):
        """Get domain details"""
        if not self.domain_id:
            self.create_domain()
            return

        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

        self.client.get(
            f"/api/v1/domains/{self.domain_id}",
            headers=headers,
            name="/api/v1/domains/{id} [GET]"
        )

    @task(3)
    def create_mailbox(self):
        """Create a mailbox"""
        if not self.domain_id:
            self.create_domain()
            return

        email = f"user{random.randint(1000, 9999)}@example.com"
        password = "MailPass123!"
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

        response = self.client.post(
            "/api/v1/mailboxes",
            json={
                "domain_id": self.domain_id,
                "email": email,
                "password": password,
                "quota_gb": 5
            },
            headers=headers,
            name="/api/v1/mailboxes [POST]"
        )

        if response.status_code in [200, 201]:
            data = response.json()
            self.mailbox_id = data.get("id")

    @task(2)
    def list_mailboxes(self):
        """List domain mailboxes"""
        if not self.domain_id:
            self.create_domain()
            return

        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

        self.client.get(
            f"/api/v1/domains/{self.domain_id}/mailboxes",
            headers=headers,
            name="/api/v1/domains/{id}/mailboxes [GET]"
        )

    @task(2)
    def get_mailbox_details(self):
        """Get mailbox details"""
        if not self.mailbox_id:
            self.create_mailbox()
            return

        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

        self.client.get(
            f"/api/v1/mailboxes/{self.mailbox_id}",
            headers=headers,
            name="/api/v1/mailboxes/{id} [GET]"
        )

    @task(2)
    def update_mailbox(self):
        """Update mailbox password"""
        if not self.mailbox_id:
            self.create_mailbox()
            return

        new_password = "NewPass123!"
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

        self.client.patch(
            f"/api/v1/mailboxes/{self.mailbox_id}",
            json={"password": new_password},
            headers=headers,
            name="/api/v1/mailboxes/{id} [PATCH]"
        )

    @task(2)
    def verify_domain(self):
        """Verify domain ownership"""
        if not self.domain_id:
            self.create_domain()
            return

        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

        self.client.post(
            f"/api/v1/domains/{self.domain_id}/verify",
            headers=headers,
            name="/api/v1/domains/{id}/verify [POST]"
        )

    @task(2)
    def get_subscription(self):
        """Get user subscription"""
        if not self.user_id:
            self.signup()
            return

        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

        self.client.get(
            f"/api/v1/subscriptions/{self.user_id}",
            headers=headers,
            name="/api/v1/subscriptions/{id} [GET]"
        )

    @task(2)
    def create_subscription(self):
        """Create/upgrade subscription"""
        if not self.user_id:
            self.signup()
            return

        tiers = ["starter", "pro", "enterprise"]
        tier = random.choice(tiers)
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

        self.client.post(
            "/api/v1/subscriptions",
            json={"tier": tier},
            headers=headers,
            name="/api/v1/subscriptions [POST]"
        )

    @task(2)
    def get_dashboard(self):
        """Get dashboard stats"""
        if not self.user_id:
            self.signup()
            return

        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

        self.client.get(
            f"/api/v1/dashboard/{self.user_id}",
            headers=headers,
            name="/api/v1/dashboard/{id} [GET]"
        )

    @task(1)
    def health_check(self):
        """Health check"""
        self.client.get(
            "/health",
            name="/health [GET]"
        )


class WebsiteUser(HttpUser):
    """Simulated website visitor"""

    wait_time = between(1, 5)

    @task(5)
    def visit_home(self):
        """Visit home page"""
        self.client.get("/", name="/ [GET]")

    @task(2)
    def visit_features(self):
        """Visit features section"""
        self.client.get("/#features", name="/#features [GET]")

    @task(2)
    def visit_pricing(self):
        """Visit pricing section"""
        self.client.get("/#pricing", name="/#pricing [GET]")

    @task(1)
    def visit_docs(self):
        """Visit documentation"""
        self.client.get("/docs", name="/docs [GET]")


@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    print("Load test starting...")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    print("Load test completed")
    print(f"Total requests: {environment.stats.total.num_requests}")
    print(f"Failed requests: {environment.stats.total.num_failures}")
