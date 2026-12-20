"""Add `initial_press`/`short_release` events to Matter multi-press buttons.

HA only offers `multi_press_N` for them, which fires after the multi-press
window ends. Works by patching MatterEventEntity.__init__.
"""

from __future__ import annotations

import logging
from typing import Any

from chip.clusters import Objects as clusters

from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.entity_platform import async_get_platforms
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

DOMAIN = "matter_button_events"
CONFIG_SCHEMA = cv.empty_config_schema(DOMAIN)
_LOGGER = logging.getLogger(__name__)

_SwitchFeature = clusters.Switch.Bitmaps.Feature


def _extra_event_types(entity: Any) -> list[str]:
    feature_map = int(
        entity.get_matter_attribute_value(clusters.Switch.Attributes.FeatureMap)
    )
    if feature_map & _SwitchFeature.kLatchingSwitch or not (
        feature_map & _SwitchFeature.kMomentarySwitchMultiPress
    ):
        return []
    extra = ["initial_press"]
    if feature_map & _SwitchFeature.kMomentarySwitchRelease:
        extra.append("short_release")
    return extra


def _apply(entity: Any) -> bool:
    """Return True if the entity changed."""
    current = list(entity._attr_event_types)
    new = current + [t for t in _extra_event_types(entity) if t not in current]
    if new == current:
        return False
    entity._attr_event_types = new
    return True


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    integration = await async_get_integration(hass, "matter")
    module = await integration.async_get_platform("event")
    cls = module.MatterEventEntity
    orig_init = cls.__init__

    def __init__(self: Any, *args: Any, **kwargs: Any) -> None:
        orig_init(self, *args, **kwargs)
        try:
            _apply(self)
        except Exception:  # never break entity creation
            _LOGGER.exception("Could not add press/release events")

    cls.__init__ = __init__

    # entities created before the patch
    for platform in async_get_platforms(hass, "matter"):
        for entity in list(platform.entities.values()):
            if isinstance(entity, cls) and _apply(entity):
                entity.async_write_ha_state()

    _LOGGER.info("Matter event entities patched")
    return True
