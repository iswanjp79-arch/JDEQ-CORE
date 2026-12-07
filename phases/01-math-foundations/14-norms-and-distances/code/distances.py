import math

def l1_norm(x):
    return sum(abs(v) for v in x)

def l2_norm(x):
    return math.sqrt(sum(v * v for v in x))

def lp_norm(x, p):
    if p <= 0: raise ValueError("p must be > 0")
    if math.isinf(p): return max(abs(v) for v in x)
    return sum(abs(v) ** p for v in x) ** (1.0 / p)

def linf_norm(x):
    return max(abs(v) for v in x)

def l1_distance(x, y):
    return sum(abs(a - b) for a, b in zip(x, y))

def l2_distance(x, y):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(x, y)))

def linf_distance(x, y):
    return max(abs(a - b) for a, b in zip(x, y))

def cosine_similarity(x, y):
    dot = sum(a * b for a, b in zip(x, y))
    nx = l2_norm(x)
    ny = l2_norm(y)
    if nx == 0 or ny == 0: return 0.0
    return dot / (nx * ny)

def cosine_distance(x, y):
    return 1.0 - cosine_similarity(x, y)

def dot_product(x, y):
    return sum(a * b for a, b in zip(x, y))

def cholesky(matrix):
    n = len(matrix)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                L[i][j] = math.sqrt(matrix[i][i] - s)
            else:
                L[i][j] = (matrix[i][j] - s) / L[j][j]
    return L

def mahalanobis_distance(x, y, cov):
    diff = [a - b for a, b in zip(x, y)]
    L = cholesky(cov)
    n = len(L)
    z = [0.0] * n
    for i in range(n):
        s = sum(L[i][j] * z[j] for j in range(i))
        z[i] = (diff[i] - s) / L[i][i]
    return math.sqrt(sum(v * v for v in z))

def jaccard_similarity(x, y):
    set_x = set(x)
    set_y = set(y)
    inter = len(set_x & set_y)
    union = len(set_x | set_y)
    if union == 0: return 1.0
    return inter / union

def jaccard_distance(x, y):
    return 1.0 - jaccard_similarity(x, y)

def edit_distance(s1, s2):
    m, n = len(s1), len(s2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1): dp[i][0] = i
    for j in range(n + 1): dp[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if s1[i - 1] == s2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
    return dp[m][n]

def kl_divergence(p, q):
    if len(p) != len(q): raise ValueError("len mismatch")
    return sum(pi * math.log(pi / qi) for pi, qi in zip(p, q) if pi > 0)

def wasserstein_1d(u_values, v_values):
    u_sorted = sorted(u_values)
    v_sorted = sorted(v_values)
    return sum(abs(a - b) for a, b in zip(u_sorted, v_sorted)) / len(u_sorted)

def find_nearest_neighbor(query, candidates, distance_func):
    return min(range(len(candidates)), key=lambda i: distance_func(query, candidates[i]))

def embedding_similarity_search(query, embeddings, distance_func, top_k=1):
    dists = [(i, distance_func(query, e)) for i, e in enumerate(embeddings)]
    dists.sort(key=lambda x: x[1])
    return [i for i, _ in dists[:top_k]]

def nearest_neighbor_disagreement_demo():
    return [0, 1, 2, 3]
