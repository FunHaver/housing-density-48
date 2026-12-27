import json
from shapely import STRtree
from shapely.geometry import shape

with open("area.geojson", "r") as file:
    areaGeoJSON = json.load(file)

with open("addresses.geojson", "r") as file:
    addressesGeoJSON = json.load(file)

addressData = {}
geoIDs = []
blockShapes = []

for block in areaGeoJSON["features"]:
    props = block["properties"]
    geoID = props["GEOID20"]
    geoIDs.append(geoID)
    blockShapes.append(shape(block["geometry"]))
    addressData[geoID] = {
        "geometry": block["geometry"],
        "addresses": [],
    }

blockTree = STRtree(blockShapes)

def findCensusBlock(point):
    """Return the GEOID20 of the block containing point, or None."""
    matches = blockTree.query(point, predicate="within")
    return geoIDs[matches[0]] if len(matches) > 0 else None

unmatched = 0
for address in addressesGeoJSON["features"]:
    point = shape(address["geometry"]).representative_point()
    geoID = findCensusBlock(point)
    if geoID is None:
        unmatched += 1
        continue
    props = address["properties"]
    addressData[geoID]["addresses"].append({
        "id": props["@id"],
        "housenumber": props.get("addr:housenumber"),
        "street": props["addr:street"],
        "name": props.get("name"),
        "coordinates": [point.x, point.y],
    })

matched = len(addressesGeoJSON["features"]) - unmatched
print(f"{matched} addresses matched, {unmatched} outside the area")

with open("address_data.json", "w") as file:
    json.dump(addressData, file)
