import pytest

from constants import MIN_SELFIES, MAX_SELFIES, BTN_GENERATE


def test_selfie_limits():
    assert MIN_SELFIES == 3
    assert MAX_SELFIES == 5
    assert MIN_SELFIES < MAX_SELFIES


def test_button_constants_unique():
    from constants import (
        BTN_PROFILE, BTN_GALLERY, BTN_HELP, BTN_CANCEL, BTN_START_SELFIE,
    )
    buttons = [BTN_GENERATE, BTN_PROFILE, BTN_GALLERY, BTN_HELP, BTN_CANCEL, BTN_START_SELFIE]
    assert len(buttons) == len(set(buttons))
