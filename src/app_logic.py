from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, date
from statistics import mean
from typing import Dict, List, Optional, Tuple
import unicodedata


VALID_CODES = {
    "BB003": {
        "perfil": "HSH de 34 años",
        "prep_pep_previas": "Nunca PrEP ni PEP previas",
        "chemsex": "Consume Chemsex ocasionalmente",
    }
}

EVENT_PREP = "prep"
DRUG_EVENTS = {
    "chemsex",
    "iv_drug",
    "meth",
    "ghb",
    "mephedrone",
    "cocaine",
    "popper",
    "ketamine",
    "slamming",
}


@dataclass
class Event:
    event_type: str
    timestamp: datetime


@dataclass
class LabResult:
    parameter: str
    value: float
    normal_min: float
    normal_max: float


@dataclass
class SelfSampleResult:
    sample_type: str  # orina, rectal, faringeo
    result: str       # negativo / positivo / otro


@dataclass
class PickupRecord:
    picked_at: date
    pills_given: int


def validate_hospital_code(code: str) -> Optional[Dict[str, str]]:
    return VALID_CODES.get(code)


def calculate_protection_status(events: List[Event], now: datetime) -> str:
    """
    PROTEGIDO si en los últimos 30 días hay toma diaria de PrEP
    y cada toma está dentro de +/-4 horas de la hora media.
    """
    start = now - timedelta(days=30)
    prep_events = [e for e in events if e.event_type == EVENT_PREP and e.timestamp >= start]
    if not prep_events:
        return "En Riesgo"

    day_to_times: Dict[date, List[datetime]] = {}
    for ev in prep_events:
        day_to_times.setdefault(ev.timestamp.date(), []).append(ev.timestamp)

    # Requiere registro diario de los últimos 30 días
    expected_days = {(now - timedelta(days=i)).date() for i in range(30)}
    if not expected_days.issubset(set(day_to_times.keys())):
        return "En Riesgo"

    # Para cada día usamos la primera toma registrada
    first_dose_minutes = []
    for d in sorted(expected_days):
        first_event = sorted(day_to_times[d])[0]
        first_dose_minutes.append(first_event.hour * 60 + first_event.minute)

    avg_minutes = mean(first_dose_minutes)
    allowed_delta = 4 * 60
    if any(abs(minutes - avg_minutes) > allowed_delta for minutes in first_dose_minutes):
        return "En Riesgo"

    return "PROTEGIDO"


def average_last_3_prep_minutes(events: List[Event], now: datetime) -> Optional[float]:
    prep_events = [e for e in events if e.event_type == EVENT_PREP and e.timestamp <= now]
    if not prep_events:
        return None

    # última toma por día
    day_last: Dict[date, datetime] = {}
    for ev in prep_events:
        d = ev.timestamp.date()
        if d not in day_last or ev.timestamp > day_last[d]:
            day_last[d] = ev.timestamp

    last_three_days = sorted(day_last.keys(), reverse=True)[:3]
    if len(last_three_days) < 3:
        return None

    mins = [day_last[d].hour * 60 + day_last[d].minute for d in last_three_days]
    return mean(mins)


def should_send_prep_reminder(events: List[Event], now: datetime) -> bool:
    avg = average_last_3_prep_minutes(events, now)
    if avg is None:
        return False
    now_minutes = now.hour * 60 + now.minute
    return now_minutes > (avg + 60)


def consecutive_days_in_schedule(events: List[Event], tolerance_hours: int = 4) -> int:
    prep_events = [e for e in events if e.event_type == EVENT_PREP]
    if not prep_events:
        return 0

    day_first: Dict[date, datetime] = {}
    for ev in prep_events:
        d = ev.timestamp.date()
        if d not in day_first or ev.timestamp < day_first[d]:
            day_first[d] = ev.timestamp

    sorted_days = sorted(day_first.keys())
    first_minutes = [day_first[d].hour * 60 + day_first[d].minute for d in sorted_days]
    avg_minutes = mean(first_minutes)

    streak = 0
    for i in range(len(sorted_days) - 1, -1, -1):
        day_ok = abs((day_first[sorted_days[i]].hour * 60 + day_first[sorted_days[i]].minute) - avg_minutes) <= tolerance_hours * 60
        if not day_ok:
            break
        if i < len(sorted_days) - 1 and (sorted_days[i + 1] - sorted_days[i]).days != 1:
            break
        streak += 1
    return streak


def detect_achievements(events: List[Event]) -> List[str]:
    achievements = []
    streak = consecutive_days_in_schedule(events)

    prep_messages = {
        3: "Le vas cogiendo el ritmo",
        7: "Eres un crack! Te cuidas a ti y a los demás",
        30: "Felicidades estas protegido",
        60: "Necesitamos más como tú, enhorabuena",
        90: "Te han dicho que eres de lo mejor?. Continúa así",
        180: "Gracias por cuidar de ti y todos",
        360: "Menudo año más guay y todo gracias a ti",
    }
    for days, msg in prep_messages.items():
        if streak >= days:
            achievements.append(msg)

    drug_days = {e.timestamp.date() for e in events if e.event_type in DRUG_EVENTS}
    if len(drug_days) > 3:
        achievements.append(
            "Ojo, a ver si te estas pasando con eso. Por qué no consultas a tu médico o te tomas un descanso de drogas"
        )

    return achievements


def pills_remaining(pickups: List[PickupRecord], prep_events: List[Event], today: date) -> int:
    total_given = sum(p.pills_given for p in pickups)
    total_used = sum(1 for e in prep_events if e.event_type == EVENT_PREP and e.timestamp.date() <= today)
    return max(total_given - total_used, 0)


def should_alert_refill(pickups: List[PickupRecord], prep_events: List[Event], today: date) -> bool:
    return pills_remaining(pickups, prep_events, today) < 7


def summarize_last_30_days(events: List[Event], now: datetime) -> Dict[str, object]:
    start = now - timedelta(days=30)
    window = [e for e in events if e.timestamp >= start]
    prep_days = {e.timestamp.date() for e in window if e.event_type == EVENT_PREP}

    substance_count: Dict[str, int] = {}
    sex_encounters = {"protected": 0, "risk": 0}

    for ev in window:
        if ev.event_type in DRUG_EVENTS:
            substance_count[ev.event_type] = substance_count.get(ev.event_type, 0) + 1
        elif ev.event_type == "sex_protected":
            sex_encounters["protected"] += 1
        elif ev.event_type == "sex_risk":
            sex_encounters["risk"] += 1

    adherence = round((len(prep_days) / 30) * 100, 1)
    return {
        "prep_adherence_30d_pct": adherence,
        "substance_count": substance_count,
        "sex_encounters": sex_encounters,
    }


def patient_priority_from_labs(labs: List[LabResult], samples: List[SelfSampleResult]) -> str:
    if any(s.result.lower() != "negativo" for s in samples):
        return "rojo"

    out_of_range = any(not (l.normal_min <= l.value <= l.normal_max) for l in labs)
    if out_of_range:
        return "ambar"

    return "normal"


FAQ_KB = {
    "que es prep": "La PrEP es una medicación preventiva frente al VIH cuando se toma correctamente.",
    "que hago si olvido una dosis": "Tómala lo antes posible y vuelve a tu horario habitual al día siguiente.",
    "donde pedir ayuda": "Puedes contactar con tu hospital de referencia y ONG comunitarias especializadas en salud sexual.",
}


def _normalize_text(value: str) -> str:
    norm = unicodedata.normalize("NFD", value.lower())
    norm = "".join(ch for ch in norm if unicodedata.category(ch) != "Mn")
    return norm


def faq_chatbot(question: str) -> str:
    q = _normalize_text(question.strip())
    for key, answer in FAQ_KB.items():
        if _normalize_text(key) in q:
            return answer
    return "No tengo esa respuesta en la FAQ local. Consulta al equipo médico desde la app."
