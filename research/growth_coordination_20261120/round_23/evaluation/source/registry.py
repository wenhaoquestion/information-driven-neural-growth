"""Fixed source domains. The two loop IDs at Fremont name pathways, not travel directions."""
from dataclasses import dataclass
from pathlib import Path
from datetime import datetime

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[4]
THOMAS=HERE.parents[2]/"round_17/evaluation/source"

@dataclass(frozen=True)
class Site:
    name:str
    resource:str
    fields:tuple
    start:datetime
    cut:datetime
    end:datetime
    invalid:str

SITES={
    "fremont":Site("fremont","65db-xm6k",("date","fremont_bridge","fremont_bridge_sb","fremont_bridge_nb"),datetime(2013,1,1),datetime(2015,1,1),datetime(2017,1,1),"invalid_channel"),
    "thomas":Site("thomas","t8i6-tipf",("time","thomas_st_overpass","pedestrian_northbound","pedestrian_southbound","bicyclist_northbound","bicyclist_southbound"),datetime(2022,1,1),datetime(2024,1,1),datetime(2026,1,1),"invalid_pedestrian_direction"),
}
