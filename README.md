# Thesaurus Usage Checker

A Python script to analyze the usage of multiple KB thesaurus schemes across datasets in the Dutch Digital Heritage Network (NDE). Needed because the Dataset Register Knowledge Graph can't distinghish between KB terminology sources and only 'sees' <http://data.bibliotheken.nl/id/dataset/stcn/printers>. Also needed because somehow `SERVICE <https://api.bibliotheken.nl/datasets/KB/Production/sparql> { OPTIONAL { ?obj skos:inScheme ?scheme . } }` didn't work (at leat on https://api.lod.uba.uva.nl/datasets/CREATE/ECARTICO/sparql).

## Overview

This script queries multiple SPARQL endpoints to:
1. Retrieve all thesaurus schemes and their URIs from the KB Production endpoint
2. Find datasets that link to data.bibliotheken.nl
3. Download and analyze each dataset to count URI references per scheme
4. Generate detailed reports showing counts per scheme per dataset

## Script Features

The script [kb_thesaurus_usage_checker.py](kb_thesaurus_usage_checker.py) performs the following steps:

1. **Fetches all thesaurus schemes**: Queries the KB Production SPARQL endpoint to get all distinct schemes (e.g., Brinkman, GTT, etc.)

2. **Fetches URIs for each scheme**: For each scheme, retrieves all URIs that belong to that scheme

3. **Fetches Dataset URIs**: Queries the NDE triplestore to get all dataset URIs that link to data.bibliotheken.nl

4. **For each dataset**:
   - Queries the dataset register to get the n-triples download URL
   - Downloads the file
   - Automatically detects and decompresses gzipped files
   - Searches for all URI references using regex pattern `<http://data.bibliotheken.nl/id/...>`
   - Counts occurrences per scheme by matching found URIs to their respective schemes
   - Prints per-scheme counts for the dataset

5. **Generates comprehensive reports**:
   - Summary table showing counts per scheme per dataset
   - Total occurrences per scheme across all datasets

## Key Features

- **Multi-scheme support**: Analyzes all thesaurus schemes automatically, not just Brinkman
- **Error handling**: Retries SPARQL queries and handles download failures gracefully
- **Automatic decompression**: Detects gzipped files by magic bytes and decompresses them
- **Progress tracking**: Shows progress as it processes each dataset with per-scheme counts
- **Comprehensive reporting**:
  - Per-dataset breakdown by scheme
  - Summary table with all datasets and schemes
  - Total counts per scheme across all datasets

## Installation

1. Clone or download this repository

2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

Required packages:
- `SPARQLWrapper>=2.0.0` - For querying SPARQL endpoints
- `requests>=2.31.0` - For HTTP requests and file downloads

## Usage

Run the script from the command line:

```bash
python kb_thesaurus_usage_checker.py
```

### Output

The script will display:
- Progress as it fetches all schemes and their URIs
- Progress as it processes each dataset
- Per-scheme counts for each dataset
- A comprehensive summary table showing counts per scheme per dataset
- Total occurrences per scheme across all datasets

Output (on 12-12-2025):
```
================================================================================
Thesaurus Usage Checker
================================================================================
Fetching all schemes...
Found 3 schemes
  Fetching URIs for scheme: kbcode
    Found 29331 URIs
  Fetching URIs for scheme: brinkman
    Found 15496 URIs
  Fetching URIs for scheme: gtt
    Found 69073 URIs

Total URIs across all schemes: 113900

Fetching dataset URIs...
Found 26 dataset URIs

================================================================================
Processing datasets...
================================================================================

[1/26] Processing: https://data.axiell.com/Q2798268/dataset
  Downloading: https://data.axiell.com/Q2798268/dataset/download.nt.gz
  No scheme URI references found

[2/26] Processing: https://klek.si/vnr57b/datasets/default
  Downloading: https://eu.cdn.kleksi.com/vnr57b/datasets/default.nt.gz
  No scheme URI references found

[3/26] Processing: https://lod.uba.uva.nl/UB-UVA/Beeldbank
  No n-triples distribution found
[4/26] Processing: https://lod.uba.uva.nl/UB-UVA/Audio
  No n-triples distribution found
[5/26] Processing: https://lod.uba.uva.nl/UB-UVA/Video
  No n-triples distribution found
[6/26] Processing: https://lod.uba.uva.nl/UB-UVA/Archaeological-Objects
  No n-triples distribution found
[7/26] Processing: https://lod.uba.uva.nl/UB-UVA/Objects
  No n-triples distribution found
[8/26] Processing: https://lod.uba.uva.nl/UB-UVA/Music
  No n-triples distribution found
[9/26] Processing: https://lod.uba.uva.nl/UB-UVA/Maps
  No n-triples distribution found
[10/26] Processing: https://lod.uba.uva.nl/UB-UVA/Letters
  No n-triples distribution found
[11/26] Processing: https://lod.uba.uva.nl/UB-UVA/Images
  No n-triples distribution found
[12/26] Processing: http://data.bibliotheken.nl/id/dataset/stcn/genres
  No n-triples distribution found
[13/26] Processing: http://data.bibliotheken.nl/id/dataset/kbcode
  No n-triples distribution found
[14/26] Processing: http://data.bibliotheken.nl/id/dataset/stcn/locations
  No n-triples distribution found
[15/26] Processing: http://data.bibliotheken.nl/id/dataset/stcn/persons
  No n-triples distribution found
[16/26] Processing: http://data.bibliotheken.nl/id/dataset/stcn/printers
  No n-triples distribution found
[17/26] Processing: http://data.bibliotheken.nl/id/dataset/stcn/subjects
  No n-triples distribution found
[18/26] Processing: http://data.bibliotheken.nl/id/dataset/stcn
  No n-triples distribution found
[19/26] Processing: https://lod.uba.uva.nl/CREATE/ECARTICO
  Downloading: https://lod.uba.uva.nl/CREATE/ECARTICO/download.nt.gz
  Decompressing gzipped file...
  No scheme URI references found

[20/26] Processing: https://lod.uba.uva.nl/CREATE/ONSTAGE
  Downloading: https://lod.uba.uva.nl/CREATE/ONSTAGE/download.nt.gz
  Decompressing gzipped file...
  No scheme URI references found

[21/26] Processing: https://dc4eu.nl/id/datasets/ran
  No n-triples distribution found
[22/26] Processing: https://omeka.netwerkdigitaalerfgoed.nl/api/items/43
  No n-triples distribution found
[23/26] Processing: https://onserfgoed.noorderstruun.nl/AtlantisPubliek/data/dataset/Museumfederatie+Frysl%c3%a2n+-+Boek
  Downloading: https://onserfgoed.noorderstruun.nl/AtlantisPubliek/data/set/Museumfederatie+Frysl%c3%a2n+-+Boek.ttl
  No scheme URI references found

[24/26] Processing: https://digitaalerfgoed.poolparty.biz/PoolParty/wiki/term/id/cht
  No n-triples distribution found
[25/26] Processing: https://studiezaal.nijmegen.nl/AtlantisPubliek/data/dataset/LOD+Beelddocumenten
  Downloading: https://studiezaal.nijmegen.nl/AtlantisPubliek/data/set/LOD+Beelddocumenten.nt
  brinkman: 149520

[26/26] Processing: https://atlantislite.deventit.nl/AtlantisPubliek/data/dataset/RoMeO-ROVM-dataset-alle-objecten
  Downloading: https://atlantislite.deventit.nl/AtlantisPubliek/data/set/RoMeO-ROVM-dataset-alle-objecten.nt
  brinkman: 3

================================================================================
SUMMARY: COUNTS PER SCHEME PER DATASET
================================================================================
Dataset URI                                            brinkman
---------------------------------------------------------------
https://data.axiell.com/Q2798268/dataset                      0
https://klek.si/vnr57b/datasets/default                       0
https://lod.uba.uva.nl/UB-UVA/Beeldbank                       0
https://lod.uba.uva.nl/UB-UVA/Audio                           0
https://lod.uba.uva.nl/UB-UVA/Video                           0
https://lod.uba.uva.nl/UB-UVA/Archaeological-Objects          0
https://lod.uba.uva.nl/UB-UVA/Objects                         0
https://lod.uba.uva.nl/UB-UVA/Music                           0
https://lod.uba.uva.nl/UB-UVA/Maps                            0
https://lod.uba.uva.nl/UB-UVA/Letters                         0
================================================================================
Dataset URI                                            brinkman
---------------------------------------------------------------
https://data.axiell.com/Q2798268/dataset                      0
https://klek.si/vnr57b/datasets/default                       0
https://lod.uba.uva.nl/UB-UVA/Beeldbank                       0
https://lod.uba.uva.nl/UB-UVA/Audio                           0
https://lod.uba.uva.nl/UB-UVA/Video                           0
https://lod.uba.uva.nl/UB-UVA/Archaeological-Objects          0
https://lod.uba.uva.nl/UB-UVA/Objects                         0
https://lod.uba.uva.nl/UB-UVA/Music                           0
https://lod.uba.uva.nl/UB-UVA/Maps                            0
https://lod.uba.uva.nl/UB-UVA/Letters                         0
https://lod.uba.uva.nl/UB-UVA/Images                          0
Dataset URI                                            brinkman
---------------------------------------------------------------
https://data.axiell.com/Q2798268/dataset                      0
https://klek.si/vnr57b/datasets/default                       0
https://lod.uba.uva.nl/UB-UVA/Beeldbank                       0
https://lod.uba.uva.nl/UB-UVA/Audio                           0
https://lod.uba.uva.nl/UB-UVA/Video                           0
https://lod.uba.uva.nl/UB-UVA/Archaeological-Objects          0
https://lod.uba.uva.nl/UB-UVA/Objects                         0
https://lod.uba.uva.nl/UB-UVA/Music                           0
https://lod.uba.uva.nl/UB-UVA/Maps                            0
https://lod.uba.uva.nl/UB-UVA/Letters                         0
https://lod.uba.uva.nl/UB-UVA/Images                          0
---------------------------------------------------------------
https://data.axiell.com/Q2798268/dataset                      0
https://klek.si/vnr57b/datasets/default                       0
https://lod.uba.uva.nl/UB-UVA/Beeldbank                       0
https://lod.uba.uva.nl/UB-UVA/Audio                           0
https://lod.uba.uva.nl/UB-UVA/Video                           0
https://lod.uba.uva.nl/UB-UVA/Archaeological-Objects          0
https://lod.uba.uva.nl/UB-UVA/Objects                         0
https://lod.uba.uva.nl/UB-UVA/Music                           0
https://lod.uba.uva.nl/UB-UVA/Maps                            0
https://lod.uba.uva.nl/UB-UVA/Letters                         0
https://lod.uba.uva.nl/UB-UVA/Images                          0
https://klek.si/vnr57b/datasets/default                       0
https://lod.uba.uva.nl/UB-UVA/Beeldbank                       0
https://lod.uba.uva.nl/UB-UVA/Audio                           0
https://lod.uba.uva.nl/UB-UVA/Video                           0
https://lod.uba.uva.nl/UB-UVA/Archaeological-Objects          0
https://lod.uba.uva.nl/UB-UVA/Objects                         0
https://lod.uba.uva.nl/UB-UVA/Music                           0
https://lod.uba.uva.nl/UB-UVA/Maps                            0
https://lod.uba.uva.nl/UB-UVA/Letters                         0
https://lod.uba.uva.nl/UB-UVA/Images                          0
https://lod.uba.uva.nl/UB-UVA/Video                           0
https://lod.uba.uva.nl/UB-UVA/Archaeological-Objects          0
https://lod.uba.uva.nl/UB-UVA/Objects                         0
https://lod.uba.uva.nl/UB-UVA/Music                           0
https://lod.uba.uva.nl/UB-UVA/Maps                            0
https://lod.uba.uva.nl/UB-UVA/Letters                         0
https://lod.uba.uva.nl/UB-UVA/Images                          0
https://lod.uba.uva.nl/UB-UVA/Objects                         0
https://lod.uba.uva.nl/UB-UVA/Music                           0
https://lod.uba.uva.nl/UB-UVA/Maps                            0
https://lod.uba.uva.nl/UB-UVA/Letters                         0
https://lod.uba.uva.nl/UB-UVA/Images                          0
https://lod.uba.uva.nl/UB-UVA/Maps                            0
https://lod.uba.uva.nl/UB-UVA/Letters                         0
https://lod.uba.uva.nl/UB-UVA/Images                          0
https://lod.uba.uva.nl/UB-UVA/Letters                         0
https://lod.uba.uva.nl/UB-UVA/Images                          0
http://data.bibliotheken.nl/id/dataset/stcn/genres            0
http://data.bibliotheken.nl/id/dataset/kbcode                 0
https://lod.uba.uva.nl/UB-UVA/Images                          0
http://data.bibliotheken.nl/id/dataset/stcn/genres            0
http://data.bibliotheken.nl/id/dataset/kbcode                 0
http://data.bibliotheken.nl/id/dataset/stcn/genres            0
http://data.bibliotheken.nl/id/dataset/kbcode                 0
http://data.bibliotheken.nl/id/dataset/stcn/locations         0
http://data.bibliotheken.nl/id/dataset/stcn/persons           0
http://data.bibliotheken.nl/id/dataset/stcn/printers          0
http://data.bibliotheken.nl/id/dataset/stcn/locations         0
http://data.bibliotheken.nl/id/dataset/stcn/persons           0
http://data.bibliotheken.nl/id/dataset/stcn/printers          0
http://data.bibliotheken.nl/id/dataset/stcn/subjects          0
http://data.bibliotheken.nl/id/dataset/stcn/persons           0
http://data.bibliotheken.nl/id/dataset/stcn/printers          0
http://data.bibliotheken.nl/id/dataset/stcn/subjects          0
http://data.bibliotheken.nl/id/dataset/stcn/subjects          0
http://data.bibliotheken.nl/id/dataset/stcn                   0
https://lod.uba.uva.nl/CREATE/ECARTICO                        0
https://lod.uba.uva.nl/CREATE/ONSTAGE                         0
https://lod.uba.uva.nl/CREATE/ONSTAGE                         0
https://dc4eu.nl/id/datasets/ran                              0
https://omeka.netwerkdigitaalerfgoed.nl/api/items/43          0
https://onserfgoed.noorderstruun.nl/AtlantisPubliek/data/dataset/Museumfederatie+Frysl%c3%a2n+-+Boek            0
https://digitaalerfgoed.poolparty.biz/PoolParty/wiki/term/id/cht            0
https://studiezaal.nijmegen.nl/AtlantisPubliek/data/dataset/LOD+Beelddocumenten       149520
https://atlantislite.deventit.nl/AtlantisPubliek/data/dataset/RoMeO-ROVM-dataset-alle-objecten            3
---------------------------------------------------------------

================================================================================
TOTAL OCCURRENCES PER SCHEME
================================================================================
Scheme                                                 Total Count
--------------------------------------------------------------------------------
http://data.bibliotheken.nl/id/scheme/brinkman              149523
--------------------------------------------------------------------------------
Total datasets processed:                                       26
Total scheme references:                                    149523
```

## Notes on results

- It seems the Dataset Register KG has datasets which are no longer part of the Dataset Register
- It seems some of the datasets appears in the search results but getting the datasetscription gives 404 (see https://github.com/netwerk-digitaal-erfgoed/dataset-register/issues/1464)
- Not all KB thesaurus terms have an skos:inScheme (eg. http://data.bibliotheken.nl/id/thes/p304817929 = NTA? and <http://data.bibliotheken.nl/id/nbt/p184638704 = NBT)

## Conclusion

The main goal of the excercise was to find out if the Brinkman thesaurus is being used. And yes, the Brinkman is used by the [Regionaal Archief Nijmegen](https://datasetregister.netwerkdigitaalerfgoed.nl/datasets/https://studiezaal.nijmegen.nl/AtlantisPubliek/data/dataset/LOD+Beelddocumenten) & [Stichting RoMeO](https://datasetregister.netwerkdigitaalerfgoed.nl/datasets/https://atlantislite.deventit.nl/AtlantisPubliek/data/dataset/RoMeO-ROVM-dataset-alle-objecten) (Rotterdams Openbaar Vervoer Museum).

## SPARQL Endpoints Used

- **KB Production**: https://api.bibliotheken.nl/datasets/KB/Production/sparql
- **NDE Dataset Register Knowledge Graph**: https://triplestore.netwerkdigitaalerfgoed.nl/sparql
- **NDE Dataset Register**: https://datasetregister.netwerkdigitaalerfgoed.nl/sparql
