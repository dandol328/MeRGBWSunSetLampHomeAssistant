"""RGB light entity. State is assumed (the lamp does not report it)."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from bleak import BleakClient
from bleak.exc import BleakError
from bleak_retry_connector import establish_connection
from homeassistant.components.bluetooth import async_ble_device_from_address
from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_RGB_COLOR,
    ColorMode,
    LightEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import protocol
from .const import CONNECT_TIMEOUT, DOMAIN

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([SunsetLampLight(entry.data[CONF_ADDRESS], entry.title)])


class SunsetLampLight(LightEntity):
    _attr_has_entity_name = True
    _attr_name = None
    _attr_assumed_state = True
    _attr_color_mode = ColorMode.RGB
    _attr_supported_color_modes = {ColorMode.RGB}

    def __init__(self, address: str, name: str) -> None:
        self._address = address
        self._attr_unique_id = address
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, address)}, name=name, manufacturer="MeRGBW"
        )
        self._attr_is_on = False
        self._attr_brightness = 255
        self._attr_rgb_color = (255, 255, 255)
        self._lock = asyncio.Lock()

    async def async_turn_on(self, **kwargs: Any) -> None:
        rgb = kwargs.get(ATTR_RGB_COLOR, self._attr_rgb_color)
        brightness = kwargs.get(ATTR_BRIGHTNESS, self._attr_brightness)
        frames = [protocol.power(True), protocol.scaled_rgb(*rgb, brightness)]
        await self._send(frames)
        self._attr_is_on = True
        self._attr_rgb_color = rgb
        self._attr_brightness = brightness
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._send([protocol.power(False)])
        self._attr_is_on = False
        self.async_write_ha_state()

    async def _send(self, frames: list[bytes]) -> None:
        # The lamp allows one connection, so connect per command and release it afterwards.
        async with self._lock:
            device = async_ble_device_from_address(self.hass, self._address, connectable=True)
            if device is None:
                raise HomeAssistantError(f"Lamp {self._address} not in Bluetooth range")
            try:
                client = await establish_connection(
                    BleakClient, device, self.name or self._address, timeout=CONNECT_TIMEOUT
                )
                try:
                    for frame in frames:
                        await client.write_gatt_char(protocol.WRITE_UUID, frame, response=False)
                        await asyncio.sleep(0.1)
                finally:
                    await client.disconnect()
            except (BleakError, TimeoutError) as err:
                raise HomeAssistantError(f"Could not send command to lamp: {err}") from err
