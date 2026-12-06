"""
백준 2025번 나이트투어

판 전체에 Warnsdorff's rule을 한 번에 적용하면 판이 클수록 중간에 막히는 경우가 늘어난다.
그래서 판을 한 변이 6~12인 작은 블록으로 나누고, 블록들을 한 바퀴 도는 순서로 이어 붙인다.
각 블록 안에서는 Warnsdorff's rule로 "들어온 칸에서 출발해 다음 블록으로 넘어갈 수 있는 칸에서 끝나는" 경로를 구한다.
블록이 작아서 실패하더라도 동점 처리만 바꿔 다시 시도하면 성공한다.
(블록 크기 6~12, 모든 입구 칸, 모든 방향의 18,045가지 경우를 전부 돌려서 확인했다.)
"""
import sys

drs, dcs = [-2, -2, -1, -1, 1, 1, 2, 2], [-1, 1, -2, 2, -2, 2, -1, 1]
directions = list(zip(drs, dcs))

# 한 블록을 다 돈 뒤 넘어갈 이웃 블록의 방향. LAST는 마지막 블록이라 어디서 끝나도 된다는 뜻이다.
RIGHT, DOWN, LEFT, UP, LAST = range(5)
BLOCK_STEP = [(0, 1), (1, 0), (0, -1), (-1, 0)]

"""
해당 위치 (r, c)로 이동 가능한지 확인하는 함수

@param r: row index
@param c: column index
@param h: 블록의 세로 크기
@param w: 블록의 가로 크기
@return: 이동 가능하면 True, 그렇지 않으면 False
"""
def is_movable(r, c, h, w):
    return 0 <= r < h and 0 <= c < w

"""
블록의 (r, c)에서 d 방향 이웃 블록으로 넘어가는 수가 있으면 그 도착 칸을 반환하는 함수

도착 칸은 현재 블록 기준 좌표라서 블록 범위를 벗어난 값이다. 넘어갈 수 없으면 None을 반환한다.
"""
def exit_cell(r, c, h, w, d):
    for dr, dc in directions:
        nr, nc = r + dr, c + dc
        if d == RIGHT and nc >= w and 0 <= nr < h:
            return nr, nc
        if d == LEFT and nc < 0 and 0 <= nr < h:
            return nr, nc
        if d == DOWN and nr >= h and 0 <= nc < w:
            return nr, nc
        if d == UP and nr < 0 and 0 <= nc < w:
            return nr, nc
    return None

"""
Warnsdorff's rule의 동점 처리에 쓸 칸별 우선순위를 만드는 함수 (값이 작을수록 먼저 방문)

첫 시도는 나가야 하는 변의 중점에서 먼 칸을 먼저 방문해서 출구 쪽에서 끝나도록 유도한다.
그 시도가 실패하면 시도 번호를 seed로 하는 난수 우선순위로 바꿔 가며 다시 시도한다.
"""
def tie_break(h, w, d, attempt):
    if attempt > 0:
        prio = []
        x = attempt * 7919 + 12345
        for _ in range(h * w):
            x = (x * 1103515245 + 12345) & 0x7FFFFFFF
            prio.append(x >> 8)
        return prio
    # 기준점 좌표를 2배 해서 정수로만 계산한다
    if d == RIGHT:
        tr, tc = h - 1, 2 * w - 1
    elif d == LEFT:
        tr, tc = h - 1, -1
    elif d == DOWN:
        tr, tc = 2 * h - 1, w - 1
    elif d == UP:
        tr, tc = -1, w - 1
    else:
        tr, tc = h - 1, w - 1
    return [-((2 * r - tr) ** 2 + (2 * c - tc) ** 2) for r in range(h) for c in range(w)]

"""
Warnsdorff's rule로 start에서 갈 수 있는 데까지 가 보는 함수

@param nbrs: 칸 번호별 이웃 칸 번호 목록
@param start: 시작 칸 번호
@param prio: 동점일 때 쓰는 칸별 우선순위
@return: 방문한 칸 번호 목록 (중간에 막히면 전체 칸 수보다 짧다)
"""
def warnsdorff(nbrs, start, prio):
    degree = [len(x) for x in nbrs]  # 각 칸에서 아직 갈 수 있는 칸의 수
    visited = [False] * len(nbrs)
    path = []
    node = start
    while node >= 0:
        visited[node] = True
        path.append(node)
        next_move, best = -1, None
        for cand in nbrs[node]:
            if not visited[cand]:
                degree[cand] -= 1  # node를 방문했으므로 이웃의 차수를 1 줄인다 (매번 다시 세지 않는다)
                key = (degree[cand], prio[cand])
                if next_move < 0 or key < best:
                    next_move, best = cand, key
        node = next_move
    return path

"""
h x w 블록을 (sr, sc)에서 출발해 전부 방문하고, d 방향 이웃 블록으로 넘어갈 수 있는 칸에서 끝나는 경로를 찾는 함수

@return: (방문 순서대로의 (r, c) 목록, 다음 블록의 도착 칸)
"""
def solve_block(h, w, sr, sc, d):
    nbrs = [[(r + dr) * w + (c + dc) for dr, dc in directions if is_movable(r + dr, c + dc, h, w)]
            for r in range(h) for c in range(w)]
    attempt = 0
    while True:
        path = warnsdorff(nbrs, sr * w + sc, tie_break(h, w, d, attempt))
        if len(path) == h * w:
            landing = exit_cell(path[-1] // w, path[-1] % w, h, w, d)
            if d == LAST or landing is not None:
                return [(v // w, v % w) for v in path], landing
        attempt += 1

"""
n을 6 이상 12 이하의 구간 짝수 개로 나누는 함수 (n >= 12)

n이 짝수면 모든 구간이 짝수고, 홀수면 마지막 구간 하나만 홀수다.
그래서 칸 수가 홀수인 블록은 많아야 하나(오른쪽 아래 구석)만 생긴다.
"""
def split_board(n):
    count = 2 * ((n + 8) // 16)
    even = n - n % 2
    base = 2 * (even // (2 * count))
    bigger = (even - base * count) // 2
    sizes = [base + 2] * bigger + [base] * (count - bigger)
    sizes[-1] += n % 2
    return sizes

"""
블록 격자를 한 바퀴 도는 순환 경로에서 블록 (i, j)의 다음 블록 방향을 반환하는 함수

0번 행은 오른쪽으로 가고, 1번 행부터는 1번 열의 오른쪽 영역을 지그재그로 내려간 뒤,
마지막 행에서 0번 열로 넘어가 위로 올라와 처음으로 돌아온다. (행의 수 count가 짝수여야 한다)
순환 경로이므로 시작 블록이 어디든 그 블록부터 한 바퀴 돌면 모든 블록을 지난다.
"""
def next_direction(i, j, count):
    if i == 0:
        return RIGHT if j < count - 1 else DOWN
    if j == 0:
        return UP
    if i % 2 == 1:
        return LEFT if j > 1 or i == count - 1 else DOWN
    return RIGHT if j < count - 1 else DOWN

"""
(r, c)에서 시작하는 나이트 투어가 존재하는지 확인하는 함수

n이 홀수면 (r + c)가 짝수인 칸이 하나 더 많다. 나이트는 두 종류의 칸을 번갈아 밟으므로
적은 쪽에서 출발하면 모든 칸을 방문할 수 없다. n >= 6에서 그 밖의 경우는 항상 가능하다.
"""
def has_tour(n, r, c):
    return n % 2 == 0 or (r + c) % 2 == 0

"""
n x n 체스판에서 (sr, sc)부터 시작하는 나이트 투어를 블록 단위로 만들어 내는 generator

@yield: 블록 하나를 방문하는 순서대로의 (r, c) 목록 (0-indexed, 판 전체 기준 좌표)
"""
def tour(n, sr, sc):
    if n < 12:
        # 블록 하나로 충분한 크기
        yield solve_block(n, n, sr, sc, LAST)[0]
        return

    sizes = split_board(n)
    count = len(sizes)
    origin = [sum(sizes[:i]) for i in range(count)]  # 각 구간의 시작 좌표
    bi = max(i for i in range(count) if origin[i] <= sr)
    bj = max(j for j in range(count) if origin[j] <= sc)
    r, c = sr - origin[bi], sc - origin[bj]  # 블록 안에서의 시작 위치

    cache = {}  # 같은 (블록 크기, 입구 칸, 방향)은 한 번만 푼다
    for remaining in range(count * count - 1, -1, -1):
        h, w = sizes[bi], sizes[bj]
        d = next_direction(bi, bj, count) if remaining else LAST
        key = (h, w, r, c, d)
        if key not in cache:
            cache[key] = solve_block(h, w, r, c, d)
        cells, landing = cache[key]
        r0, c0 = origin[bi], origin[bj]
        yield [(r0 + a, c0 + b) for a, b in cells]
        if remaining:
            # 다음 블록으로 넘어가고, 도착 칸을 그 블록 기준 좌표로 바꾼다
            bi, bj = bi + BLOCK_STEP[d][0], bj + BLOCK_STEP[d][1]
            r, c = r0 + landing[0] - origin[bi], c0 + landing[1] - origin[bj]

def main():
    data = sys.stdin.read().split()
    n, r, c = int(data[0]), int(data[1]), int(data[2])
    r, c = r - 1, c - 1  # 입력은 1-indexed이므로 0-indexed로 변환

    if not has_tour(n, r, c):
        print(-1, -1)
        return

    # 출력이 최대 443,556줄이라 문자열을 모아서 한 번에 쓴다
    rows = [f"{i} " for i in range(1, n + 1)]
    cols = [f"{i}\n" for i in range(1, n + 1)]
    out = []
    for cells in tour(n, r, c):
        out.append("".join([rows[a] + cols[b] for a, b in cells]))
    sys.stdout.write("".join(out))

if __name__ == '__main__':
    main()
