export class Tensor {
    data: number[];
    shape: number[];
    strides: number[];

    constructor(data: number[] | number[][], shape?: number[]) {
        if (Array.isArray(data[0])) {
            this.shape = this.getShape(data as any[]);
            this.data = this.flatten(data as any[]);
        } else {
            this.data = data as number[];
            this.shape = shape || [this.data.length];
        }
        this.strides = this.computeStrides(this.shape);
    }

    getShape(data: any[]): number[] {
        if (!Array.isArray(data)) return [];
        const shape = [data.length];
        if (data.length > 0) shape.push(...this.getShape(data[0]));
        return shape;
    }

    flatten(data: any[]): number[] {
        if (!Array.isArray(data)) return [data];
        let res: number[] = [];
        for (const item of data) res = res.concat(this.flatten(item));
        return res;
    }

    computeStrides(shape: number[]): number[] {
        const strides = [];
        let acc = 1;
        for (let i = shape.length - 1; i >= 0; i--) {
            strides[i] = acc;
            acc *= shape[i];
        }
        return strides;
    }

    tolist(): any {
        if (this.shape.length === 0) return this.data[0];
        const build = (prefix: number, shape: number[], strides: number[]): any => {
            if (shape.length === 0) return this.data[prefix];
            const res = [];
            for (let i = 0; i < shape[0]; i++) {
                res.push(build(prefix + i * strides[0], shape.slice(1), strides.slice(1)));
            }
            return res;
        };
        return build(0, this.shape, this.strides);
    }

    add(other: Tensor): Tensor {
        const outShape = Tensor.broadcastShapes(this.shape, other.shape);
        const a = this.broadcastTo(outShape);
        const b = other.broadcastTo(outShape);
        const resData = [];
        for (let i = 0; i < a.data.length; i++) resData.push(a.data[i] + b.data[i]);
        return new Tensor(resData, outShape);
    }

    static broadcastShapes(s1: number[], s2: number[]): number[] {
        const res = [];
        const maxLen = Math.max(s1.length, s2.length);
        for (let i = 0; i < maxLen; i++) {
            const d1 = s1[s1.length - 1 - i] || 1;
            const d2 = s2[s2.length - 1 - i] || 1;
            if (d1 === 1) res.unshift(d2);
            else if (d2 === 1) res.unshift(d1);
            else if (d1 === d2) res.unshift(d1);
            else throw new Error("Cannot broadcast");
        }
        return res;
    }

    broadcastTo(targetShape: number[]): Tensor {
        const outData = [];
        const getElement = (idx: number[]) => {
            const realIdx = idx.map((i, j) => this.shape[j] === 1 ? 0 : i);
            const offset = realIdx.reduce((acc, v, i) => acc + v * this.strides[i], 0);
            return this.data[offset];
        };
        const it = (shape: number[], prefix: number[] = []): void => {
            if (shape.length === 0) {
                outData.push(getElement(prefix));
                return;
            }
            for (let i = 0; i < shape[0]; i++) it(shape.slice(1), [...prefix, i]);
        };
        it(targetShape);
        return new Tensor(outData, targetShape);
    }
}