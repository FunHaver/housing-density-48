import geopandas
import sqlite3
import shapely
import pandas
polyText = open("48thWardPoly.txt").read().strip()
poly48 = shapely.from_wkt(polyText)
poly48_gs = geopandas.GeoSeries([poly48],crs=4326)

blocks_gdf = geopandas.read_file("tl_2026_17_tabblock20/tl_2026_17_tabblock20.shp",bbox=poly48_gs)
poly48_gs = poly48_gs.to_crs(blocks_gdf.crs)
poly48_matched = poly48_gs.iloc[0]

pts = blocks_gdf.representative_point()
mask = pts.within(poly48_matched)
area_blocks = blocks_gdf[mask]

processedRows = list()
with sqlite3.connect("housing.db") as conn:
  cur = conn.cursor()
  processedRows = pandas.read_sql_query("SELECT u.parent_geoid as GEOID20, u.total_housing_units as units, b.ALAND20 as aland, (u.total_housing_units * 4046.8564224)/CAST(b.ALAND20 AS REAL) as density FROM units_2026_by_block u INNER JOIN blocks b ON u.parent_geoid = b.GEOID20",conn)

merged = area_blocks.merge(processedRows,on="GEOID20", how="left")

print(len(merged))
print(merged["units"].isna().sum())
print(merged["units"].sum())

out = merged[["GEOID20", "units", "aland", "density", "geometry"]]
out = out.to_crs(4326)
out.to_file("area.geojson", driver="GeoJSON")