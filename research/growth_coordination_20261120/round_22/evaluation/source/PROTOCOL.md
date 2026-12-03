# Chief Sealth Trail northbound and southbound pedestrian observations

Use City of Seattle resource `uh8h-bme7`, Chief Sealth Trail north of Thistle. The City describes the permanent counter as out of service due to hardware issues and describes quarterly tube counting. The historical instrument used separate bicycle and pedestrian sensors. No observation, cached value statistic or preview informed this registration. The preserved metadata includes only first-party catalogue identifiers, descriptions, data types and provenance. A is the direct north pedestrian measurement, B the direct south pedestrian measurement. A direction is busy at ≥25 accepted passages in the corresponding hour. [Study brief](../../BRIEF.md) · [City catalogue](https://data.seattle.gov/d/uh8h-bme7) · [Preserved publisher statements](catalog_metadata.json) · [Field map](field_mapping.json)

## First scoped edition

After the joint evaluation and source seals and explicit lead release, request one CSV from `https://data.seattle.gov/resource/uh8h-bme7.csv` with the following exact parameters and order.

```
$select=date,chief_sealth_trl_north_of_thistle_total,ped_north,ped_south,bike_north,bike_south
$where=date >= '2014-01-01T00:00:00' AND date < '2021-01-01T00:00:00'
$order=date
$limit=100000
```

Freeze the first structurally valid HTTP-success response with those six ordered column names, six tokens per data row, fewer than 100,000 source records, and parseable unzoned local dates within these exact bounds. A valid header-only response is empty. Preserve request, UTC times, HTTP status, headers, original body SHA-256 and the first valid bytes in lossless gzip with compressed and decoded SHA-256s. Retain failures, including a hash and copy of each rejected body. Retry an identical request after transient failure. On a persistent transport or structural failure use the canonical `cos-data.seattle.gov` host for the same query. If neither succeeds, report source unavailable with all intended hours and both targets missing. No alternate edition, resolution, site or changed date range.

## Grid, duplicate rules and source validity

Generate every unambiguous Seattle physical hour from January 2014 through December 2020 by local date independent of source availability. Drop the nonexistent spring-forward local hour and both physical occurrences of the repeated fall-back wall hour. Retain all other hours sorted chronologically, with explicit UTC-offset ISO timestamps. The first 36 months, 2014–16, contain 26,298 warm hours. The 48 target months, 2017–20, contain 35,056 hours. In all there are 61,354 issued hours and 1,461 distinct target dates.

An observation off the exact native hour, down to a nonzero fractional second, makes the entire local wall hour unsupported. No subinterval is summed. At a native hour, collapse equal five-token count records. Any distinct native count records invalidate both directions. A missing source row is absent. Accept finite nonnegative integer counts. When the total and all four directional fields are valid, require the total to equal the sum of the two pedestrian and two bicycle channels, as defined by the publisher. A mismatch invalidates both directions. In other cases each valid direct pedestrian field settles independently. Explicit zeros are genuine recorded quiet observations. Keep unobserved, invalid and withheld outcomes separate. Neither direction can be inferred from the combined total or another channel.

## Separate assessment and learner files

`assessment.csv.gz` contains `timestamp,north,south,north_reason,south_reason,north_count,south_count` for all 84 months. A valid label is 0 or 1. A missing label or an unavailable count is an empty CSV field. Counts are present only for accepted direct pedestrian values. `feedback_permanent.csv.gz` has only `timestamp,north,south` over exactly the same grid. Warm feedback exposes all natural accepted labels. In every scored month keep south empty. Withhold north on each local date where the first unsigned byte of SHA-256 of UTF-8 `R22-north-audit|YYYY-MM-DD` is below 64. Otherwise release the native north bit if valid. Use separate `day_mask.csv` with `date,sha256,first_byte,north_held_out` (0/1). The assessment retains the original count even when it is hidden from the learner.

Publish monthly, yearly and phase totals for each availability pattern including the south coverage, native reasons, direct zeros, audit slots and valid audit class counts, paired states, masked exposure, withheld known readings, and physically consecutive maximal zero and missing runs. Check the learner tape independently against the original token-level response and the hashed date decision for every hour. An independent verifier enumerates physical UTC times and resolves local ambiguity independently. Publication times of the historical readings and causal staff outcomes are outside the scope of this archived study. [Previously registered clock and source conventions](../../../round_21/evaluation/source/PROTOCOL.md)
