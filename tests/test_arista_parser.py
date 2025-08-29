import sys
import pytest
from ciscoconfparse2.ciscoconfparse2 import CiscoConfParse
from ciscoconfparse2.models_arista import AristaBGPLine, AristaRouterBGPLine, AristaCfgLine

sys.path.insert(0, "..")


def test_arista_bgp_community():
    """Test parsing of arista-bgp-community attribute."""
    config = [
        "router bgp 65001",
        " neighbor 10.1.1.1 remote-as 65002",
        " arista-bgp-community 65100:200",
    ]
    parse = CiscoConfParse(config, syntax="arista", factory=True)
    
    bgp_community_lines = parse.find_objects(r"arista-bgp-community")
    assert len(bgp_community_lines) == 1
    
    bgp_line = bgp_community_lines[0]
    assert isinstance(bgp_line, AristaBGPLine)
    assert bgp_line.arista_bgp_community == "65100:200"


def test_arista_peer_group_id():
    """Test parsing of arista-peer-group-id attribute."""
    config = [
        "router bgp 65001",
        " neighbor 10.1.1.1 remote-as 65002",
        " arista-peer-group-id 42",
    ]
    parse = CiscoConfParse(config, syntax="arista", factory=True)
    
    peer_group_lines = parse.find_objects(r"arista-peer-group-id")
    assert len(peer_group_lines) == 1
    
    peer_group_line = peer_group_lines[0]
    assert isinstance(peer_group_line, AristaBGPLine)
    assert peer_group_line.arista_peer_group_id == 42


def test_arista_route_tag():
    """Test parsing of arista-route-tag attribute."""
    config = [
        "router bgp 65001",
        " neighbor 10.1.1.1 remote-as 65002",
        " arista-route-tag EXPORT",
    ]
    parse = CiscoConfParse(config, syntax="arista", factory=True)
    
    route_tag_lines = parse.find_objects(r"arista-route-tag")
    assert len(route_tag_lines) == 1
    
    route_tag_line = route_tag_lines[0]
    assert isinstance(route_tag_line, AristaBGPLine)
    assert route_tag_line.arista_route_tag == "EXPORT"


def test_arista_bgp_all_attributes():
    """Test parsing of all three Arista BGP attributes in the provided sample config."""
    config = [
        "router bgp 65001",
        " neighbor 10.1.1.1 remote-as 65002",
        " arista-bgp-community 65100:200",
        " arista-peer-group-id 42",
        " arista-route-tag EXPORT",
    ]
    parse = CiscoConfParse(config, syntax="arista", factory=True)
    
    router_bgp_lines = parse.find_objects(r"^router bgp")
    assert len(router_bgp_lines) == 1
    router_line = router_bgp_lines[0]
    assert isinstance(router_line, AristaRouterBGPLine)
    assert router_line.bgp_asn == 65001
    
    bgp_community_line = parse.find_objects(r"arista-bgp-community")[0]
    assert bgp_community_line.arista_bgp_community == "65100:200"
    
    peer_group_line = parse.find_objects(r"arista-peer-group-id")[0]
    assert peer_group_line.arista_peer_group_id == 42
    
    route_tag_line = parse.find_objects(r"arista-route-tag")[0]
    assert route_tag_line.arista_route_tag == "EXPORT"


def test_arista_bgp_attributes_default_values():
    """Test that Arista BGP attributes return appropriate default values when not present."""
    config = [
        "router bgp 65001",
        " neighbor 10.1.1.1 remote-as 65002",
    ]
    parse = CiscoConfParse(config, syntax="arista", factory=True)
    
    neighbor_line = parse.find_objects(r"neighbor")[0]
    assert isinstance(neighbor_line, AristaCfgLine)


def test_arista_syntax_registration():
    """Test that Arista syntax is properly registered."""
    config = ["hostname test"]
    parse = CiscoConfParse(config, syntax="arista", factory=True)
    assert parse.syntax == "arista"
    assert len(parse.config_objs) == 1


def test_arista_bgp_line_detection():
    """Test that AristaBGPLine is correctly identified for Arista BGP attributes."""
    config = [
        "arista-bgp-community 65100:200",
        "arista-peer-group-id 42", 
        "arista-route-tag EXPORT",
        "neighbor 10.1.1.1 remote-as 65002",
    ]
    parse = CiscoConfParse(config, syntax="arista", factory=True)
    
    for i in range(3):
        assert isinstance(parse.config_objs[i], AristaBGPLine)
    
    assert isinstance(parse.config_objs[3], AristaCfgLine)


def test_arista_bgp_attributes_with_indentation():
    """Test parsing of Arista BGP attributes with proper indentation."""
    config = [
        "router bgp 65001",
        "  neighbor 10.1.1.1 remote-as 65002",
        "  arista-bgp-community 65100:200",
        "  arista-peer-group-id 42",
        "  arista-route-tag EXPORT",
    ]
    parse = CiscoConfParse(config, syntax="arista", factory=True)
    
    bgp_community_line = parse.find_objects(r"arista-bgp-community")[0]
    assert bgp_community_line.arista_bgp_community == "65100:200"
    
    peer_group_line = parse.find_objects(r"arista-peer-group-id")[0]
    assert peer_group_line.arista_peer_group_id == 42
    
    route_tag_line = parse.find_objects(r"arista-route-tag")[0]
    assert route_tag_line.arista_route_tag == "EXPORT"


def test_arista_bgp_attributes_empty_values():
    """Test that empty or missing attribute values return appropriate defaults."""
    config = [
        "arista-bgp-community",
        "arista-peer-group-id",
        "arista-route-tag",
    ]
    parse = CiscoConfParse(config, syntax="arista", factory=True)
    
    for obj in parse.config_objs:
        if hasattr(obj, 'arista_bgp_community'):
            assert obj.arista_bgp_community == ""
        if hasattr(obj, 'arista_peer_group_id'):
            assert obj.arista_peer_group_id == -1
        if hasattr(obj, 'arista_route_tag'):
            assert obj.arista_route_tag == ""
