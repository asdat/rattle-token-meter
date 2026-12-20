"""Check the Token Meter contracts and compiled paths."""
from pathlib import Path
import z3 as z
from mir import MAX, interpret
from source import evaluate

args = z.Ints('input cached output regular_rate cache_rate output_rate')
input, cached, output, regular_rate, cache_rate, output_rate = args
domain = z.And(*[z.And(0 <= v, v <= MAX) for v in args])


def same(xs, ys):
    return z.And(*[x == y for x, y in zip(xs, ys, strict=True)])


B = 10**9
valid = z.And(cached <= input, *[x <= B for x in args])


def properties(out):
    n, regular, discount, generated, total, ok = out
    tariff = input*regular_rate + cached*(cache_rate-regular_rate) + output*output_rate
    return {
        'admission': (ok == 1) == valid,
        'split': z.Implies(valid, n + cached == input),
        'items': z.Implies(valid, same(out[1:4], ((input-cached)*regular_rate,
                                                  cached*cache_rate, output*output_rate))),
        'exact': z.Implies(valid, total == tariff),
        'sum': total == regular + discount + generated,
        'maximum': total <= 2*B*B,
        'rejection': z.Implies(z.Not(valid), same(out, (0,)*6)),
    }


def obligations():
    direct, unsafe = evaluate(Path('meter/src/lib.rt').read_text(), args, 6)
    paths, risk = interpret('meter', args, 6)
    cases = {'source_contracts': [unsafe], 'missing_return_or_overflow': [risk]}
    groups = {}
    for path, output in paths:
        groups.setdefault(output, []).append(path)
    for output, conditions in groups.items():
        path = z.Or(*conditions)
        claims = properties(output)
        claims['source_equals_mir'] = same(output, direct)
        for key, claim in claims.items():
            cases.setdefault(key, []).append(z.And(path, z.Not(claim)))
    return {key: z.And(domain, z.Or(*bad)) for key, bad in cases.items()}


if __name__ == '__main__':
    for name, formula in obligations().items():
        solver = z.Solver()
        solver.set(timeout=30000)
        solver.add(formula)
        Path('build', name + '.smt2').write_text(solver.to_smt2())
        answer = solver.check()
        if answer != z.unsat:
            raise SystemExit(f'{name}: {solver.model() if answer == z.sat else solver.reason_unknown()}')
        print(name, 'UNSAT')
