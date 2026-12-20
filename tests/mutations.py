"""Require a concrete witness for each deliberate bug in a temporary copy."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import z3

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'proof'))
from verify import obligations

source = (root / 'meter/src/lib.rt').read_text()
header, body = source.split('\n{\n')
bugs = [
    ('missing_return_or_overflow', 'cached > input', 'cached < input'),
    ('admission', 'input > 1000000000', 'input >= 1000000000'),
    ('admission', ' || output > 1000000000', ''),
    ('split', '(input - cached,', '(input,'),
    ('items', 'cached * cache_rate,', 'cached * regular_rate,'),
    ('exact', '+ cached * cache_rate +', '+ cached * regular_rate +'),
    ('sum', '+ output * output_rate, 1', '+ output, 1'),
    ('rejection', '0, 0, 0, 0, 0, 0', '0, 0, 0, 0, 1, 0'),
]
with tempfile.TemporaryDirectory() as work:
    os.chdir(work)
    Path('meter/src').mkdir(parents=True)
    for prop, old, new in bugs:
        if body.count(old) != 1:
            raise RuntimeError(old)
        Path('meter/src/lib.rt').write_text(header + "\n{\n" + body.replace(old, new, 1))
        subprocess.run([root / 'compile.sh'], check=True)
        s = z3.Solver()
        s.add(obligations()[prop])
        if s.check() != z3.sat:
            raise RuntimeError(f'No counterexample for {prop} after changing {old}')
        print('Detected', prop, old.strip(), '=>', new.strip() or '[removed]')
    os.chdir(root)
