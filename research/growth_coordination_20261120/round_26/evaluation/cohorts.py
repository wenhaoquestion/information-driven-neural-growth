"""Resolve the three registered windows without copying historical deployments."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / 'round_25' / 'evaluation'
SITES = ('broadway_2019', 'broadway_2017', 'fremont_2015')
ARMS = ('casewise', 'uniform', 'subset_common', 'hourly_common')
BASELINES = ('domain_direct', 'direct', 'domain_staged', 'staged', 'domain_fixed_pair',
             'fixed_pair', 'band', 'fixed_stump', 'global', 'bank', 'guarded', 'unguarded',
             'root', 'immediate', 'base', 'pooled', 'month', 'rolling')
STATES = ('00', '10', '01', '11')


def paths(site):
    if site not in SITES:
        raise ValueError(f'Unknown public cohort {site}')
    name = site.split('_')[0]
    fresh = site == 'broadway_2019'
    return dict(directory=HERE/site, native=(HERE/site/'native' if fresh else PREVIOUS/name),
                source=(HERE if fresh else PREVIOUS)/'source'/name,
                a='nb' if name == 'broadway' else 'fremont_bridge_sb',
                b='sb' if name == 'broadway' else 'fremont_bridge_nb')
