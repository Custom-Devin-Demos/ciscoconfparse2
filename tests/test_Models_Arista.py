import pytest
import re
from ciscoconfparse2.models_arista import AristaCfgLine, AristaBGPLine, AristaIntfLine


class TestAristaCfgLine:
    """Test basic AristaCfgLine functionality."""

    def test_arista_cfg_line_creation(self):
        """Test basic AristaCfgLine object creation."""
        line = AristaCfgLine(all_lines=[], line="hostname arista-switch")
        assert line.text == "hostname arista-switch"
        assert isinstance(line, AristaCfgLine)

    def test_arista_cfg_line_is_object_for_hostname(self):
        """Test hostname line detection."""
        assert AristaCfgLine.is_object_for_hostname("hostname arista-switch")
        assert not AristaCfgLine.is_object_for_hostname("interface Ethernet1")

    def test_arista_cfg_line_is_object_for_interface(self):
        """Test interface line detection."""
        assert AristaCfgLine.is_object_for_interface("interface Ethernet1")
        assert AristaCfgLine.is_object_for_interface("interface Loopback0")
        assert not AristaCfgLine.is_object_for_interface("hostname arista-switch")

    def test_arista_cfg_line_interface_methods(self):
        """Test interface detection methods."""
        intf_line = AristaCfgLine(all_lines=[], line="interface Ethernet1")
        assert intf_line.is_intf()
        assert intf_line.is_ethernet_intf()
        assert not intf_line.is_loopback_intf()

        loopback_line = AristaCfgLine(all_lines=[], line="interface Loopback0")
        assert loopback_line.is_intf()
        assert loopback_line.is_loopback_intf()
        assert loopback_line.is_virtual_intf()
        assert not loopback_line.is_ethernet_intf()


class TestAristaBGPLine:
    """Test AristaBGPLine BGP attribute parsing functionality."""

    def test_arista_bgp_line_is_object_for(self):
        """Test BGP line detection."""
        assert AristaBGPLine.is_object_for([], "router bgp 65001")
        assert AristaBGPLine.is_object_for([], "neighbor 10.1.1.1 remote-as 65002")
        assert AristaBGPLine.is_object_for([], "arista-bgp-community 65100:200")
        assert AristaBGPLine.is_object_for([], "arista-peer-group-id 42")
        assert AristaBGPLine.is_object_for([], "arista-route-tag EXPORT")
        assert not AristaBGPLine.is_object_for([], "interface Ethernet1")

    def test_bgp_community_parsing(self):
        """Test BGP community attribute parsing."""
        line = AristaBGPLine(all_lines=[], line="arista-bgp-community 65100:200")
        assert line.bgp_community == "65100:200"
        assert line.bgp_attributes["community"] == "65100:200"

    def test_bgp_community_validation_valid(self):
        """Test valid BGP community formats."""
        valid_communities = ["65100:200", "1:1", "65535:65535"]
        for community in valid_communities:
            line = AristaBGPLine(all_lines=[], line=f"arista-bgp-community {community}")
            assert line.bgp_community == community

    def test_bgp_community_validation_invalid(self):
        """Test invalid BGP community formats raise errors."""
        invalid_communities = ["65100", "65100:200:300", "abc:def", "65100:", ":200"]
        for community in invalid_communities:
            with pytest.raises(ValueError, match="Invalid BGP community format"):
                AristaBGPLine(all_lines=[], line=f"arista-bgp-community {community}")

    def test_peer_group_id_parsing(self):
        """Test peer group ID attribute parsing."""
        line = AristaBGPLine(all_lines=[], line="arista-peer-group-id 42")
        assert line.peer_group_id == 42
        assert line.bgp_attributes["peer_group_id"] == 42

    def test_peer_group_id_validation_valid(self):
        """Test valid peer group ID ranges."""
        valid_ids = [1, 42, 65535]
        for peer_id in valid_ids:
            line = AristaBGPLine(all_lines=[], line=f"arista-peer-group-id {peer_id}")
            assert line.peer_group_id == peer_id

    def test_peer_group_id_validation_invalid(self):
        """Test invalid peer group ID ranges raise errors."""
        invalid_ids = [0, 65536, 100000]
        for peer_id in invalid_ids:
            with pytest.raises(ValueError, match="Invalid peer group ID"):
                AristaBGPLine(all_lines=[], line=f"arista-peer-group-id {peer_id}")

    def test_peer_group_id_default(self):
        """Test peer group ID defaults to 0 when not specified."""
        line = AristaBGPLine(all_lines=[], line="router bgp 65001")
        assert line.peer_group_id == 0

    def test_route_tag_parsing(self):
        """Test route tag attribute parsing."""
        line = AristaBGPLine(all_lines=[], line="arista-route-tag EXPORT")
        assert line.route_tag == "export"
        assert line.bgp_attributes["route_tag"] == "export"

    def test_route_tag_validation_valid(self):
        """Test valid route tag enum values."""
        valid_tags = [
            ("EXPORT", "export"),
            ("IMPORT", "import"),
            ("LOCAL", "local"),
            ("export", "export"),  # Test case insensitivity
            ("import", "import"),  # Should normalize to uppercase first
        ]
        for input_tag, expected in valid_tags:
            line = AristaBGPLine(all_lines=[], line=f"arista-route-tag {input_tag}")
            assert line.route_tag == expected

    def test_route_tag_validation_invalid(self):
        """Test invalid route tag values raise errors."""
        invalid_tags = ["INVALID", "UNKNOWN", "123"]
        for tag in invalid_tags:
            with pytest.raises(ValueError, match="Invalid route tag"):
                AristaBGPLine(all_lines=[], line=f"arista-route-tag {tag}")
        
        line_with_empty = AristaBGPLine(all_lines=[], line="arista-route-tag")
        assert line_with_empty.route_tag == "local"  # Should use default

    def test_route_tag_default(self):
        """Test route tag defaults to 'local' when not specified."""
        line = AristaBGPLine(all_lines=[], line="router bgp 65001")
        assert line.route_tag == "local"

    def test_multiple_attributes_parsing(self):
        """Test parsing multiple BGP attributes in complex configurations."""
        community_line = AristaBGPLine(all_lines=[], line="arista-bgp-community 65100:200")
        peer_line = AristaBGPLine(all_lines=[], line="arista-peer-group-id 42")
        tag_line = AristaBGPLine(all_lines=[], line="arista-route-tag EXPORT")

        assert community_line.bgp_community == "65100:200"
        assert community_line.peer_group_id == 0  # Default
        assert community_line.route_tag == "local"  # Default

        assert peer_line.peer_group_id == 42
        assert peer_line.bgp_community == ""  # Default
        assert peer_line.route_tag == "local"  # Default

        assert tag_line.route_tag == "export"
        assert tag_line.bgp_community == ""  # Default
        assert tag_line.peer_group_id == 0  # Default

    def test_bgp_attributes_property(self):
        """Test the bgp_attributes property returns all normalized attributes."""
        line = AristaBGPLine(all_lines=[], line="arista-bgp-community 65100:200")
        attrs = line.bgp_attributes
        
        assert isinstance(attrs, dict)
        assert "community" in attrs
        assert "peer_group_id" in attrs
        assert "route_tag" in attrs
        assert attrs["community"] == "65100:200"
        assert attrs["peer_group_id"] == 0
        assert attrs["route_tag"] == "local"

    def test_sample_config_from_yaml(self):
        """Test parsing the sample configuration from the YAML file."""
        sample_lines = [
            "router bgp 65001",
            "neighbor 10.1.1.1 remote-as 65002",
            "arista-bgp-community 65100:200",
            "arista-peer-group-id 42",
            "arista-route-tag EXPORT"
        ]
        
        parsed_lines = []
        for line in sample_lines:
            if AristaBGPLine.is_object_for([], line):
                parsed_lines.append(AristaBGPLine(all_lines=[], line=line))
        
        assert len(parsed_lines) == 5
        
        community_line = next((l for l in parsed_lines if l.bgp_community), None)
        peer_line = next((l for l in parsed_lines if l.peer_group_id != 0), None)
        tag_line = next((l for l in parsed_lines if l.route_tag != "local"), None)
        
        assert community_line is not None
        assert community_line.bgp_community == "65100:200"
        
        assert peer_line is not None
        assert peer_line.peer_group_id == 42
        
        assert tag_line is not None
        assert tag_line.route_tag == "export"


class TestAristaIntfLine:
    """Test AristaIntfLine interface parsing functionality."""

    def test_arista_intf_line_is_object_for(self):
        """Test interface line detection."""
        assert AristaIntfLine.is_object_for([], "interface Ethernet1")
        assert AristaIntfLine.is_object_for([], "interface Loopback0")
        assert AristaIntfLine.is_object_for([], "interface Port-Channel1")
        assert not AristaIntfLine.is_object_for([], "router bgp 65001")

    def test_arista_intf_line_creation(self):
        """Test AristaIntfLine object creation."""
        line = AristaIntfLine(all_lines=[], line="interface Ethernet1")
        assert line.text == "interface Ethernet1"
        assert isinstance(line, AristaIntfLine)
