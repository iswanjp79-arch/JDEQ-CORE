using LinearAlgebra
using Random

function power_iteration_svd(A, max_iter=1000, tol=1e-10, seed=42)
    m, n = size(A)
    k = min(m, n)
    U = zeros(m, k)
    S = zeros(k)
    V = zeros(n, k)
    A_work = copy(A)
    for i in 1:k
        rng = MersenneTwister(i + seed)
        v = randn(rng, n)
        v ./= norm(v)
        for _ in 1:max_iter
            u = A_work * v
            u_norm = norm(u)
            u_norm < tol && break
            u ./= u_norm
            v_new = A_work' * u
            v_new ./= norm(v_new)
            change = norm(v .- v_new)
            v = v_new
            change < tol && break
        end
        u = A_work * v
        sigma = norm(u)
        sigma < tol && continue
        u ./= sigma
        S[i] = sigma
        U[:, i] = u
        V[:, i] = v
        A_work .-= sigma .* (u * v')
    end
    return U, S, V
end

function truncated_reconstruction(A, k; max_iter=1000, tol=1e-10)
    U, S, V = power_iteration_svd(A, max_iter, tol)
    return U[:, 1:k] * Diagonal(S[1:k]) * V[:, 1:k]'
end

function pseudoinverse_svd(A; tol=1e-10)
    U, S, V = power_iteration_svd(A)
    S_inv = [s > tol ? 1/s : 0.0 for s in S]
    return V * Diagonal(S_inv) * U'
end

if abspath(PROGRAM_FILE) == @__FILE__
    A = [1.0 2.0; 3.0 4.0]
    U, S, V = power_iteration_svd(A)
    println("SVD of [1 2; 3 4]: S = ", S)
end
