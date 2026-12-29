"""Support imports such as SKILLS.system_detection.runtime.SystemDetector."""

from pathlib import Path

__package__ = __name__
__path__ = [str(Path(__file__).with_name("system-detection"))]
if __spec__ is not None:
    __spec__.submodule_search_locations = __path__
