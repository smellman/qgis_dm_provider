import os
import sys
from qgis.gui import QgisInterface
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .dm_provider import DMProvider

__author__ = "Taro Matsuzawa"
__date__ = "2025-03-11"
__copyright__ = "Copyright 2025 Georepublic"

# to import modules as non-relative
sys.path.append(os.path.dirname(__file__))


def classFactory(iface: QgisInterface) -> "DMProvider":
    """Load DMProvider class from file dm_provider.py."""
    from .dm_provider import DMProvider

    return DMProvider(iface)
