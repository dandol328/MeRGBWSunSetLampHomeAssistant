import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "custom_components" / "sunset_lamp"))
import protocol


def test_power_frames_match_verified_hardware():
    assert protocol.power(False).hex() == "5501ff0600a4"
    assert protocol.power(True).hex() == "5501ff0601a3"


def test_rgb_frames_match_verified_hardware():
    assert protocol.rgb(255, 0, 0).hex() == "5503ff09ff000000a0"
    assert protocol.rgb(255, 128, 0).hex() == "5503ff09ff80000020"
    assert protocol.rgb(255, 255, 255).hex() == "5503ff09ffffff00a2"


def test_brightness_frames_match_verified_hardware():
    assert protocol.brightness(50).hex() == "5505ff06326e"
    assert protocol.brightness(100).hex() == "5505ff06643c"
    assert protocol.brightness(20).hex() == "5505ff06148c"


def test_brightness_mapping():
    assert protocol.ha_to_percent(1) == 1
    assert protocol.ha_to_percent(255) == 100
    assert protocol.percent_to_ha(100) == 255
    assert protocol.percent_to_ha(0) == 1


def test_range_checks():
    with pytest.raises(ValueError):
        protocol.rgb(256, 0, 0)
    with pytest.raises(ValueError):
        protocol.brightness(101)


def test_status_reply_parsing_matches_observed_replies():
    assert protocol.parse_status(bytes.fromhex("5600ff0f0164000000000000000045")) == (True, 100)
    assert protocol.parse_status(bytes.fromhex("5600ff0f0064000000000000000044")) == (False, 100)
    assert protocol.parse_status(bytes.fromhex("5601ff060029")) is None
