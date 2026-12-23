"""check.py [FaceDir ...]: Google's WFF v4 rules, on this laptop, in seconds. Same schema files as the cloud validator."""
import functools
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


@functools.lru_cache
def schema():
    import xmlschema
    return xmlschema.XMLSchema11(os.path.join(HERE, 'xsd4', 'watchface.xsd'), validation='lax')


def switches(path):
    """An on/off setting read as [CONFIGURATION.x] in a sum is always "yes" on the watch, also when it is off."""
    xml = open(path, encoding='utf-8').read()
    return [f'{b}: an on/off setting must use <BooleanConfiguration>, not [CONFIGURATION.{b}]'
            for b in sorted(set(re.findall(r'<BooleanConfiguration id="(\w+)"', xml))) if f'[CONFIGURATION.{b}]' in xml]


def check(path):
    return switches(path) + [f'{(e.elem.tag if e.elem is not None else "?")} {dict(e.elem.attrib) if e.elem is not None else ""}: {str(e.reason)[:260]}'
            for e in schema().iter_errors(path)]


if __name__ == '__main__':
    bad = 0
    for d in sys.argv[1:]:
        er = check(os.path.join(HERE, '..', d, 'app/src/main/res/raw/watchface.xml'))
        print('ok  ' if not er else 'BAD ', d)
        for e in er[:6]:
            print('     ', e)
        bad += bool(er)
    sys.exit(bad)
