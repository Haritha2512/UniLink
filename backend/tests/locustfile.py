import random
from locust import HttpUser, task, between


class StudentUserBehavior(HttpUser):
    wait_time = between(1, 3)
    token = None
    headers = {}

    def on_start(self):
        """Simulate student registration and login sequence."""
        email = f"loadtest_{random.randint(1000, 9999)}@saveetha.com"
        password = "TestPassword123"

        # Register
        self.client.post("/api/v1/auth/register", json={
            "name": "Load Test Student",
            "email": email,
            "password": password
        })

        # Login simulation
        res = self.client.post("/api/v1/auth/login", json={
            "email": email,
            "password": password
        })

        if res.status_code == 200:
            self.token = res.json().get("tokens", {}).get("access_token")
            if self.token:
                self.headers = {"Authorization": f"Bearer {self.token}"}

    @task(3)
    def view_dashboard(self):
        if self.headers:
            self.client.get("/api/v1/profile/me", headers=self.headers)

    @task(2)
    def search_study_partners(self):
        if self.headers:
            depts = ["Computer Science", "Information Technology", "Biomedical", "Mechanical"]
            dept = random.choice(depts)
            self.client.get(f"/api/v1/partners/search?department={dept}", headers=self.headers)

    @task(2)
    def browse_marketplace(self):
        if self.headers:
            self.client.get("/api/v1/marketplace/list", headers=self.headers)

    @task(2)
    def check_events(self):
        if self.headers:
            self.client.get("/api/v1/events/list", headers=self.headers)

    @task(1)
    def list_conversations(self):
        if self.headers:
            self.client.get("/api/v1/chat/conversations", headers=self.headers)
