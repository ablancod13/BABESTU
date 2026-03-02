import unittest
from datetime import datetime, timedelta, date

from src.app_logic import (
    Event,
    PickupRecord,
    LabResult,
    SelfSampleResult,
    validate_hospital_code,
    calculate_protection_status,
    should_send_prep_reminder,
    detect_achievements,
    should_alert_refill,
    summarize_last_30_days,
    patient_priority_from_labs,
    faq_chatbot,
)


class TestAppLogic(unittest.TestCase):
    def test_validate_code(self):
        profile = validate_hospital_code("BB003")
        self.assertIsNotNone(profile)
        self.assertIn("HSH", profile["perfil"])

    def test_protection_status_ok(self):
        now = datetime(2026, 1, 30, 10, 0)
        events = [Event("prep", now - timedelta(days=i, minutes=5)) for i in range(30)]
        self.assertEqual(calculate_protection_status(events, now), "PROTEGIDO")

    def test_protection_status_risk_when_missing_day(self):
        now = datetime(2026, 1, 30, 10, 0)
        events = [Event("prep", now - timedelta(days=i)) for i in range(29)]
        self.assertEqual(calculate_protection_status(events, now), "En Riesgo")

    def test_prep_reminder(self):
        now = datetime(2026, 2, 1, 12, 30)
        events = [
            Event("prep", datetime(2026, 1, 31, 9, 0)),
            Event("prep", datetime(2026, 1, 30, 9, 15)),
            Event("prep", datetime(2026, 1, 29, 8, 45)),
        ]
        self.assertTrue(should_send_prep_reminder(events, now))

    def test_achievements_drug_warning(self):
        base = datetime(2026, 1, 10, 9, 0)
        events = [Event("ghb", base - timedelta(days=i)) for i in range(4)]
        got = detect_achievements(events)
        self.assertTrue(any("Ojo" in x for x in got))

    def test_refill_alert(self):
        today = date(2026, 1, 10)
        pickups = [PickupRecord(date(2026, 1, 1), 10)]
        prep_events = [Event("prep", datetime(2026, 1, 1, 9, 0)) for _ in range(5)]
        self.assertTrue(should_alert_refill(pickups, prep_events, today))

    def test_summary(self):
        now = datetime(2026, 1, 30, 10, 0)
        events = [Event("prep", now - timedelta(days=i)) for i in range(15)]
        events += [Event("sex_risk", now - timedelta(days=1)), Event("ghb", now - timedelta(days=2))]
        summary = summarize_last_30_days(events, now)
        self.assertEqual(summary["prep_adherence_30d_pct"], 50.0)
        self.assertEqual(summary["sex_encounters"]["risk"], 1)

    def test_patient_priority(self):
        labs = [LabResult("ALT", 50, 0, 40)]
        samples = [SelfSampleResult("orina", "negativo")]
        self.assertEqual(patient_priority_from_labs(labs, samples), "ambar")

        samples_red = [SelfSampleResult("rectal", "positivo")]
        self.assertEqual(patient_priority_from_labs(labs, samples_red), "rojo")

    def test_faq(self):
        ans = faq_chatbot("¿Qué es PrEP?")
        self.assertIn("medicación preventiva", ans)


if __name__ == "__main__":
    unittest.main()
