# PCA implementation from scratch in Julia
using LinearAlgebra
using Statistics

struct PCA
    n_components::Int
    mean::Union{Vector{Float64}, Nothing}
    components::Union{Matrix{Float64}, Nothing}
    explained_variance::Union{Vector{Float64}, Nothing}
end

function PCA(n_components::Int=2)
    return PCA(n_components, nothing, nothing, nothing)
end

function fit(pca::PCA, X::Matrix{Float64})
    n_samples, n_features = size(X)
    if n_samples == 0 || n_features == 0
        error("Empty dataset.")
    end
    
    mean_vec = mean(X, dims=1) |> vec
    X_centered = X .- mean_vec'
    
    cov_mat = (X_centered' * X_centered) ./ max(1, n_samples - 1)
    
    vals, vecs = eigen(cov_mat)
    sorted_indices = sortperm(vals, rev=true)
    
    n_comp = min(pca.n_components, n_features)
    
    pca = PCA(n_comp, mean_vec, vecs[:, sorted_indices[1:n_comp]], vals[sorted_indices[1:n_comp]])
    return pca
end

function transform(pca::PCA, X::Matrix{Float64})
    if pca.mean === nothing || pca.components === nothing
        error("PCA not fitted.")
    end
    X_centered = X .- pca.mean'
    return X_centered * pca.components
end

function inverse_transform(pca::PCA, Z::Matrix{Float64})
    if pca.mean === nothing || pca.components === nothing
        error("PCA not fitted.")
    end
    return (Z * pca.components') .+ pca.mean'
end

function reconstruction_error(pca::PCA, X::Matrix{Float64})
    X_rec = inverse_transform(pca, transform(pca, X))
    return mean((X .- X_rec).^2)
end