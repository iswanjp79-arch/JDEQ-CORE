// PCA implementation from scratch in TypeScript
export class PCA {
    private nComponents: number;
    private mean: number[] | null = null;
    private components: number[][] | null = null;
    private explainedVariance: number[] | null = null;

    constructor(nComponents: number = 2) {
        this.nComponents = nComponents;
    }

    public fit(X: number[][]): this {
        const nSamples = X.length;
        const nFeatures = X[0].length;
        if (nSamples === 0 || nFeatures === 0) throw new Error("Empty dataset.");

        this.mean = Array(nFeatures).fill(0);
        for (let i = 0; i < nFeatures; i++) {
            let sum = 0;
            for (let j = 0; j < nSamples; j++) sum += X[j][i];
            this.mean[i] = sum / nSamples;
        }

        const XCentered = X.map(row => row.map((val, i) => val - this.mean![i]));
        
        const cov: number[][] = Array(nFeatures).fill(0).map(() => Array(nFeatures).fill(0));
        for (let i = 0; i < nFeatures; i++) {
            for (let j = i; j < nFeatures; j++) {
                let val = 0;
                for (let k = 0; k < nSamples; k++) {
                    val += XCentered[k][i] * XCentered[k][j];
                }
                val /= Math.max(1, nSamples - 1);
                cov[i][j] = val;
                cov[j][i] = val;
            }
        }

        const dot = (u: number[], v: number[]) => u.reduce((acc, val, i) => acc + val * v[i], 0);
        const norm = (v: number[]) => Math.sqrt(dot(v, v));
        const normalize = (v: number[]) => {
            const n = norm(v);
            return n > 0 ? v.map(x => x / n) : v;
        };

        const nComp = Math.min(this.nComponents, nFeatures);
        this.components = [];
        this.explainedVariance = [];
        
        let covCopy = cov.map(row => [...row]);

        for (let c = 0; c < nComp; c++) {
            let v = Array.from({length: nFeatures}, (_, i) => i + 1);
            v = normalize(v);

            for (let iter = 0; iter < 100; iter++) {
                let vNext = Array(nFeatures).fill(0);
                for (let i = 0; i < nFeatures; i++) {
                    for (let j = 0; j < nFeatures; j++) {
                        vNext[i] += covCopy[i][j] * v[j];
                    }
                }
                vNext = normalize(vNext);
                if (Math.abs(dot(v, vNext) - 1.0) < 1e-9) break;
                v = vNext;
            }

            let eigenvalue = 0;
            let covV = Array(nFeatures).fill(0);
            for (let i = 0; i < nFeatures; i++) {
                for (let j = 0; j < nFeatures; j++) {
                    covV[i] += covCopy[i][j] * v[j];
                }
            }
            eigenvalue = dot(v, covV);

            this.components.push(v);
            this.explainedVariance.push(eigenvalue);

            for (let i = 0; i < nFeatures; i++) {
                for (let j = 0; j < nFeatures; j++) {
                    covCopy[i][j] -= eigenvalue * v[i] * v[j];
                }
            }
        }
        return this;
    }

    public transform(X: number[][]): number[][] {
        if (!this.mean || !this.components) throw new Error("PCA not fitted.");
        const XCentered = X.map(row => row.map((val, i) => val - this.mean![i]));
        return XCentered.map(row => {
            return this.components!.map(comp => {
                return row.reduce((acc, val, i) => acc + val * comp[i], 0);
            });
        });
    }

    public fitTransform(X: number[][]): number[][] {
        return this.fit(X).transform(X);
    }

    public inverseTransform(Z: number[][]): number[][] {
        if (!this.mean || !this.components) throw new Error("PCA not fitted.");
        return Z.map(row => {
            const res = Array(this.mean!.length).fill(0);
            for (let c = 0; c < this.components!.length; c++) {
                for (let i = 0; i < this.mean!.length; i++) {
                    res[i] += row[c] * this.components![c][i];
                }
            }
            return res.map((val, i) => val + this.mean![i]);
        });
    }

    public reconstructionError(X: number[][]): number {
        const X_rec = this.inverseTransform(this.transform(X));
        let mse = 0;
        for (let i = 0; i < X.length; i++) {
            for (let j = 0; j < X[0].length; j++) {
                mse += Math.pow(X[i][j] - X_rec[i][j], 2);
            }
        }
        return mse / (X.length * X[0].length);
    }
}