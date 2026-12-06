# Section 4.11 recomputed (metric = overlap vs legacy_sync)

Pooled 5560 configurations from final_main.

## tab:basecompare -- which fixed rule wins the baseline slot

| slice | metric | aHeb | RW | Heb |
|---|---|---|---|---|
| passive, R = 1000 | overlap | 76 | 54 | 9 |
| passive, R = 1000 | sync. | 0 | 0 | 139 |
| geometric, R = 1000 | overlap | 21 | 9 | 109 |
| geometric, R = 1000 | sync. | 0 | 0 | 139 |

## tab:tallycompare -- points of 139 won, by metric and menu

| scheme | overlap, 2 | overlap, 3 | sync., 2 | sync., 3 |
|---|---|---|---|---|
| **Passive attacker, R = 1000** | | | | |
| pub | 0 | 0 | 0 | 0 |
| key | 122 | 89 | 63 | 63 |
| state_sigma | 119 | 63 | 1 | 1 |
| legacy_rows | 1 | 0 | 0 | 0 |
| legacy_matrix | 0 | 0 | 0 | 0 |
| **Geometric attacker, R = 1000** | | | | |
| pub | 0 | 0 | 0 | 0 |
| key | 139 | 139 | 114 | 114 |
| state_sigma | 116 | 116 | 52 | 52 |
| legacy_rows | 0 | 0 | 0 | 0 |
| legacy_matrix | 0 | 0 | 0 | 0 |

## mechanism: per-rule means, passive attacker, mirror adversary

| rule | configs | mean steps | mean legacy_sync % | mean boundary % |
|---|---|---|---|---|
| heb | 139 | 268 | 66.71 | 55.7 |
| rw | 139 | 347 | 73.45 | 39.4 |
| aheb | 139 | 1145 | 80.39 | 21.0 |

## metric agreement

- the two metrics return the same verdict in **1199 of 1390** comparisons

| scheme | agree | of | % |
|---|---|---|---|
| pub | 278 | 278 | 100.0 |
| key | 215 | 278 | 77.3 |
| state_sigma | 150 | 278 | 54.0 |
| legacy_rows | 278 | 278 | 100.0 |
| legacy_matrix | 278 | 278 | 100.0 |

