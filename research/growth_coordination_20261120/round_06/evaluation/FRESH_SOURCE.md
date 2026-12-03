# Fresh source · hourly reference-analyzer carbon monoxide

UCI's **Air Quality** dataset records hourly reference-analyzer concentrations in one Italian city. The target is an hourly CO(GT) reading of at least 2.0 mg/m³. The threshold was chosen for this forecasting comparison. The source does not identify a release latency for the preceding hourly reading, so using that lag is an information-availability assumption. Cite Saverio Vito, *Air Quality* (2008), DOI 10.24432/C59K5F, and De Vito et al., “On field calibration of an electronic nose for benzene estimation in an urban pollution monitoring scenario” (2008). The catalogue displays CC BY 4.0 and also carries the contributor's research-use-only statement. This evaluation is research. [UCI catalogue](https://archive.ics.uci.edu/dataset/360/air%2Bquality) · [Official ZIP](https://archive.ics.uci.edu/static/public/360/air+quality.zip)

The prior deployment reports and a repository-wide search of research code, reports and registry entries found no evaluation matching the dataset ID, DOI, AirQualityUCI filename or CO(GT) field. The existing Seoul study ruled out Seoul as fresh. The lead locked the Italian source and forecasting choices at 07:34:51 UTC on November 21, 2026, before acquisition. The downloaded ZIP's local modification time was 07:35:15 UTC. Full archive, CSV member, derived CSV and compressed bundle hashes are recorded separately. [Protocol receipt](protocol_lock.json) · [Source and coverage hashes](fresh_provenance.json)

The CSV contains 9,357 distinct dated hourly rows and 114 empty structural records. Its last hour is April 4, 2005 at 14:00, beyond the February endpoint in the catalogue narrative. The registered rule includes all eligible rows through the file's end. Three ambiguity/gap exclusions and 1,683 missing observations on otherwise unique hours leave 3,257 warm-up and 4,414 deployment labels. Among deployment labels, 2,219 are positive and 95 have missing lag. [Source and coverage counts](fresh_provenance.json)

The durable CSV bundle contains each reported wall hour, source presence, Europe/Rome clock classification, CO concentration and the exact preceding concentration used for a lag. An empty CO cell denotes missing reference CO. An empty lag cell denotes an unavailable lag or an ineligible case. The importer reconstructs the features from the CO column and checks the entire reconstructed bundle against its saved bytes. With the raw ZIP unavailable, the bundle alone produces the same 7,671 timestamps, predicates, FTRL tags and labels. [Durable bundle](data/italian_co.csv.gz) · [Importer](fresh_source.py)

The Excel member in the same official ZIP uses Excel serial dates and times and numeric CO values. An independent parser matched all 9,357 timestamps, all 7,674 nonmissing concentrations and the lag presence for every hour. The maximum concentration or lag discrepancy was 10⁻¹⁵ mg/m³. It reproduced all 4,414 deployment cases, 2,219 positives and 95 missing lags. This checks the CSV interpretation against a second serialization of the same observations. [Workbook cross-check](data/verify_air.py)

From the project root, reproduce the source and workbook checks with the following commands.

```sh
app=research/growth_coordination_20261120/round_06/evaluation
mkdir -p /tmp/growth-r06-air-quality
curl -fL 'https://archive.ics.uci.edu/static/public/360/air+quality.zip' \
  -o /tmp/growth-r06-air-quality/air-quality.zip
.venv/bin/python -B "$app/fresh_source.py" --write-provenance
.venv/bin/python -B "$app/data/verify_air.py" /tmp/growth-r06-air-quality/air-quality.zip
```
