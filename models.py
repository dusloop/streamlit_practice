"""Transparent teaching models; outputs are assumptions, not project measurements."""

import hashlib
import math
from collections.abc import Mapping


def _finite(value, name, minimum=None, maximum=None):
    if isinstance(value, bool):
        raise ValueError(f"{name}: 숫자를 입력하세요.")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name}: 유한한 숫자를 입력하세요.") from exc
    if not math.isfinite(number):
        raise ValueError(f"{name}: 유한한 숫자를 입력하세요.")
    if minimum is not None and number < minimum:
        raise ValueError(f"{name}: {minimum} 이상이어야 합니다.")
    if maximum is not None and number > maximum:
        raise ValueError(f"{name}: {maximum} 이하여야 합니다.")
    return number


def _finite_results(values):
    if not all(math.isfinite(v) for v in values.values()):
        raise ValueError("계산 범위를 초과했습니다. 더 작은 값을 입력하세요.")
    return values


def energy_estimate(steps, energy_per_step_j, efficiency_percent, minutes):
    """Return energy and mean power over the specified walking duration.

    `energy_per_step_j` is mechanically available energy supplied as an
    assumption. It is not obtained from impulse or the wearer's body mass.
    Efficiency is one combined 0–100 percent conversion/storage assumption.
    """
    steps = _finite(steps, "걸음 수", 0)
    if not steps.is_integer():
        raise ValueError("걸음 수: 정수를 입력하세요.")
    per_step = _finite(energy_per_step_j, "걸음당 에너지", 0)
    efficiency = _finite(efficiency_percent, "효율", 0, 100) / 100
    duration = _finite(minutes, "보행 시간", 0)
    if duration == 0:
        raise ValueError("보행 시간: 0보다 커야 합니다.")
    mechanical = steps * per_step
    electrical = mechanical * efficiency
    return _finite_results({
        "mechanical_j": mechanical,
        "electrical_j": electrical,
        "electrical_wh": electrical / 3600,
        "average_power_w": electrical / duration / 60,
    })


def impulse_estimate(mass_kg, initial_velocity_m_s, final_velocity_m_s, contact_time_s):
    """One-dimensional impulse of the same constant-mass system.

    Average force is net force along the chosen positive direction, not
    necessarily the shoe's contact force. No electricity estimate is made.
    """
    mass = _finite(mass_kg, "질량", 0)
    if mass == 0:
        raise ValueError("질량: 0보다 커야 합니다.")
    initial = _finite(initial_velocity_m_s, "처음 속도")
    final = _finite(final_velocity_m_s, "나중 속도")
    duration = _finite(contact_time_s, "시간 간격", 0)
    if duration == 0:
        raise ValueError("시간 간격: 0보다 커야 합니다.")
    change = final - initial
    impulse = mass * change
    return _finite_results({
        "delta_velocity_m_s": change,
        "impulse_ns": impulse,
        "average_force_n": impulse / duration,
    })


def weighted_design_score(ratings: Mapping, weights: Mapping):
    """Return a weighted 0–5 judgement score, never a measured performance score."""
    if not isinstance(ratings, Mapping) or not isinstance(weights, Mapping):
        raise ValueError("평점과 중요도는 항목별 값으로 입력하세요.")
    if not ratings or set(ratings) != set(weights):
        raise ValueError("평점과 중요도의 항목이 일치하고 비어 있지 않아야 합니다.")
    rs = {k: _finite(v, "평점", 0, 5) for k, v in ratings.items()}
    ws = {k: _finite(v, "중요도", 0) for k, v in weights.items()}
    scale = max(ws.values())
    if scale == 0:
        raise ValueError("중요도가 0보다 큰 항목이 하나 이상 필요합니다.")
    # Scaling avoids overflow while preserving the weighted mean.
    normalized = {k: value / scale for k, value in ws.items()}
    return math.fsum(rs[k] * normalized[k] for k in rs) / math.fsum(normalized.values())


def sha256_text(text):
    """Hash UTF-8 text. A digest is not encryption or sender authentication."""
    if not isinstance(text, str):
        raise ValueError("문자열을 입력하세요.")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
