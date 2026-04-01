"""Shared Nanoleaf API client used by all scripts in this workspace."""

from __future__ import annotations

import logging
import time
from typing import Any

import requests

from nanoleaf_config import NanoleafConfig


LOGGER = logging.getLogger(__name__)


class NanoleafClient:
    def __init__(self, config: NanoleafConfig):
        self.config = config

    def _request(self, method: str, path: str, json_payload: dict[str, Any] | None = None) -> requests.Response:
        url = f"{self.config.auth_base_url}{path}"
        last_exception: requests.exceptions.RequestException | None = None

        for attempt in range(1, self.config.retry_attempts + 1):
            try:
                response = requests.request(
                    method,
                    url,
                    json=json_payload,
                    timeout=self.config.timeout_seconds,
                )
                response.raise_for_status()
                return response
            except requests.exceptions.RequestException as exc:
                last_exception = exc
                LOGGER.debug(
                    "Request failed (%s %s) attempt %s/%s: %s",
                    method,
                    path,
                    attempt,
                    self.config.retry_attempts,
                    exc,
                )
                if attempt < self.config.retry_attempts:
                    sleep_seconds = self.config.retry_backoff_seconds * attempt
                    time.sleep(sleep_seconds)

        if last_exception:
            raise last_exception
        raise RuntimeError("Request failed unexpectedly without an exception.")

    def get_controller_info(self) -> dict[str, Any]:
        return self._request("GET", "").json()

    def put_state(self, payload: dict[str, Any]) -> None:
        self._request("PUT", "/state", json_payload=payload)

    def power_on(self) -> None:
        self.put_state({"on": {"value": True}})

    def power_off(self) -> None:
        self.put_state({"on": {"value": False}})

    def set_brightness(self, level: int) -> None:
        level = max(0, min(100, level))
        self.put_state({"brightness": {"value": level}})

    def set_color(self, hue: int, sat: int = 100, brightness: int = 50) -> None:
        payload = {
            "hue": {"value": max(0, min(360, hue))},
            "sat": {"value": max(0, min(100, sat))},
            "brightness": {"value": max(0, min(100, brightness))},
        }
        self.put_state(payload)

    def list_effects(self) -> list[str]:
        return self._request("GET", "/effects/effectsList").json()

    def set_effect(self, name: str) -> None:
        self._request("PUT", "/effects", json_payload={"select": name})

    def get_panel_layout(self) -> list[dict[str, Any]]:
        data = self.get_controller_info()
        return data.get("panelLayout", {}).get("layout", {}).get("positionData", [])

    def get_panel_ids(self) -> list[int]:
        panel_ids: list[int] = []
        for panel in self.get_panel_layout():
            panel_id = panel.get("panelId")
            if isinstance(panel_id, int):
                panel_ids.append(panel_id)
        return panel_ids

    def highlight_panel(self, panel_id: int, r: int = 255, g: int = 255, b: int = 0) -> None:
        """Light a single panel with a solid color using the static animType (HTTP REST).
        animData format: <nPanels> <panelId> <nFrames> R G B W T
        W = white channel (0 for color panels), T = transition in 10ms units.
        """
        anim_data = f"1 {panel_id} 1 {r} {g} {b} 0 10"
        payload = {
            "write": {
                "command": "display",
                "animType": "static",
                "animData": anim_data,
                "loop": False,
                "palette": [],
            }
        }
        self._request("PUT", "/effects", json_payload=payload)

    def render_static_panels(
        self,
        panel_colors: list[tuple[int, int, int, int]],
        transition_units: int = 10,
    ) -> None:
        """Render multiple panels in one static effect request.

        Each tuple is (panel_id, red, green, blue).
        transition_units are in 10ms units.
        """
        if not panel_colors:
            return

        segments: list[str] = [str(len(panel_colors))]
        for panel_id, red, green, blue in panel_colors:
            red = max(0, min(255, red))
            green = max(0, min(255, green))
            blue = max(0, min(255, blue))
            segments.extend(
                [
                    str(panel_id),
                    "1",
                    str(red),
                    str(green),
                    str(blue),
                    "0",
                    str(max(0, transition_units)),
                ]
            )

        payload = {
            "write": {
                "command": "display",
                "animType": "static",
                "animData": " ".join(segments),
                "loop": False,
                "palette": [],
            }
        }
        self._request("PUT", "/effects", json_payload=payload)

    def clear_panels(self) -> None:
        panel_colors = [(panel_id, 0, 0, 0)
                        for panel_id in self.get_panel_ids()]
        self.render_static_panels(panel_colors)


def request_token(config: NanoleafConfig) -> dict[str, Any]:
    """Request a token while device is in pairing mode."""
    url = f"{config.api_base_url}/new"
    response = requests.post(url, timeout=config.timeout_seconds)
    response.raise_for_status()
    return response.json()
