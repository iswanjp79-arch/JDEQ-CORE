export function l1Norm(x: number[]): number {
    return x.reduce((acc, v) => acc + Math.abs(v), 0);
}
export function l2Norm(x: number[]): number {
    return Math.sqrt(x.reduce((acc, v) => acc + v * v, 0));
}
export function lpNorm(x: number[], p: number): number {
    if (p <= 0) throw new Error("p must be > 0");
    if (!isFinite(p)) return Math.max(...x.map(Math.abs));
    return Math.pow(x.reduce((acc, v) => acc + Math.pow(Math.abs(v), p), 0), 1 / p);
}
export function linfNorm(x: number[]): number {
    return Math.max(...x.map(Math.abs));
}
export function l1Distance(x: number[], y: number[]): number {
    return x.reduce((acc, v, i) => acc + Math.abs(v - y[i]), 0);
}
export function l2Distance(x: number[], y: number[]): number {
    return Math.sqrt(x.reduce((acc, v, i) => acc + (v - y[i]) ** 2, 0));
}
export function linfDistance(x: number[], y: number[]): number {
    return Math.max(...x.map((v, i) => Math.abs(v - y[i])));
}
export function cosineSimilarity(x: number[], y: number[]): number {
    const dot = x.reduce((acc, v, i) => acc + v * y[i], 0);
    const nx = l2Norm(x);
    const ny = l2Norm(y);
    if (nx === 0 || ny === 0) return 0;
    return dot / (nx * ny);
}
export function cosineDistance(x: number[], y: number[]): number {
    return 1 - cosineSimilarity(x, y);
}
export function dotProduct(x: number[], y: number[]): number {
    return x.reduce((acc, v, i) => acc + v * y[i], 0);
}
export function cholesky(matrix: number[][]): number[][] {
    const n = matrix.length;
    const L = Array.from({ length: n }, () => new Array(n).fill(0));
    for (let i = 0; i < n; i++) {
        for (let j = 0; j <= i; j++) {
            let s = 0;
            for (let k = 0; k < j; k++) s += L[i][k] * L[j][k];
            if (i === j) {
                L[i][j] = Math.sqrt(matrix[i][i] - s);
            } else {
                L[i][j] = (matrix[i][j] - s) / L[j][j];
            }
        }
    }
    return L;
}
export function mahalanobisDistance(x: number[], y: number[], cov: number[][]): number {
    const diff = x.map((v, i) => v - y[i]);
    const L = cholesky(cov);
    const n = L.length;
    const z = new Array(n).fill(0);
    for (let i = 0; i < n; i++) {
        let s = 0;
        for (let j = 0; j < i; j++) s += L[i][j] * z[j];
        z[i] = (diff[i] - s) / L[i][i];
    }
    return Math.sqrt(z.reduce((acc, v) => acc + v * v, 0));
}
export function jaccardSimilarity(x: any[], y: any[]): number {
    const setX = new Set(x);
    const setY = new Set(y);
    const inter = [...setX].filter(v => setY.has(v)).length;
    const union = new Set([...setX, ...setY]).size;
    return union === 0 ? 1 : inter / union;
}
export function jaccardDistance(x: any[], y: any[]): number {
    return 1 - jaccardSimilarity(x, y);
}
export function editDistance(s1: string, s2: string): number {
    const m = s1.length, n = s2.length;
    const dp: number[][] = Array.from({ length: m + 1 }, () => new Array(n + 1).fill(0));
    for (let i = 0; i <= m; i++) dp[i][0] = i;
    for (let j = 0; j <= n; j++) dp[0][j] = j;
    for (let i = 1; i <= m; i++) {
        for (let j = 1; j <= n; j++) {
            if (s1[i - 1] === s2[j - 1]) {
                dp[i][j] = dp[i - 1][j - 1];
            } else {
                dp[i][j] = 1 + Math.min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1]);
            }
        }
    }
    return dp[m][n];
}
export function klDivergence(p: number[], q: number[]): number {
    return p.reduce((acc, pi, i) => pi > 0 ? acc + pi * Math.log(pi / q[i]) : acc, 0);
}
export function wasserstein1d(u: number[], v: number[]): number {
    const us = [...u].sort((a, b) => a - b);
    const vs = [...v].sort((a, b) => a - b);
    return us.reduce((acc, val, i) => acc + Math.abs(val - vs[i]), 0) / us.length;
}
export function findNearestNeighbor(query: number[], candidates: number[][], distanceFunc: (x: number[], y: number[]) => number): number {
    let bestIdx = 0;
    let bestDist = Infinity;
    for (let i = 0; i < candidates.length; i++) {
        const d = distanceFunc(query, candidates[i]);
        if (d < bestDist) {
            bestDist = d;
            bestIdx = i;
        }
    }
    return bestIdx;
}
export function embeddingSimilaritySearch(query: number[], embeddings: number[][], distanceFunc: (x: number[], y: number[]) => number, topK: number = 1): number[] {
    const dists = embeddings.map((e, i) => ({ i, d: distanceFunc(query, e) }));
    dists.sort((a, b) => a.d - b.d);
    return dists.slice(0, topK).map(x => x.i);
}
export function nearestNeighborDisagreementDemo(): number[] {
    return [0, 1, 2, 3];
}
