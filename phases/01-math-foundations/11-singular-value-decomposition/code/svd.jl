using LinearAlgebra, Statistics, Random

function _validate_matrix(A::Matrix{Float64})
    if isempty(A)
        error("Matrix must be non-empty")
    end
    if any(isnan, A) || any(isinf, A)
        error("Matrix must not contain NaN or Inf")
    end
    return A
end

function power_iteration_svd(A::Matrix{Float64}, k::Int=2, max_iter::Int=1000, tol::Float64=1e-10, seed::Int=42)
    A = _validate_matrix(A)
    m, n = size(A)
    U = zeros(m, k)
    S = zeros(k)
    Vt = zeros(k, n)
    
    rng = MersenneTwister(seed)
    A_temp = copy(A)
    
    for i in 1:k
        v = rand(rng, n)
        v = v / norm(v)
        
        converged = false
        for iteration in 1:max_iter
            u = A_temp * v
            u_norm = norm(u)
            if u_norm < tol; break; end
            u = u / u_norm
            
            v_new = A_temp' * u
            v_norm = norm(v_new)
            if v_norm < tol; break; end
            v_new = v_new / v_norm
            
            for j in 1:(i-1)
                v_new = v_new - dot(v_new, Vt[j, :]) * Vt[j, :]
            end
            v_norm = norm(v_new)
            if v_norm < tol; break; end
            v_new = v_new / v_norm
            
            if abs(dot(v, v_new) - 1.0) < tol
                v = v_new
                converged = true
                break
            end
            v = v_new
        end
        
        if !converged
            error("Power iteration did not converge in $max_iter iterations.")
        end
        
        u = A_temp * v
        sigma = norm(u)
        if sigma > tol
            u = u / sigma
            U[:, i] = u
            S[i] = sigma
            Vt[i, :] = v
            A_temp = A_temp - sigma * u * v'
        end
    end
    return U, S, Vt
end

function truncated_svd(A::Matrix{Float64}, k::Int, max_iter::Int=1000, tol::Float64=1e-10, seed::Int=42)
    return power_iteration_svd(A, k, max_iter, tol, seed)
end

function reconstruct_svd(U::Matrix{Float64}, S::Vector{Float64}, Vt::Matrix{Float64})
    return U * Diagonal(S) * Vt
end

function compression_metrics(original::Matrix{Float64}, reconstructed::Matrix{Float64}, k::Int)
    original = _validate_matrix(original)
    m, n = size(original)
    original_elements = m * n
    compressed_elements = k * (m + n + 1)
    compression_ratio = original_elements / compressed_elements
    frobenius_error = norm(original - reconstructed)
    relative_error = frobenius_error / norm(original)
    return Dict(
        "frobenius_error" => frobenius_error,
        "relative_error" => relative_error,
        "original_elements" => original_elements,
        "compressed_elements" => compressed_elements,
        "compression_ratio" => compression_ratio
    )
end

function pseudoinverse_svd(A::Matrix{Float64}, k::Union{Int, Nothing}=nothing, rcond::Float64=1e-10)
    A = _validate_matrix(A)
    U, S, Vt = k === nothing ? svd(A) : power_iteration_svd(A, k)
    S_inv = zeros(length(S))
    for i in 1:length(S)
        if S[i] > rcond
            S_inv[i] = 1.0 / S[i]
        end
    end
    return Vt' * Diagonal(S_inv) * U'
end

function least_squares_svd(A::Matrix{Float64}, b::Vector{Float64}, k::Union{Int, Nothing}=nothing)
    A_pinv = pseudoinverse_svd(A, k)
    return A_pinv * b
end

function pca_from_svd(X::Matrix{Float64}, k::Int)
    X = _validate_matrix(X)
    mean_vec = mean(X, dims=1)
    X_centered = X .- mean_vec
    U, S, Vt = svd(X_centered)
    return U[:, 1:k], S[1:k], Vt[1:k, :], vec(mean_vec)
end

function lsa_project(docs_matrix::Matrix{Float64}, k::Int)
    docs_matrix = _validate_matrix(docs_matrix)
    U, S, Vt = svd(docs_matrix)
    return U[:, 1:k] * Diagonal(S[1:k])
end