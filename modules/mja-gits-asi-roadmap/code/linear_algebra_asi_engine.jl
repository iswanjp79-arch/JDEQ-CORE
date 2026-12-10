module LinearAlgebraASIEngine

using LinearAlgebra
using Test

export LAVector, LAMatrix, dot_product, magnitude, normalize_vec, cosine_similarity, project_vec, matrix_rank, run_self_test, run_demo

struct LAVector
    components::Vector{Float64}
    function LAVector(vals::AbstractVector{<:Real})
        isempty(vals) && throw(ArgumentError("Vector must contain at least one component"))
        floats = Float64[Float64(v) for v in vals]
        all(isfinite, floats) || throw(ArgumentError("Vector must contain only finite values"))
        new(floats)
    end
end

struct LAMatrix
    data::Matrix{Float64}
    function LAMatrix(rows::AbstractMatrix{<:Real})
        isempty(rows) && throw(ArgumentError("Matrix must be non-empty"))
        floats = Float64[Float64(x) for x in rows]
        all(isfinite, floats) || throw(ArgumentError("Matrix must contain only finite values"))
        new(floats)
    end
end

function dot_product(a::LAVector, b::LAVector)::Float64
    length(a.components) == length(b.components) || throw(DimensionMismatch("Vector dimension mismatch"))
    return dot(a.components, b.components)
end

magnitude(v::LAVector)::Float64 = norm(v.components)

function normalize_vec(v::LAVector; tol::Float64=1e-12)::LAVector
    mag = magnitude(v)
    mag <= tol && throw(ArgumentError("Cannot normalize zero vector"))
    return LAVector(v.components ./ mag)
end

function cosine_similarity(a::LAVector, b::LAVector; tol::Float64=1e-12)::Float64
    denom = magnitude(a) * magnitude(b)
    denom <= tol && throw(ArgumentError("Cosine similarity undefined for zero vector"))
    return clamp(dot_product(a, b) / denom, -1.0, 1.0)
end

function project_vec(a::LAVector, b::LAVector; tol::Float64=1e-12)::LAVector
    length(a.components) == length(b.components) || throw(DimensionMismatch("Vector dimension mismatch"))
    denom = dot_product(b, b)
    denom <= tol * tol && throw(ArgumentError("Cannot project onto zero vector"))
    scale = dot_product(a, b) / denom
    return LAVector(scale .* b.components)
end

matrix_rank(m::LAMatrix)::Int = rank(m.data)

function run_self_test()
    @testset "LinearAlgebraASIEngine" begin
        a = LAVector([1.0, 2.0, 3.0])
        b = LAVector([4.0, 5.0, 6.0])
        @test dot_product(a, b) == 32.0
        @test isapprox(magnitude(LAVector([3.0, 4.0])), 5.0; atol=1e-12)
        @test isapprox(magnitude(normalize_vec(LAVector([3.0, 4.0]))), 1.0; atol=1e-12)
        @test isapprox(cosine_similarity(LAVector([1.0, 0.0]), LAVector([0.0, 1.0])), 0.0; atol=1e-12)
        proj = project_vec(LAVector([3.0, 4.0]), LAVector([1.0, 0.0]))
        @test proj.components == [3.0, 0.0]
        m = LAMatrix([1.0 2.0; 2.0 4.0])
        @test matrix_rank(m) == 1
    end
    println("JULIA_SELF_TEST_PASS")
end

function run_demo()
    a = LAVector([3.0, 4.0])
    b = LAVector([1.0, 0.0])
    println("vector=", a.components)
    println("projection=", project_vec(a, b).components)
    println("rank=", matrix_rank(LAMatrix([1.0 2.0; 2.0 4.0])))
end

function main(args::Vector{String})
    if "--self-test" in args
        run_self_test()
        return 0
    elseif "--demo" in args
        run_demo()
        return 0
    else
        println("Usage: julia linear_algebra_asi_engine.jl [--self-test|--demo]")
        return 0
    end
end

end

if abspath(PROGRAM_FILE) == @__FILE__
    exit(LinearAlgebraASIEngine.main(ARGS))
end
