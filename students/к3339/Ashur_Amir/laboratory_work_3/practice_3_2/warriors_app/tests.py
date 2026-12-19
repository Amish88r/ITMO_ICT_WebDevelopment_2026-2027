from rest_framework.test import APITestCase
from .models import Profession, Skill, SkillOfWarrior, Warrior


class WarriorsAPITests(APITestCase):
    def setUp(self):
        self.prof = Profession.objects.create(title="Backend", description="Django & DRF")
        self.skill = Skill.objects.create(title="Python")
        self.warrior = Warrior.objects.create(
            race="d", name="Дмитрий Мартынов", level=66, profession=self.prof
        )
        SkillOfWarrior.objects.create(warrior=self.warrior, skill=self.skill, level=90)

    def test_skills_get_and_post(self):
        resp = self.client.get("/war/skills/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data["Skills"]), 1)

        resp_post = self.client.post("/war/skills/create/", {"title": "SQL"}, format="json")
        self.assertEqual(resp_post.status_code, 201)
        self.assertEqual(Skill.objects.count(), 2)

    def test_warriors_with_professions(self):
        resp = self.client.get("/war/warriors/professions/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data[0]["profession"]["title"], "Backend")

    def test_warriors_with_skills(self):
        resp = self.client.get("/war/warriors/skills/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data[0]["skill"][0]["title"], "Python")

    def test_warrior_detail_update_delete(self):
        resp = self.client.get(f"/war/warriors/{self.warrior.id}/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["profession"]["title"], "Backend")
        self.assertEqual(resp.data["skill"][0]["title"], "Python")

        resp_patch = self.client.patch(
            f"/war/warriors/{self.warrior.id}/update/", {"level": 99}, format="json"
        )
        self.assertEqual(resp_patch.status_code, 200)
        self.warrior.refresh_from_db()
        self.assertEqual(self.warrior.level, 99)

        resp_del = self.client.delete(f"/war/warriors/{self.warrior.id}/delete/")
        self.assertEqual(resp_del.status_code, 204)
        self.assertEqual(Warrior.objects.count(), 0)
