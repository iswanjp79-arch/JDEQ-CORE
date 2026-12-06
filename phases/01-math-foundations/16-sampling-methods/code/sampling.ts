export class SeededRandom {
    private state: number;

    constructor(seed: number) {
        this.state = (seed >>> 0) || 1;
    }

    next(): number {
        this.state = (this.state * 1664525 + 1013904223) >>> 0;
        return this.state / 4294967296;
    }

    gauss(mu: number = 0, sigma: number = 1): number {
        let u1 = this.next();
        let u2 = this.next();
        while (u1 === 0) u1 = this.next();
        const z = Math.sqrt(-2 * Math.log(u1)) * Math.cos(2 * Math.PI * u2);
        return mu + sigma * z;
    }
}

export function sampleUniform(a: number, b: number, rng: SeededRandom): number {
    if (a >= b) throw new Error("a must be < b");
    return a + (b - a) * rng.next();
}

export function sampleExponentialInverseCdf(lam: number, rng: SeededRandom): number {
    if (lam <= 0) throw new Error("lam must be > 0");
    let u = rng.next();
    while (u === 0) u = rng.next();
    return -Math.log(1 - u) / lam;
}

export function sampleCauchyInverseCdf(x0: number, gamma: number, rng: SeededRandom): number {
    if (gamma <= 0) throw new Error("gamma must be > 0");
    let u = rng.next();
    while (u === 0 || u === 1) u = rng.next();
    return x0 + gamma * Math.tan(Math.PI * (u - 0.5));
}

export function sampleCategorical(probs: number[], rng: SeededRandom): number {
    const total = probs.reduce((a, b) => a + b, 0);
    if (total <= 0) throw new Error("probs must sum to > 0");
    const u = rng.next() * total;
    let cum = 0;
    for (let i = 0; i < probs.length; i++) {
        cum += probs[i];
        if (u <= cum) return i;
    }
    return probs.length - 1;
}

export function rejectionSample(
    targetDensity: (x: number) => number,
    proposalSampler: (rng: SeededRandom) => number,
    proposalDensity: (x: number) => number,
    M: number,
    rng: SeededRandom,
    maxAttempts: number = 10000
): number {
    if (M <= 0) throw new Error("M must be > 0");
    for (let i = 0; i < maxAttempts; i++) {
        const x = proposalSampler(rng);
        const q = proposalDensity(x);
        if (q <= 0) throw new Error("proposalDensity must be > 0");
        const u = rng.next();
        if (u * M * q <= targetDensity(x)) return x;
    }
    throw new Error("rejectionSample exceeded maxAttempts");
}

export function importanceSamplingEstimate(
    f: (x: number) => number,
    targetDensity: (x: number) => number,
    proposalSampler: (rng: SeededRandom) => number,
    proposalDensity: (x: number) => number,
    n: number,
    rng: SeededRandom
): number {
    if (n <= 0) throw new Error("n must be > 0");
    let total = 0;
    for (let i = 0; i < n; i++) {
        const x = proposalSampler(rng);
        const q = proposalDensity(x);
        if (q <= 0) throw new Error("proposalDensity must be > 0");
        total += (targetDensity(x) / q) * f(x);
    }
    return total / n;
}

export function selfNormalizedImportanceSampling(
    f: (x: number) => number,
    targetDensity: (x: number) => number,
    proposalSampler: (rng: SeededRandom) => number,
    proposalDensity: (x: number) => number,
    n: number,
    rng: SeededRandom
): number {
    if (n <= 0) throw new Error("n must be > 0");
    let num = 0, den = 0;
    for (let i = 0; i < n; i++) {
        const x = proposalSampler(rng);
        const q = proposalDensity(x);
        if (q <= 0) throw new Error("proposalDensity must be > 0");
        const w = targetDensity(x) / q;
        num += w * f(x);
        den += w;
    }
    if (den <= 0) throw new Error("denominator must be > 0");
    return num / den;
}

export function monteCarloPi(n: number, rng: SeededRandom): number {
    let inside = 0;
    for (let i = 0; i < n; i++) {
        const x = rng.next() * 2 - 1;
        const y = rng.next() * 2 - 1;
        if (x * x + y * y <= 1) inside++;
    }
    return 4 * inside / n;
}

export function monteCarloIntegral(f: (x: number) => number, a: number, b: number, n: number, rng: SeededRandom): number {
    let total = 0;
    for (let i = 0; i < n; i++) {
        const x = a + (b - a) * rng.next();
        total += f(x);
    }
    return (b - a) * total / n;
}

export function metropolisHastings(
    targetDensity: (x: number) => number,
    init: number,
    n: number,
    proposalStd: number,
    rng: SeededRandom
): number[] {
    const samples = [init];
    let current = init;
    for (let i = 1; i < n; i++) {
        const proposal = current + rng.gauss(0, proposalStd);
        const den = targetDensity(current) || 1e-30;
        const ratio = targetDensity(proposal) / den;
        if (rng.next() < Math.min(1, ratio)) current = proposal;
        samples.push(current);
    }
    return samples;
}

export function gibbsSampling2d(
    condXGivenY: (y: number, rng: SeededRandom) => number,
    condYGivenX: (x: number, rng: SeededRandom) => number,
    init: [number, number],
    n: number,
    rng: SeededRandom
): Array<[number, number]> {
    const samples: Array<[number, number]> = [];
    let [x, y] = init;
    for (let i = 0; i < n; i++) {
        x = condXGivenY(y, rng);
        y = condYGivenX(x, rng);
        samples.push([x, y]);
    }
    return samples;
}

export function softmax(logits: number[]): number[] {
    if (logits.length === 0) throw new Error("logits must be non-empty");
    const m = Math.max(...logits);
    const exps = logits.map(v => Math.exp(v - m));
    const total = exps.reduce((a, b) => a + b, 0);
    return exps.map(e => e / total);
}

export function temperatureSample(logits: number[], temperature: number, rng: SeededRandom): number {
    if (temperature <= 0) throw new Error("temperature must be > 0");
    const scaled = logits.map(l => l / temperature);
    return sampleCategorical(softmax(scaled), rng);
}

export function topKSample(logits: number[], k: number, rng: SeededRandom): number {
    if (k <= 0 || k > logits.length) throw new Error("k must be in [1, logits.length]");
    const indexed = logits.map((v, i) => [i, v] as [number, number])
        .sort((a, b) => (b[1] - a[1]) || (a[0] - b[0])).slice(0, k);
    const topLogits = indexed.map(p => p[1]);
    const pick = sampleCategorical(softmax(topLogits), rng);
    return indexed[pick][0];
}

export function topPSample(logits: number[], p: number, rng: SeededRandom): number {
    if (p <= 0 || p > 1) throw new Error("p must be in (0, 1]");
    const probsAll = softmax(logits);
    const indexed = logits.map((v, i) => [i, v] as [number, number])
        .sort((a, b) => (b[1] - a[1]) || (a[0] - b[0]));
    const selected: number[] = [];
    let cum = 0;
    for (const [i] of indexed) {
        selected.push(i);
        cum += probsAll[i];
        if (cum >= p) break;
    }
    const selLogits = selected.map(i => logits[i]);
    const pick = sampleCategorical(softmax(selLogits), rng);
    return selected[pick];
}

export function reparamSample(mu: number, sigma: number, rng: SeededRandom): number {
    if (sigma < 0) throw new Error("sigma must be >= 0");
    return mu + sigma * rng.gauss(0, 1);
}

export function reparamGradient(x: number, mu: number, sigma: number): [number, number] {
    if (sigma <= 0) throw new Error("sigma must be > 0");
    return [1.0, (x - mu) / sigma];
}

export function gumbelSample(rng: SeededRandom): number {
    let u = rng.next();
    while (u === 0 || u === 1) u = rng.next();
    return -Math.log(-Math.log(u));
}

export function gumbelSoftmax(logits: number[], temperature: number, rng: SeededRandom): number[] {
    if (temperature <= 0) throw new Error("temperature must be > 0");
    const perturbed = logits.map(l => l + gumbelSample(rng));
    return softmax(perturbed.map(v => v / temperature));
}

export function stratifiedSample1d(a: number, b: number, nStrata: number, rng: SeededRandom): number[] {
    if (nStrata <= 0) throw new Error("nStrata must be > 0");
    if (a >= b) throw new Error("a must be < b");
    const width = (b - a) / nStrata;
    const out: number[] = [];
    for (let i = 0; i < nStrata; i++) {
        out.push(a + i * width + rng.next() * width);
    }
    return out;
}

export function ddpmForwardStep(x0: number, beta: number, rng: SeededRandom): [number, number] {
    if (beta < 0 || beta > 1) throw new Error("beta must be in [0, 1]");
    const alpha = 1 - beta;
    const eps = rng.gauss(0, 1);
    return [Math.sqrt(alpha) * x0 + Math.sqrt(beta) * eps, eps];
}
