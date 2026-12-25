// contains8 CODE n adj0..adj(n-1)  (adjacency masks in hex)
// Prints CONTAINS if the graph has an induced subgraph isomorphic to the
// eight-vertex graph with canonical code CODE (28-bit adjacency mask in
// pair order 01,02,...,67), else FREE.  Backtracking isomorphism search.
#include <stdio.h>
#include <stdlib.h>

int n;
unsigned adj[32], hadj[8];
int order[8], mapping[8], used[32];

int bt(int pos) {
    if (pos == 8) return 1;
    int h = order[pos];
    for (int v = 0; v < n; v++) {
        if (used[v]) continue;
        int ok = 1;
        for (int p2 = 0; p2 < pos; p2++) {
            int h2 = order[p2], v2 = mapping[h2];
            if (((hadj[h] >> h2) & 1u) != ((adj[v] >> v2) & 1u)) { ok = 0; break; }
        }
        if (!ok) continue;
        mapping[h] = v; used[v] = 1;
        if (bt(pos + 1)) return 1;
        mapping[h] = -1; used[v] = 0;
    }
    return 0;
}

int main(int argc, char **argv) {
    unsigned code = strtoul(argv[1], 0, 16);
    n = atoi(argv[2]);
    for (int i = 0; i < n; i++) adj[i] = strtoul(argv[3 + i], 0, 16);
    int k = 0;
    for (int i = 0; i < 8; i++)
        for (int j = i + 1; j < 8; j++, k++)
            if (code >> k & 1u) { hadj[i] |= 1u << j; hadj[j] |= 1u << i; }
    for (int i = 0; i < 8; i++) { order[i] = i; mapping[i] = -1; }
    for (int i = 0; i < 8; i++)
        for (int j = i + 1; j < 8; j++)
            if (__builtin_popcount(hadj[order[j]]) > __builtin_popcount(hadj[order[i]])) {
                int t = order[i]; order[i] = order[j]; order[j] = t;
            }
    printf("%s\n", bt(0) ? "CONTAINS" : "FREE");
    return 0;
}
