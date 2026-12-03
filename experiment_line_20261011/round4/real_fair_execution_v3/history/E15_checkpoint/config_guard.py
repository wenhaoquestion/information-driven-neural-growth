"""Exact actual-declaration guard; no fallback, coercion or repair."""
from journal_reader import need
from scientific_validator import CONFIG

def checked_algorithm(journal):
    need(type(journal) is dict, 'config.journal.container')
    identity=journal.get('identity')
    need(type(identity) is dict, 'config.identity.container')
    config=identity.get('config')
    need(type(config) is dict, 'config.container')
    need('algorithm' in config, 'config.algorithm.missing')
    actual=config['algorithm']
    need(type(actual) is dict, 'config.algorithm.container')
    need(set(actual)==set(CONFIG), 'config.algorithm.keys')
    for key, expected in CONFIG.items():
        need(type(actual[key]) is type(expected), 'config.algorithm.type:'+key)
        need(actual[key]==expected, 'config.algorithm.value:'+key)
    return actual
