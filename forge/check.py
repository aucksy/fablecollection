"""check.py [FaceDir ...]: Google's WFF v4 rules, on this laptop, in seconds. Same schema files as the cloud validator."""
import functools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


@functools.lru_cache
def schema():
    import xmlschema
    return xmlschema.XMLSchema11(os.path.join(HERE, 'xsd4', 'watchface.xsd'), validation='lax')


def check(path):
    return [f'{(e.elem.tag if e.elem is not None else "?")} {dict(e.elem.attrib) if e.elem is not None else ""}: {str(e.reason)[:260]}'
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
