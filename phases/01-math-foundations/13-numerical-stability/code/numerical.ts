export function softmaxStable(x: number[]): number[] {
    const max = Math.max(...x);
    const exps = x.map(v => Math.exp(v - max));
    const sum = exps.reduce((a, b) => a + b, 0);
    return exps.map(v => v / sum);
}
export function logsumexpStable(x: number[]): number {
    const max = Math.max(...x);
    return max + Math.log(x.reduce((acc, v) => acc + Math.exp(v - max), 0));
}
export function crossEntropyStable(logits: number[], target: number): number {
    return -(logits[target] - logsumexpStable(logits));
}
export function numericalGradient(f: (x: number[]) => number, x: number[], h = 1e-5): number[] {
    const grad = new Array(x.length);
    for (let i = 0; i < x.length; i++) {
        const old = x[i];
        x[i] = old + h;
        const fp = f(x);
        x[i] = old - h;
        const fm = f(x);
        grad[i] = (fp - fm) / (2 * h);
        x[i] = old;
    }
    return grad;
}
export function clipByNorm(grad: number[], maxNorm: number): number[] {
    const norm = Math.sqrt(grad.reduce((acc, v) => acc + v * v, 0));
    return norm > maxNorm ? grad.map(v => v * (maxNorm / norm)) : grad;
}
export function welfordVariance(x: number[], ddof = 0): number {
    let mean = 0.0, M2 = 0.0;
    for (let i = 0; i < x.length; i++) {
        const delta = x[i] - mean;
        mean += delta / (i + 1);
        M2 += delta * (x[i] - mean);
    }
    if (x.length <= ddof) throw new Error("ddof too large");
    return M2 / (x.length - ddof);
}
