import sqlite3
import re
import itertools;
testSubBlockSplit = False;

with sqlite3.connect("housing.db") as conn:
  cur = conn.cursor()
  censusRowCount = cur.execute("select COUNT(*) FROM blocks").fetchone()[0];
  housing20RowCount = cur.execute("select COUNT(*) FROM units_2020").fetchone()[0];
  housing26RowCount = cur.execute("select COUNT(*) FROM units_2026").fetchone()[0];

  censusIDCount = cur.execute("SELECT COUNT(*), COUNT(DISTINCT GEOID20) FROM blocks").fetchone()

  if(censusIDCount[0] != censusIDCount[1]):
    print("blocks has duplicate GEOID20 values")

  housing20IDCount = cur.execute("SELECT COUNT(*), COUNT(DISTINCT BLOCK_GEOID) FROM units_2020").fetchone()

  if(housing20IDCount[0] != housing20IDCount[1]):
    print("units_2020 has duplicate BLOCK_GEOID values")

  housing26IDCount = cur.execute("SELECT COUNT(*), COUNT(DISTINCT BLOCK_GEOID) FROM units_2026").fetchone()

  if(housing26IDCount[0] != housing26IDCount[1]):
    print("units_2026 has duplicate BLOCK_GEOID values")

  
  mismatched2020 = cur.execute("select COUNT(*) from units_2020 u LEFT JOIN blocks b ON u.BLOCK_GEOID = b.GEOID20 WHERE b.GEOID20 IS NULL").fetchone()[0]
  mismatchedCensusVS2020 = cur.execute("select COUNT(*) from blocks b LEFT JOIN units_2020 u ON b.GEOID20 = u.BLOCK_GEOID WHERE u.BLOCK_GEOID IS NULL").fetchone()[0]

  if(mismatched2020 > 0):
    print("units_2020 has geoids that blocks does not")

  if(mismatchedCensusVS2020 > 0):
    print("blocks has geoids that units_2020 does not")

  mismatched2026 = cur.execute("select COUNT(*) from units_2026 u LEFT JOIN blocks b ON u.BLOCK_GEOID = b.GEOID20 WHERE b.GEOID20 IS NULL").fetchone()[0]
  mismatchedCensusVS2026 = cur.execute("select COUNT(*) from blocks b LEFT JOIN units_2026 u ON b.GEOID20 = u.BLOCK_GEOID WHERE u.BLOCK_GEOID IS NULL").fetchone()[0]

  if(mismatched2026 > 0):
    print("units_2026 has geoids that blocks does not")
    testSubBlockSplit = True

  if(mismatchedCensusVS2026 > 0):
    print("blocks has geoids that units_2026 does not")
    testSubBlockSplit = True

  geoIDList26Mismatch = cur.execute("select BLOCK_GEOID from units_2026 u LEFT JOIN blocks b ON u.BLOCK_GEOID = b.GEOID20 WHERE b.GEOID20 IS NULL").fetchall();
  geoIDListBlockMismatch = cur.execute("select GEOID20 from blocks b LEFT JOIN units_2026 u ON b.GEOID20 = u.BLOCK_GEOID WHERE u.BLOCK_GEOID IS NULL").fetchall();
  id26SubstringList = []
  newBlocks = False
  for id in geoIDList26Mismatch:
    if(len(id[0]) < 16 or re.match("[0-9]",id[0][-1]) is not None):
      newBlocks = True
    id26Substring = id[0][0:15]
    id26SubstringList.append(id26Substring)
    parentIdSource = cur.execute("select GEOID20 from blocks where GEOID20 = ?", [id26Substring]).fetchone();
    if(parentIdSource is None):
      print("new parent ref in units_2026")
      newBlocks = True
    elif(len(parentIdSource) > 1):
      print("duplicate parents present in blocks")
    else:
      if(parentIdSource not in geoIDListBlockMismatch):
        print("geoid subblock error, subblocks found belonging to blocks not in blocks id mismatch")

  for blockId in geoIDListBlockMismatch:
    if(blockId[0] not in id26SubstringList):
      print("childless block geoid detected: " + blockId[0])

  if(newBlocks):
    print("New blocks found in units_2026")
  else:
    print("units_2026 has only subblock differences")
  


