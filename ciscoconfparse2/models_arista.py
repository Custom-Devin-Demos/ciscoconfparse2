r"""models_arista.py - Parse, Query, Build, and Modify Arista EOS configurations
Copyright (C) 2023-2025 David Michael Pennington

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <http://www.gnu.org/licenses/>.

If you need to contact the author, you can do so by emailing:
mike [~at~] pennington [/dot\] net
"""

from typing import Union, Any, Optional
import re

import attrs
from loguru import logger

from ciscoconfparse2.models_base import BaseFactoryLine


@attrs.define(repr=False, slots=False)
class AristaBGPLine(BaseFactoryLine):
    """A configuration line object for Arista BGP configurations with enhanced attributes."""

    @logger.catch(reraise=True)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @classmethod
    @logger.catch(reraise=True)
    def is_object_for(
        cls, all_lines: list[str], line: str, index: Optional[int] = None
    ) -> bool:
        """Return True if this line contains Arista BGP enhanced attributes."""
        import re

        arista_bgp_patterns = [
            r"^\s*arista-bgp-community\s+",
            r"^\s*arista-peer-group-id\s+",
            r"^\s*arista-route-tag\s+",
        ]
        return any(re.search(pattern, line.strip()) for pattern in arista_bgp_patterns)

    @property
    @logger.catch(reraise=True)
    def arista_bgp_community(self) -> str:
        """Return the arista-bgp-community value if present."""
        return self.re_match_typed(
            r"^\s*arista-bgp-community\s+(\S+)", group=1, result_type=str, default=""
        )

    @property
    @logger.catch(reraise=True)
    def arista_peer_group_id(self) -> int:
        """Return the arista-peer-group-id value if present."""
        return self.re_match_typed(
            r"^\s*arista-peer-group-id\s+(\d+)", group=1, result_type=int, default=-1
        )

    @property
    @logger.catch(reraise=True)
    def arista_route_tag(self) -> str:
        """Return the arista-route-tag value if present."""
        return self.re_match_typed(
            r"^\s*arista-route-tag\s+(\S+)", group=1, result_type=str, default=""
        )


@attrs.define(repr=False, slots=False)
class AristaRouterBGPLine(BaseFactoryLine):
    """A configuration line object for Arista router bgp configurations."""

    @logger.catch(reraise=True)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @classmethod
    @logger.catch(reraise=True)
    def is_object_for(
        cls, all_lines: list[str], line: str, index: Optional[int] = None
    ) -> bool:
        """Return True if this line is a router bgp command."""
        import re

        return bool(re.search(r"^\s*router\s+bgp\s+\d+", line.strip()))

    @property
    @logger.catch(reraise=True)
    def bgp_asn(self) -> int:
        """Return the BGP ASN number."""
        return self.re_match_typed(
            r"^\s*router\s+bgp\s+(\d+)", group=1, result_type=int, default=-1
        )


@attrs.define(repr=False, slots=False)
class AristaCfgLine(BaseFactoryLine):
    """A configuration line object for Arista EOS configurations."""

    @logger.catch(reraise=True)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @classmethod
    @logger.catch(reraise=True)
    def is_object_for(
        cls, all_lines: list[str], line: str, index: Optional[int] = None
    ) -> bool:
        """Return True if this object should be used for a given configuration line."""
        return True
