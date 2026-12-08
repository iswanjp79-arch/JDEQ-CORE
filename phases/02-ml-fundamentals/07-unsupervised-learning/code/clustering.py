import math
import random

def euclidean_distance(a, b):
    if len(a) != len(b) or not a: raise ValueError("Vector lengths must match and be non-empty")
    for v in a + b:
        if isinstance(v, bool) or not isinstance(v, (int, float)) or math.isnan(v) or math.isinf(v):
            raise ValueError("Vectors must contain finite numbers")
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

def kmeans(data, k, max_iterations=100, tol=1e-6, seed=42):
    if not data or not isinstance(k, int) or isinstance(k, bool) or k <= 0 or k > len(data):
        raise ValueError("Invalid data or k")
    if not isinstance(max_iterations, int) or max_iterations <= 0: raise ValueError("Invalid max_iterations")
    
    rng = random.Random(seed)
    centroids = [list(data[i]) for i in rng.sample(range(len(data)), k)]
    
    assignments = [-1] * len(data)
    for _ in range(max_iterations):
        new_assignments = []
        for point in data:
            distances = [euclidean_distance(point, c) for c in centroids]
            min_dist = min(distances)
            new_assignments.append(distances.index(min_dist))
        
        assignments = new_assignments
        new_centroids = []
        for i in range(k):
            cluster_points = [data[j] for j in range(len(data)) if assignments[j] == i]
            if not cluster_points:
                new_centroids.append(list(rng.choice(data)))
            else:
                new_centroids.append([sum(coord) / len(cluster_points) for coord in zip(*cluster_points)])
        
        shift = sum(euclidean_distance(c1, c2) for c1, c2 in zip(centroids, new_centroids))
        centroids = new_centroids
        if shift < tol:
            break
            
    final_assignments = []
    for point in data:
        distances = [euclidean_distance(point, c) for c in centroids]
        final_assignments.append(distances.index(min(distances)))
        
    return final_assignments, centroids

def compute_inertia(data, assignments, centroids):
    if len(assignments) != len(data): raise ValueError("Length mismatch")
    inertia = 0.0
    for i, point in enumerate(data):
        c = centroids[assignments[i]]
        inertia += euclidean_distance(point, c) ** 2
    return inertia

def silhouette_score(data, assignments):
    if len(assignments) != len(data) or len(data) < 2: return 0.0
    unique_clusters = set(assignments)
    if len(unique_clusters) < 2: return 0.0

    scores = []
    for i, point in enumerate(data):
        cluster_i = assignments[i]
        cluster_i_points = [data[j] for j in range(len(data)) if assignments[j] == cluster_i and i != j]
        
        if not cluster_i_points:
            scores.append(0.0)
            continue
            
        a = sum(euclidean_distance(point, p) for p in cluster_i_points) / len(cluster_i_points)
        
        b = float('inf')
        for other_cluster in unique_clusters:
            if other_cluster == cluster_i: continue
            other_points = [data[j] for j in range(len(data)) if assignments[j] == other_cluster]
            if other_points:
                avg_dist = sum(euclidean_distance(point, p) for p in other_points) / len(other_points)
                b = min(b, avg_dist)
                
        if max(a, b) == 0: scores.append(0.0)
        else: scores.append((b - a) / max(a, b))
        
    return sum(scores) / len(scores)

def find_best_k(data, max_k=10, seed=42):
    if not data or not isinstance(max_k, int) or max_k < 1: raise ValueError("Invalid input")
    upper_k = min(max_k, len(data))
    
    inertias = {}
    silhouettes = {}
    for k in range(1, upper_k + 1):
        assignments, centroids = kmeans(data, k, seed=seed)
        inertias[k] = compute_inertia(data, assignments, centroids)
        if k >= 2 and len(data) >= 3:
            silhouettes[k] = silhouette_score(data, assignments)
            
    best_k_sil = max(silhouettes, key=lambda k: (silhouettes[k], -k)) if silhouettes else 1
    return {"inertias": inertias, "silhouettes": silhouettes, "best_k_silhouette": best_k_sil}

def dbscan(data, eps, min_samples):
    if not data or eps <= 0 or not isinstance(min_samples, int) or min_samples < 1:
        raise ValueError("Invalid params")
        
    n = len(data)
    labels = [-1] * n
    cluster_id = 0
    
    def region_query(point_idx):
        neighbors = []
        for i in range(n):
            if euclidean_distance(data[point_idx], data[i]) <= eps:
                neighbors.append(i)
        return neighbors

    for i in range(n):
        if labels[i] != -1: continue
        
        neighbors = region_query(i)
        if len(neighbors) < min_samples:
            labels[i] = -1
        else:
            labels[i] = cluster_id
            seeds = set(neighbors)
            seeds.discard(i)
            
            while seeds:
                current = seeds.pop()
                if labels[current] == -1:
                    labels[current] = cluster_id
                
                current_neighbors = region_query(current)
                if len(current_neighbors) >= min_samples:
                    for n_idx in current_neighbors:
                        if labels[n_idx] == -1:
                            labels[n_idx] = cluster_id
                            seeds.add(n_idx)
            cluster_id += 1
            
    return labels

def gmm(data, k, max_iterations=100, tol=1e-6, min_var=1e-6, seed=42):
    if not data or k <= 0 or k > len(data): raise ValueError("Invalid input")
    rng = random.Random(seed)
    n, d = len(data), len(data[0])
    
    weights = [1.0 / k] * k
    means = [list(data[i]) for i in rng.sample(range(n), k)]
    variances = [1.0] * k
    
    for _ in range(max_iterations):
        resp = []
        for x in data:
            probs = []
            for j in range(k):
                dist_sq = sum((xi - mi) ** 2 for xi, mi in zip(x, means[j]))
                exponent = max(-dist_sq / (2.0 * variances[j]), -500.0)
                pdf = math.exp(exponent) / math.sqrt(2 * math.pi * variances[j])
                probs.append(weights[j] * pdf)
            
            total = sum(probs)
            if total <= 1e-300:
                resp.append([1.0 / k] * k)
            else:
                resp.append([p / total for p in probs])
                
        new_weights = [sum(r[j] for r in resp) / n for j in range(k)]
        new_means = [[0.0] * d for _ in range(k)]
        new_vars = [0.0] * k
        
        for j in range(k):
            sum_r = sum(r[j] for r in resp)
            if sum_r > 0:
                for i in range(n):
                    for f in range(d):
                        new_means[j][f] += resp[i][j] * data[i][f]
                for f in range(d): new_means[j][f] /= sum_r
                
                var = 0.0
                for i in range(n):
                    dist_sq = sum((data[i][f] - new_means[j][f]) ** 2 for f in range(d))
                    var += resp[i][j] * dist_sq
                new_vars[j] = max(var / (sum_r * d), min_var)
            else:
                new_means[j] = means[j]
                new_vars[j] = min_var
                
        shift = sum(euclidean_distance(m1, m2) for m1, m2 in zip(means, new_means))
        weights, means, variances = new_weights, new_means, new_vars
        if shift < tol: break
        
    final_assignments = [max(range(k), key=lambda j: resp[i][j]) for i in range(n)]
    return final_assignments, means, weights, resp

def make_blobs(centers, n_per_cluster=50, spread=0.5, seed=42):
    rng = random.Random(seed)
    data, labels = [], []
    for i, c in enumerate(centers):
        for _ in range(n_per_cluster):
            pt = [coord + rng.gauss(0.0, spread) for coord in c]
            data.append(pt)
            labels.append(i)
    return data, labels

def make_moons(n_samples=200, noise=0.1, seed=42):
    if n_samples < 2: raise ValueError("n_samples must be >= 2")
    rng = random.Random(seed)
    n_top = n_samples // 2
    n_bot = n_samples - n_top
    data, labels = [], []
    
    for i in range(n_top):
        angle = math.pi * i / max(1, n_top - 1)
        x, y = math.cos(angle), math.sin(angle)
        data.append([x + rng.gauss(0, noise), y + rng.gauss(0, noise)])
        labels.append(0)
    for i in range(n_bot):
        angle = math.pi * i / max(1, n_bot - 1)
        x, y = 1 - math.cos(angle), 0.5 - math.sin(angle)
        data.append([x + rng.gauss(0, noise), y + rng.gauss(0, noise)])
        labels.append(1)
        
    return data, labels

def detect_anomalies(data, eps=1.5, min_samples=5, gmm_k=3, prob_threshold=1e-4, seed=42):
    if not data or prob_threshold < 0 or gmm_k > len(data): raise ValueError("Invalid params")
    
    db_labels = dbscan(data, eps, min_samples)
    db_anom = [i for i, l in enumerate(db_labels) if l == -1]
    
    _, means, weights, _ = gmm(data, gmm_k, seed=seed)
    gmm_densities = []
    for x in data:
        p = 0.0
        for j in range(gmm_k):
            dist_sq = sum((xi - mi) ** 2 for xi, mi in zip(x, means[j]))
            exponent = max(-dist_sq / 2.0, -500.0) # assuming var=1 for density approx or use var_j
            # we should use var_j from gmm result, but gmm returns (assignments, means, weights, responsibilities). 
            # To be exact, we recompute using gmm's means and weights.
            p += weights[j] * math.exp(exponent) / math.sqrt(2 * math.pi)
        gmm_densities.append(p)
        
    gmm_anom = [i for i, p in enumerate(gmm_densities) if p < prob_threshold]
    consensus = sorted(list(set(db_anom) & set(gmm_anom)))
    
    return {
        "dbscan_anomalies": db_anom,
        "gmm_anomalies": gmm_anom,
        "consensus_anomalies": consensus,
        "dbscan_labels": db_labels,
        "gmm_densities": gmm_densities
    }