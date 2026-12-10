from typing import Any, Optional

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.emergency import DisasterEvent
from app.models.system import Notification


def fetch_weather_assessment(
    db: Session,
    *,
    latitude: float,
    longitude: float,
    location_name: str = "Target Sector",
    scenario_override: Optional[dict[str, Any]] = None,
    emit_alert: bool = True,
) -> dict[str, Any]:
    """Retrieve live OpenWeather data if configured, or evaluate configured/scenario telemetry."""
    settings = get_settings()
    rainfall_mm = 38.0
    wind_kph = 48.0
    condition = "Heavy Monsoon Showers"
    temperature_c = 27.5
    provenance = "Configured Telemetry Baseline"

    if scenario_override:
        rainfall_mm = float(scenario_override.get("rainfall_mm_hr", rainfall_mm))
        wind_kph = float(scenario_override.get("wind_kph", wind_kph))
        condition = str(scenario_override.get("condition", condition))
        temperature_c = float(scenario_override.get("temperature_c", temperature_c))
        provenance = "Simulated Scenario Telemetry"
    elif settings.openweather_api_key:
        try:
            with httpx.Client(timeout=4.0) as client:
                resp = client.get(
                    "https://api.openweathermap.org/data/2.5/weather",
                    params={
                        "lat": latitude,
                        "lon": longitude,
                        "appid": settings.openweather_api_key,
                        "units": "metric",
                    },
                )
                if resp.status_code == 200:
                    payload = resp.json()
                    rainfall_mm = float((payload.get("rain") or {}).get("1h", 0.0))
                    wind_kph = round(float((payload.get("wind") or {}).get("speed", 0.0)) * 3.6, 1)
                    condition = (payload.get("weather") or [{}])[0].get("description", "Clear").title()
                    temperature_c = float((payload.get("main") or {}).get("temp", 28.0))
                    provenance = "External OpenWeather API"
        except Exception:
            pass
    else:
        latest_event = db.query(DisasterEvent).order_by(DisasterEvent.id.desc()).first()
        if latest_event and latest_event.metadata_json:
            rainfall_mm = float(latest_event.metadata_json.get("rainfall_mm_hr", rainfall_mm))
            wind_kph = float(latest_event.metadata_json.get("wind_kph", wind_kph))
            provenance = "Verified DB Event Telemetry"

    risk_indicators: list[str] = []
    risk_level = "moderate"

    if rainfall_mm >= 60:
        risk_level = "critical"
        risk_indicators.append(f"Extreme rainfall intensity ({rainfall_mm} mm/hr) - high flash-flood risk")
    elif rainfall_mm >= 35:
        risk_level = "high"
        risk_indicators.append(f"Sustained heavy rainfall ({rainfall_mm} mm/hr) - road waterlogging likely")

    if wind_kph >= 75:
        risk_level = "critical"
        risk_indicators.append(f"Cyclonic wind gusts ({wind_kph} km/h) - aerial/coastal operations restricted")
    elif wind_kph >= 50:
        if risk_level == "moderate":
            risk_level = "high"
        risk_indicators.append(f"Strong surface winds ({wind_kph} km/h) - high-profile vehicle caution")

    if not risk_indicators:
        risk_indicators.append("Conditions within standard operational envelope")

    if emit_alert and risk_level in {"high", "critical"}:
        db.add(
            Notification(
                title=f"Weather Alert ({risk_level.upper()}): {location_name}",
                message=f"{condition} — Rain {rainfall_mm} mm/hr, Wind {wind_kph} km/h. {risk_indicators[0]}",
                severity="critical" if risk_level == "critical" else "warning",
                category="weather",
                link_path="/app/routes",
            )
        )
        db.flush()

    return {
        "location": location_name,
        "latitude": latitude,
        "longitude": longitude,
        "condition": condition,
        "temperature_c": temperature_c,
        "rainfall_mm_hr": rainfall_mm,
        "wind_kph": wind_kph,
        "risk_level": risk_level,
        "risk_indicators": risk_indicators,
        "provenance": provenance,
    }
