import unittest

from app import analyze, clean, find_skills


class SkillDetectionTests(unittest.TestCase):
    def test_detects_common_aliases(self):
        found = find_skills("Built APIs with Python, JS, React and PostgreSQL.")
        self.assertIn("Python", found)
        self.assertIn("JavaScript", found)
        self.assertIn("React", found)
        self.assertIn("SQL", found)

    def test_java_does_not_match_javascript(self):
        found = find_skills("I build applications using JavaScript.")
        self.assertIn("JavaScript", found)
        self.assertNotIn("Java", found)

    def test_bare_api_does_not_create_rest_skill(self):
        self.assertNotIn("REST APIs", find_skills("Worked with an API."))

    def test_clean_handles_empty_input(self):
        self.assertEqual(clean(""), "")


class AnalysisTests(unittest.TestCase):
    def test_analysis_returns_bounded_score_and_skill_groups(self):
        result = analyze(
            "Python Flask SQL Git built a web application with REST API integration.",
            "We need Python, Flask, SQL, Docker and Git experience to build web services.",
        )
        self.assertGreaterEqual(result["score"], 0)
        self.assertLessEqual(result["score"], 100)
        self.assertIn("Docker", result["missing"])
        self.assertIn("Python", result["matched"])
        self.assertIn("score_note", result)

    def test_no_detected_job_skills_uses_similarity_fallback(self):
        result = analyze(
            "I designed and built a useful web application for students.",
            "Seeking someone to design and build a useful web application.",
        )
        self.assertEqual(result["job_skill_count"], 0)
        self.assertGreaterEqual(result["score"], 0)
        self.assertLessEqual(result["score"], 100)

    def test_stopword_only_text_does_not_crash(self):
        result = analyze("the and is", "the and is")
        self.assertGreaterEqual(result["score"], 0)
        self.assertLessEqual(result["score"], 100)


if __name__ == "__main__":
    unittest.main()
