import geopandas
import csv
import sqlite3
csv.register_dialect('pipe',delimiter="|", quoting=csv.QUOTE_NONE)
gdf = geopandas.read_file("tl_2026_17_tabblock20/tl_2026_17_tabblock20.shp")
gdf = gdf.query("COUNTYFP20 == '031'")
df = gdf.drop(columns="geometry")
with sqlite3.connect("housing.db") as conn:
  df.to_sql("blocks",conn,if_exists="replace",index=False)
  cur = conn.cursor()
  cur.execute("CREATE INDEX idx_blocks_geoid ON blocks(GEOID20)");
  cur.execute("DROP TABLE IF EXISTS units_2020")
  cur.execute("DROP TABLE IF EXISTS units_2026")
  cur.execute("DROP VIEW IF EXISTS units_2026_by_block")
  cur.execute("CREATE TABLE units_2020 (STATE TEXT,COUNTY TEXT,TRACT TEXT,BLOCK TEXT,BLOCK_GEOID TEXT,TOTAL_HOUSING_UNITS INT)");
  with open("17_Illinois_AddressBlockCountList_062022.txt","r") as addressFile:
      for row in csv.DictReader(addressFile, dialect='pipe'):
        if(row["COUNTY"] == "031"):
          cur.execute("INSERT INTO units_2020 VALUES (?,?,?,?,?,?)",
                      (row["STATE"],row["COUNTY"],row["TRACT"],row["BLOCK"],row["BLOCK_GEOID"],row["TOTAL HOUSING UNITS"]))
  cur.execute("CREATE INDEX idx_units2020_geoid ON units_2020(BLOCK_GEOID)")

  cur.execute("CREATE TABLE units_2026 (STATE TEXT,COUNTY TEXT,TRACT TEXT,BLOCK TEXT,BLOCK_GEOID TEXT,TOTAL_HOUSING_UNITS INT)");
  with open("17_Illinois_AddressBlockCountList_072026.txt","r") as addressFile:
      for row in csv.DictReader(addressFile, dialect='pipe'):
        if(row["COUNTY"] == "031"):
          cur.execute("INSERT INTO units_2026 VALUES (?,?,?,?,?,?)",
                      (row["STATE"],row["COUNTY"],row["TRACT"],row["BLOCK"],row["BLOCK_GEOID"],row["TOTAL_HOUSING_UNITS"]))
  cur.execute("CREATE INDEX idx_units2026_geoid ON units_2026(BLOCK_GEOID)")

  cur.execute("CREATE VIEW units_2026_by_block AS SELECT substr(BLOCK_GEOID, 1, 15) AS parent_geoid, SUM(total_housing_units) as total_housing_units FROM units_2026 GROUP BY parent_geoid")
  cur.close()

