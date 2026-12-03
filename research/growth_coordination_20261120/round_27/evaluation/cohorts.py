"""Read-only locations of the R26 subjects used in the R27 portfolio."""
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROUND26=HERE.parents[1]/'round_26/evaluation'
ROUND25=HERE.parents[1]/'round_25/evaluation'
SITES=('broadway_2019','broadway_2017','fremont_2015')
ARMS=('allocator','menu')
PROTECTED=('casewise','uniform','subset_common','hourly_common')
BASELINES=('domain_direct','direct','domain_staged','staged','domain_fixed_pair','fixed_pair','band','fixed_stump',
           'global','bank','guarded','unguarded','root','immediate','base','pooled','month','rolling')
STATES=('00','10','01','11')
KEYS=('scenario','clock','phase','block','month','issue_time','timestamp','cell')

def paths(site):
    if site not in SITES:raise ValueError('Unregistered field cohort')
    fresh=site=='broadway_2019'; name=site.split('_')[0]
    return dict(directory=HERE/site,prior=ROUND26/site,native=ROUND26/site/'native' if fresh else ROUND25/name,
                source=(ROUND26 if fresh else ROUND25)/'source'/name,
                a='nb' if name=='broadway' else 'fremont_bridge_sb', b='sb' if name=='broadway' else 'fremont_bridge_nb')
