from typing import Union, Any, Set, Tuple, List, Dict
import re

import attrs
from loguru import logger

from ciscoconfparse2.ccp_util import IPv4Obj, IPv6Obj
from ciscoconfparse2.ccp_abc import BaseCfgLine
from ciscoconfparse2.models_base import BaseFactoryLine
from ciscoconfparse2.models_base import BaseFactoryInterfaceLine


r""" models_arista.py - Parse, Query, Build, and Modify Arista EOS configurations

     Copyright (C) 2021-2025 David Michael Pennington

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


@attrs.define(repr=False, slots=False)
class AristaCfgLine(BaseFactoryLine):
    """An object for a parsed Arista EOS-style configuration line.
    :class:`ciscoconfparse2.models_arista.AristaCfgLine` objects contain references to other
    parent and child :class:`ciscoconfparse2.models_arista.AristaCfgLine` objects.

    Parameters
    ----------
    line : str
        A string containing a text copy of the Arista configuration line.  :class:`~ciscoconfparse2.CiscoConfParse` will automatically identify the parent and children (if any) when it parses the configuration.

    Attributes
    ----------
    text : str
        A string containing the parsed Arista configuration statement
    linenum : int
        The line number of this configuration statement in the original config; default is -1 when first initialized.
    parent : (:class:`ciscoconfparse2.models_arista.AristaCfgLine()`)
        The parent of this object; defaults to ``self``.
    children : list
        A list of ``AristaCfgLine()`` objects which are children of this object.
    child_indent : int
        An integer with the indentation of this object's children
    indent : int
        An integer with the indentation of this object's ``text`` oldest_ancestor (bool): A boolean indicating whether this is the oldest ancestor in a family
    is_comment : bool
        A boolean indicating whether this is a comment

    Returns
    -------
    An instance of :class:`ciscoconfparse2.models_arista.AristaCfgLine`.

    """

    @logger.catch(reraise=True)
    def __init__(self, *args, **kwargs):
        r"""Accept an Arista line number and initialize family relationship attributes"""
        super().__init__(*args, **kwargs)

    @logger.catch(reraise=True)
    def __eq__(self, other) -> bool:
        return self.get_unique_identifier() == other.get_unique_identifier()

    @logger.catch(reraise=True)
    def __ne__(self, other) -> bool:
        return self.get_unique_identifier() != other.get_unique_identifier()

    @logger.catch(reraise=True)
    def __hash__(self) -> int:
        return self.get_unique_identifier()

    @classmethod
    def from_list(cls, config: List[str] = None, **kwargs):
        return cls(config=config, **kwargs)

    @classmethod
    def is_object_for(cls, all_lines, line, index=None, re_match=None):
        return True

    @classmethod
    def is_object_for_hostname(cls, line):
        if re.search(r"^hostname\s+\S+", line):
            return True
        return False

    @classmethod
    def is_object_for_interface(cls, line):
        intf_regex = r"^interface\s+\S.+$"
        if re.search(intf_regex, line):
            return True
        return False

    @classmethod
    def is_object_for_aaa_authentication(cls, line):
        if re.search(r"^aaa\sauthentication", line):
            return True
        return False

    @classmethod
    def is_object_for_aaa_authorization(cls, line):
        if re.search(r"^aaa\sauthorization", line):
            return True
        return False

    @classmethod
    def is_object_for_aaa_accounting(cls, line):
        if re.search(r"^aaa\saccounting", line):
            return True
        return False

    @classmethod
    def is_object_for_ip_route(cls, line):
        if re.search(r"^ip\s+route\s+\S", line):
            return True
        return False

    @classmethod
    def is_object_for_ipv6_route(cls, line):
        if re.search(r"^ipv6\s+route\s+\S", line):
            return True
        return False

    def is_intf(self):
        intf_regex = r"^interface\s+(\S.+?)(\s+.*)*$"
        if re.search(intf_regex, self.text):
            return True
        return False

    def is_subintf(self):
        intf_regex = r"^interface\s+(\S.+?)\.\d+(\s+.*)*$"
        if re.search(intf_regex, self.text):
            return True
        return False

    def is_virtual_intf(self):
        if re.search(r"^interface\s+(Loopback|Vlan|Tunnel|Port-Channel)", self.text):
            return True
        return False

    def is_loopback_intf(self):
        intf_regex = r"^interface\s+(\S*?oopback)(\d+.*?)(\s+.*)*$"
        if re.search(intf_regex, self.text):
            return True
        return False

    def is_ethernet_intf(self):
        intf_regex = r"^interface\s+(.*?thernet)(\d+.*?)(\s+.*)*$"
        if re.search(intf_regex, self.text):
            return True
        return False

    def is_in_portchannel(self):
        retval = self.re_match_typed(
            regex=r"^\s*channel-group\s+(\d+)",
            result_type=bool,
            default=False,
        )
        return retval

    def portchannel_number(self):
        retval = self.re_match_typed(
            regex=r"^\s*channel-group\s+(\d+)", result_type=int, default=-1
        )
        return retval


@attrs.define(repr=False, slots=False)
class AristaBGPLine(AristaCfgLine):
    """An object for a parsed Arista BGP configuration line with custom attribute support.

    This class extends AristaCfgLine to provide specific parsing for Arista BGP
    configurations including custom attributes like arista-bgp-community,
    arista-peer-group-id, and arista-route-tag.
    """

    @logger.catch(reraise=True)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._bgp_attributes = {}
        self._parse_arista_bgp_attributes()

    @classmethod
    def is_object_for(cls, all_lines, line, index=None, re_match=None):
        if re.search(r"^\s*(router\s+bgp|neighbor|arista-)", line):
            return True
        return False

    def _parse_arista_bgp_attributes(self):
        """Parse Arista-specific BGP attributes from the configuration line."""
        line = self.text.strip()

        community_match = re.search(r"arista-bgp-community\s+(\S+)", line)
        if community_match:
            community_value = community_match.group(1)
            if self._validate_bgp_community(community_value):
                self._bgp_attributes["community"] = community_value
            else:
                raise ValueError(f"Invalid BGP community format: {community_value}")

        peer_group_match = re.search(r"arista-peer-group-id\s+(\d+)", line)
        if peer_group_match:
            peer_group_id = int(peer_group_match.group(1))
            if self._validate_peer_group_id(peer_group_id):
                self._bgp_attributes["peer_group_id"] = peer_group_id
            else:
                raise ValueError(f"Invalid peer group ID: {peer_group_id}")

        route_tag_match = re.search(r"arista-route-tag\s+(\S+)", line)
        if route_tag_match:
            route_tag = route_tag_match.group(1).upper()
            if self._validate_route_tag(route_tag):
                self._bgp_attributes["route_tag"] = self._normalize_route_tag(route_tag)
            else:
                raise ValueError(f"Invalid route tag: {route_tag}")

    def _validate_bgp_community(self, community: str) -> bool:
        """Validate BGP community format (ASN:value)."""
        pattern = r"^[0-9]+:[0-9]+$"
        return bool(re.match(pattern, community))

    def _validate_peer_group_id(self, peer_group_id: int) -> bool:
        """Validate peer group ID range (1-65535)."""
        return 1 <= peer_group_id <= 65535

    def _validate_route_tag(self, route_tag: str) -> bool:
        """Validate route tag enum values."""
        allowed_values = ["EXPORT", "IMPORT", "LOCAL"]
        return route_tag.upper() in allowed_values

    def _normalize_route_tag(self, route_tag: str) -> str:
        """Normalize route tag according to enum mapping."""
        enum_map = {"EXPORT": "export", "IMPORT": "import", "LOCAL": "local"}
        return enum_map.get(route_tag.upper(), "local")

    @property
    def bgp_community(self) -> str:
        """Get the BGP community attribute."""
        return self._bgp_attributes.get("community", "")

    @property
    def peer_group_id(self) -> int:
        """Get the peer group ID attribute."""
        return self._bgp_attributes.get("peer_group_id", 0)

    @property
    def route_tag(self) -> str:
        """Get the route tag attribute."""
        return self._bgp_attributes.get("route_tag", "local")

    @property
    def bgp_attributes(self) -> Dict[str, Any]:
        """Get all normalized BGP attributes."""
        return {
            "community": self.bgp_community,
            "peer_group_id": self.peer_group_id,
            "route_tag": self.route_tag,
        }


@attrs.define(repr=False, slots=False)
class AristaIntfLine(BaseFactoryInterfaceLine):
    """An object for a parsed Arista interface line."""

    @logger.catch(reraise=True)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @classmethod
    def is_object_for(cls, all_lines, line, index=None, re_match=None):
        return AristaCfgLine.is_object_for_interface(line)
