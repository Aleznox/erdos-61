#!/usr/bin/env python3
"""Verify the Erdős #61 eight-vertex T_H(4) table (complete).

Definitions: T_H(4) is the least N such that every induced-H-free graph on
N vertices contains K4 or an independent 4-set.  A (4,4)-graph has
neither.  Eight-vertex graphs H are encoded by a canonical 28-bit code:
the minimum, over labellings whose degree sequence is nondecreasing, of
the adjacency bitmask in pair order (01,02,...,67); written in hex.

Checked here from the definitions (compiling the bundled types8.c):
  * P17 (Paley graph, i~j iff i-j is a quadratic residue mod 17) is a
    (4,4)-graph and its induced eight-vertex types are exactly the 186
    codes in data.json;
  * the given b16 graph is a (4,4)-graph on 16 vertices, not isomorphic
    to P17 minus a vertex (648 induced types vs 186), and exactly 62 of
    the P17 types do not occur in it, 124 do;
  * for 116 of those 124 codes, the given 15-vertex witness is a
    (4,4)-graph in which the code does not occur;
  * for the remaining 8 codes, the given 14-vertex witness is a
    (4,4)-graph in which the code does not occur, and a SAT/CEGIS
    computation (rerun here, needs python-sat) proves no (4,4)-graph
    on 15 vertices avoids the code: edge variables, no-K4/no-I4
    clauses, degree bounds 6..8 (neighbourhood is (3,4), non-
    neighbourhood is (4,3), R(3,4)=9), lex-leader symmetry breaking
    for adjacent transpositions (the lex-minimal adjacency matrix of
    each isomorphism class satisfies it), and one clause per induced
    copy of H found in each successive model, until UNSAT.
Controls: a code that does occur in a witness is detected as occurring,
and flipping one edge of a witness is detected (it breaks (4,4) or
creates the forbidden type) for at least one deterministic flip, which
the checker must reject.

Not reproved here (cited, declared in README): R(4,4)=18 and uniqueness
of P17; exactly two (4,4)-graphs on 16 vertices; 11117 isomorphism
types of graphs on eight vertices.  With those, the counts are
T=18: 10931, T=17: 62, T=16: 116, T=15: 8.
"""
import itertools
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def is44(adj):
    n = len(adj)
    for quad in itertools.combinations(range(n), 4):
        e = sum(1 for a, b in itertools.combinations(quad, 2) if adj[a] >> b & 1)
        if e in (0, 6):
            return False
    return True


def main():
    data = json.load(open(os.path.join(HERE, "data.json")))
    with tempfile.TemporaryDirectory() as td:
        exe = os.path.join(td, "types8")
        subprocess.run(
            ["cc", "-O2", "-o", exe, os.path.join(HERE, "types8.c")],
            check=True,
        )
        cexe = os.path.join(td, "contains8")
        subprocess.run(
            ["cc", "-O2", "-o", cexe, os.path.join(HERE, "contains8.c")],
            check=True,
        )

        def contains(code, adj):
            out = subprocess.run(
                [cexe, code, str(len(adj))] + [format(a, "x") for a in adj],
                capture_output=True, text=True, check=True,
            ).stdout.strip()
            return out == "CONTAINS"

        def types_of(adj):
            out = subprocess.run(
                [exe, str(len(adj))] + [format(a, "x") for a in adj],
                capture_output=True, text=True, check=True,
            ).stdout
            return {line.split()[0] for line in out.splitlines() if line.strip()}

        # P17 from the definition
        qr = {1, 2, 4, 8, 9, 13, 15, 16}
        p17 = []
        for i in range(17):
            mask = 0
            for j in range(17):
                if i != j and (i - j) % 17 in qr:
                    mask |= 1 << j
            p17.append(mask)
        assert is44(p17), "P17 is not a (4,4)-graph"
        p_types = types_of(p17)
        assert p_types == set(data["codes_in_P17"]), "P17 type set mismatch"
        assert len(p_types) == 186
        print("P17: (4,4)-graph, 186 induced eight-vertex types  OK")

        # b16
        b16 = [int(x, 16) for x in data["b16_adj_hex"]]
        assert len(b16) == 16 and is44(b16), "b16 is not a (4,4)-graph"
        b_types = types_of(b16)
        only17 = sorted(p_types - b_types)
        both = sorted(p_types & b_types)
        assert only17 == data["codes_T17"], "T=17 code list mismatch"
        assert len(only17) == 62 and len(both) == 124
        print(f"b16: (4,4)-graph, {len(b_types)} types; "
              "62 P17-types absent (T=17), 124 present  OK")

        # witnesses on 15 vertices -> T = 16
        wit = data["witness15_T16"]
        assert sorted(wit) == sorted(c for c in both if c not in data["codes_T15"])
        assert len(wit) == 116
        for code, adj in sorted(wit.items()):
            assert len(adj) == 15 and is44(adj), f"witness for {code} not (4,4)"
            assert not contains(code, adj), f"witness for {code} contains it"
        print("116 witnesses on 15 vertices: (4,4) and H-free  OK")

        # eight codes with T = 15: witness on 14, UNSAT on 15 (below)
        unres = data["codes_T15"]
        assert len(unres) == 8
        for code in unres:
            adj = data["witness14_T15"][code]
            assert len(adj) == 14 and is44(adj), f"14-witness for {code} not (4,4)"
            assert not contains(code, adj), f"14-witness for {code} contains it"
        print("8 codes: witness on 14 vertices, so T >= 15  OK")

        # negative control: a code occurring in a witness is detected
        code0, adj0 = sorted(wit.items())[0]
        occurring = sorted(types_of(adj0) & p_types)
        assert occurring and contains(occurring[0], adj0)
        print(f"negative control: occurring code {occurring[0]} detected  OK")

        # sensitivity control: some single edge flip must be rejected
        rejected = 0
        for i, j in itertools.combinations(range(15), 2):
            adj = list(adj0)
            adj[i] ^= 1 << j
            adj[j] ^= 1 << i
            if not is44(adj) or contains(code0, adj):
                rejected += 1
                break
        assert rejected == 1, "no single flip was rejected; checker insensitive"
        print("sensitivity control: an edge flip is rejected  OK")

    # UNSAT on 15 vertices for the eight T=15 codes (CEGIS, rerun)
    print("rerunning SAT/CEGIS UNSAT proofs on 15 vertices for the 8 codes "
          "(python-sat; a few minutes)...", flush=True)
    results = unsat_all(data["codes_T15"])
    for code, rounds in results:
        print(f"  {code}: UNSAT after {rounds} CEGIS rounds  OK")
    total = 11117
    print(f"counts (with cited total {total}): T=18: {total-186}, T=17: 62, "
          "T=16: 116, T=15: 8")
    print("PASS")
    return 0


PAIRS8 = [(i, j) for i in range(8) for j in range(i + 1, 8)]


def _adj_from_code(code):
    adj = [0] * 8
    for k, (i, j) in enumerate(PAIRS8):
        if code >> k & 1:
            adj[i] |= 1 << j
            adj[j] |= 1 << i
    return adj


def _find_copies(G, n, H):
    copies = []
    order = sorted(range(8), key=lambda x: -bin(H[x]).count("1"))
    mapping = [-1] * 8
    used = [False] * n

    def bt(pos):
        if pos == 8:
            copies.append(tuple(mapping))
            return
        h = order[pos]
        for v in range(n):
            if used[v]:
                continue
            if any(((H[h] >> order[p]) & 1) != ((G[v] >> mapping[order[p]]) & 1)
                   for p in range(pos)):
                continue
            mapping[h] = v
            used[v] = True
            bt(pos + 1)
            mapping[h] = -1
            used[v] = False

    bt(0)
    return copies


def _unsat_one(code_s):
    """CEGIS: no (4,4)-graph on 15 vertices avoids H. Returns rounds."""
    from pysat.card import CardEnc, EncType
    from pysat.solvers import Cadical195

    code = int(code_s, 16)
    H = _adj_from_code(code)
    n = 15
    var = {}
    k = 1
    for i, j in itertools.combinations(range(n), 2):
        var[i, j] = k
        k += 1

    def V(i, j):
        return None if i == j else var[min(i, j), max(i, j)]

    s = Cadical195()
    for quad in itertools.combinations(range(n), 4):
        es = [V(a, b) for a, b in itertools.combinations(quad, 2)]
        s.add_clause([-e for e in es])
        s.add_clause(es)
    top = k
    for i in range(n):
        lits = [V(i, j) for j in range(n) if j != i]
        enc = CardEnc.atleast(lits=lits, bound=6, top_id=top,
                              encoding=EncType.seqcounter)
        top = enc.nv + 1
        for c in enc.clauses:
            s.add_clause(c)
        enc = CardEnc.atmost(lits=lits, bound=8, top_id=top,
                             encoding=EncType.seqcounter)
        top = enc.nv + 1
        for c in enc.clauses:
            s.add_clause(c)
    # lex-leader for adjacent transpositions: A <=lex pi(A)
    def entry(i, j):
        return 0 if i == j else V(i, j)

    for t in range(n - 1):
        perm = list(range(n))
        perm[t], perm[t + 1] = perm[t + 1], perm[t]
        A = [entry(i, j) for i in range(n) for j in range(n)]
        B = [entry(perm[i], perm[j]) for i in range(n) for j in range(n)]
        f = top
        top += 1
        s.add_clause([f])
        for a, b in zip(A, B):
            if a == b:
                continue
            if a != 0 and b == 0:
                s.add_clause([-f, -a])
            elif a != 0 and b != 0:
                s.add_clause([-f, -a, b])
            nf = top
            top += 1
            s.add_clause([-nf, f])
            if a == 0 and b != 0:
                s.add_clause([-nf, -b])
                s.add_clause([-f, b, nf])
            elif a != 0 and b == 0:
                s.add_clause([-nf, -a])
                s.add_clause([-f, a, nf])
            elif a != 0 and b != 0:
                s.add_clause([-nf, -a, b])
                s.add_clause([-nf, a, -b])
                s.add_clause([-f, -a, -b, nf])
                s.add_clause([-f, a, b, nf])
            f = nf
    rounds = 0
    while True:
        rounds += 1
        if not s.solve():
            return code_s, rounds
        model = set(s.get_model())
        G = [0] * n
        for (i, j), v in var.items():
            if v in model:
                G[i] |= 1 << j
                G[j] |= 1 << i
        copies = _find_copies(G, n, H)
        assert copies, f"witness found for {code_s}; T would be 16"
        seen = set()
        for mp in copies:
            lits = []
            for a, b in PAIRS8:
                v = V(mp[a], mp[b])
                lits.append(-v if (H[a] >> b) & 1 else v)
            key = tuple(sorted(lits))
            if key not in seen:
                seen.add(key)
                s.add_clause(lits)


def unsat_all(codes):
    try:
        from multiprocessing import Pool
        with Pool(min(4, len(codes))) as pool:
            return pool.map(_unsat_one, codes)
    except Exception:
        return [_unsat_one(c) for c in codes]


if __name__ == "__main__":
    sys.exit(main())
