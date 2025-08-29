(example-arista-bgp)=

# Arista BGP Vendor-Specific Attributes Example

This example demonstrates how to parse Arista EOS configurations with vendor-specific BGP attributes using {class}`~ciscoconfparse2.CiscoConfParse`.

## Arista BGP Configuration Sample

Consider this Arista EOS BGP configuration with custom attributes:

```none
router bgp 65001
 bgp router-id 192.168.1.1
 neighbor 10.1.1.1 remote-as 65002
 arista-bgp-community 65100:200
 arista-peer-group-id 42
 arista-route-tag EXPORT
 !
 neighbor 10.2.2.1 remote-as 65003
 arista-bgp-community 65200:300
 arista-peer-group-id 100
 arista-route-tag IMPORT
```

## Parsing Arista BGP Attributes

```python
from ciscoconfparse2 import CiscoConfParse

# Parse the Arista configuration with factory=True to enable vendor-specific parsing
parse = CiscoConfParse(config_lines, syntax="arista", factory=True)

# Find all BGP lines with Arista-specific attributes
bgp_lines = parse.find_objects(r"arista-(bgp-community|peer-group-id|route-tag)")

for line in bgp_lines:
    if hasattr(line, 'bgp_attributes'):
        attrs = line.bgp_attributes
        print(f"Line: {line.text}")
        print(f"  BGP Community: {attrs['community']}")
        print(f"  Peer Group ID: {attrs['peer_group_id']}")
        print(f"  Route Tag: {attrs['route_tag']}")
        print()
```

## Output

```none
Line: arista-bgp-community 65100:200
  BGP Community: 65100:200
  Peer Group ID: 0
  Route Tag: local

Line: arista-peer-group-id 42
  BGP Community: 
  Peer Group ID: 42
  Route Tag: local

Line: arista-route-tag EXPORT
  BGP Community: 
  Peer Group ID: 0
  Route Tag: export
```

## Supported Arista BGP Attributes

The {class}`~ciscoconfparse2.models_arista.AristaBGPLine` class supports these vendor-specific attributes:

### arista-bgp-community
- **Format**: `ASN:value` (e.g., `65100:200`)
- **Validation**: Must match pattern `[0-9]+:[0-9]+`
- **Default**: Empty string when not specified

### arista-peer-group-id
- **Format**: Integer between 1-65535
- **Validation**: Range validation enforced
- **Default**: 0 when not specified

### arista-route-tag
- **Format**: Enum values: `EXPORT`, `IMPORT`, `LOCAL`
- **Normalization**: Converted to lowercase (`export`, `import`, `local`)
- **Validation**: Only accepts predefined enum values
- **Default**: `local` when not specified

## Error Handling

The parser includes validation for all attributes and will raise `ValueError` for invalid values:

```python
# This will raise ValueError: Invalid BGP community format
try:
    parse = CiscoConfParse(["arista-bgp-community invalid"], syntax="arista", factory=True)
except ValueError as e:
    print(f"Validation error: {e}")

# This will raise ValueError: Invalid peer group ID
try:
    parse = CiscoConfParse(["arista-peer-group-id 70000"], syntax="arista", factory=True)
except ValueError as e:
    print(f"Validation error: {e}")
```

## Integration with Standard BGP Parsing

Arista-specific attributes work alongside standard BGP configuration parsing:

```python
# Find BGP neighbors with specific Arista attributes
neighbors_with_communities = parse.find_parent_objects(
    ["neighbor", "arista-bgp-community"]
)

for neighbor in neighbors_with_communities:
    neighbor_ip = neighbor.text.split()[1]
    # Find the community line under this neighbor
    community_line = neighbor.re_search_children(r"arista-bgp-community")
    if community_line:
        community = community_line[0].bgp_community
        print(f"Neighbor {neighbor_ip} has community: {community}")
```
