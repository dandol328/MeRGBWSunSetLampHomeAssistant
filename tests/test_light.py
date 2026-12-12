"""Tests the real light.py against stubbed Home Assistant modules and a fake lamp."""

import asyncio
import importlib
import pathlib
import sys
import types

import pytest

ROOT = pathlib.Path(__file__).parent.parent / "custom_components"


class HomeAssistantError(Exception):
    pass


class FakeLamp:
    """Models observed behaviour: colour/brightness ignored while off, status replies."""

    def __init__(self, answers_status=True):
        self.on = False
        self.brightness = 100
        self.answers_status = answers_status
        self.writes = []
        self.callback = None

    def reply(self, data):
        if self.callback:
            self.callback(None, bytearray(data))

    def write(self, frame):
        self.writes.append(frame)
        cmd = frame[1]
        if cmd == 0x01:
            self.on = frame[4] == 1
            self.reply(bytes([0x56, 0x01, 0xFF, 0x06, 0x00, 0xA9]))
        elif cmd == 0x05 and self.on:
            self.brightness = frame[4]
        elif cmd == 0x00 and self.answers_status:
            self.reply(
                bytes([0x56, 0x00, 0xFF, 0x0F, int(self.on), self.brightness]) + bytes(8) + b"\x45"
            )


@pytest.fixture
def light_module(monkeypatch):
    def mod(name, **attrs):
        m = types.ModuleType(name)
        m.__dict__.update(attrs)
        monkeypatch.setitem(sys.modules, name, m)
        return m

    class LightEntity:
        hass = None
        name = "Lamp"

        def async_write_ha_state(self):
            pass

    class ColorMode:
        RGB = "rgb"

    mod("homeassistant")
    mod("homeassistant.components")
    mod("homeassistant.components.bluetooth", async_ble_device_from_address=lambda *a, **k: object())
    mod(
        "homeassistant.components.light",
        ATTR_BRIGHTNESS="brightness",
        ATTR_RGB_COLOR="rgb_color",
        ColorMode=ColorMode,
        LightEntity=LightEntity,
    )
    mod("homeassistant.config_entries", ConfigEntry=object)
    mod("homeassistant.const", CONF_ADDRESS="address", Platform=types.SimpleNamespace(LIGHT="light"))
    mod("homeassistant.core", HomeAssistant=object)
    mod("homeassistant.exceptions", HomeAssistantError=HomeAssistantError)
    mod("homeassistant.helpers")
    mod("homeassistant.helpers.device_registry", DeviceInfo=dict)
    mod("homeassistant.helpers.entity_platform", AddEntitiesCallback=object)
    mod("bleak_retry_connector", establish_connection=None)

    monkeypatch.syspath_prepend(str(ROOT))
    for name in [n for n in sys.modules if n.startswith("sunset_lamp")]:
        monkeypatch.delitem(sys.modules, name)
    return importlib.import_module("sunset_lamp.light")


@pytest.fixture
def setup(light_module, monkeypatch):
    sleeps = []

    async def fake_sleep(seconds):
        sleeps.append(seconds)

    monkeypatch.setattr(light_module.asyncio, "sleep", fake_sleep)

    def build(lamp):
        class FakeClient:
            async def start_notify(self, _uuid, callback):
                lamp.callback = callback

            async def write_gatt_char(self, _uuid, frame, response):
                assert response is False
                lamp.write(bytes(frame))

            async def disconnect(self):
                lamp.disconnected = True

        async def establish(*_a, **_k):
            return FakeClient()

        monkeypatch.setattr(light_module, "establish_connection", establish)
        entity = light_module.SunsetLampLight("AA:BB:CC:DD:EE:FF", "Lamp")
        entity.hass = object()
        return entity

    return build, sleeps


def run(coro):
    return asyncio.run(coro)


def test_turn_on_sends_power_colour_brightness_in_order_with_gaps(light_module, setup):
    build, sleeps = setup
    lamp = FakeLamp()
    entity = build(lamp)
    run(entity.async_turn_on(rgb_color=(0, 255, 0), brightness=77))

    assert [f[1] for f in lamp.writes] == [0x01, 0x03, 0x05, 0x00]
    assert lamp.on and lamp.brightness == 31  # 77/255 rounded up to a percent
    assert sleeps.count(light_module.FRAME_GAP) == 3
    assert entity._attr_is_on is True
    assert entity._attr_rgb_color == (0, 255, 0)
    assert entity._attr_brightness == round(31 * 255 / 100)
    assert lamp.disconnected


def test_turn_off_reads_back_off(setup):
    build, _ = setup
    lamp = FakeLamp()
    lamp.on = True
    entity = build(lamp)
    entity._attr_is_on = True
    run(entity.async_turn_off())

    assert [f[1] for f in lamp.writes] == [0x01, 0x00]
    assert entity._attr_is_on is False


def test_poll_picks_up_state_changed_by_remote(setup):
    build, _ = setup
    lamp = FakeLamp()
    lamp.on = True
    lamp.brightness = 40
    entity = build(lamp)
    run(entity.async_update())

    assert entity._attr_is_on is True
    assert entity._attr_brightness == 102


def test_colour_change_while_on_sends_only_colour_frame(setup):
    build, _ = setup
    lamp = FakeLamp()
    lamp.on = True
    entity = build(lamp)
    entity._attr_is_on = True
    run(entity.async_turn_on(rgb_color=(255, 0, 0)))

    assert [f[1] for f in lamp.writes] == [0x03, 0x00]


def test_falls_back_to_assumed_state_when_lamp_does_not_answer(setup):
    build, _ = setup
    lamp = FakeLamp(answers_status=False)
    entity = build(lamp)
    run(entity.async_turn_on(rgb_color=(255, 0, 0), brightness=255))

    assert entity._attr_is_on is True
    assert entity._attr_brightness == 255


def test_poll_failure_is_swallowed_but_command_failure_raises(light_module, setup, monkeypatch):
    build, _ = setup
    entity = build(FakeLamp())
    monkeypatch.setattr(light_module, "async_ble_device_from_address", lambda *a, **k: None)

    run(entity.async_update())
    with pytest.raises(HomeAssistantError):
        run(entity.async_turn_on())
