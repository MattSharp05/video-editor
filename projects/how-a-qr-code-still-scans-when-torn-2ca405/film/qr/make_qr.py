# Build the film's real QR code (version 2, level H) and label every module's role:
# F = function (finder, separator, timing, alignment, format, dark module), D = message codeword, E = error-correction
# codeword, R = remainder bit. Writes qr.json for the film: {size, dark[][], role[][], cw[][]}.
import json, segno
TEXT = 'STILL SCANS'
q = segno.make(TEXT, error='h', version=2, micro=False, boost_error=False)
N = 25; m = [[1 if v else 0 for v in row] for row in q.matrix]
assert len(m) == N and q.error == 'H'
func = [[False] * N for _ in range(N)]
def box(r0, c0, h, w):
    for r in range(r0, r0 + h):
        for c in range(c0, c0 + w):
            if 0 <= r < N and 0 <= c < N: func[r][c] = True
box(0, 0, 9, 9); box(0, N - 8, 9, 8); box(N - 8, 0, 8, 9)     # finders + separators + format areas
for i in range(N): func[6][i] = func[i][6] = True                 # timing
box(16, 16, 5, 5)                                                 # alignment pattern centred at (18,18)
func[N - 8][8] = True                                             # dark module
finder = [[(r < 7 and c < 7) or (r < 7 and c >= N - 7) or (r >= N - 7 and c < 7) for c in range(N)] for r in range(N)]
# zigzag placement order
order = []; c = N - 1; up = True
while c > 0:
    if c == 6: c -= 1
    rows = range(N - 1, -1, -1) if up else range(N)
    for r in rows:
        for cc in (c, c - 1):
            if not func[r][cc]: order.append((r, cc))
    up = not up; c -= 2
DATA_CW, TOTAL_CW = 16, 44
role = [['F' if func[r][c] else '?' for c in range(N)] for r in range(N)]
cw = [[-1] * N for _ in range(N)]
for i, (r, c) in enumerate(order):
    k = i // 8
    role[r][c] = 'D' if k < DATA_CW else ('E' if k < TOTAL_CW else 'R'); cw[r][c] = k if k < TOTAL_CW else -1
for r in range(N):
    for c in range(N):
        if finder[r][c]: role[r][c] = 'P'                          # finder pattern proper
assert all('?' not in row for row in role), 'unlabelled module'
cnt = {k: sum(row.count(k) for row in role) for k in 'FPDER'}
print('modules', cnt, 'order', len(order), 'mask', q.mask)
json.dump({'text': TEXT, 'size': N, 'dark': m, 'role': [''.join(r) for r in role], 'cw': cw}, open('qr.json', 'w'))
