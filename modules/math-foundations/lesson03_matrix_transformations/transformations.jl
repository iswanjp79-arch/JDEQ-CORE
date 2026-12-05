# Lesson 03 - Matrix Transformations, Eigen Analysis & Geometric Operators (Julia)
# Standard library only: LinearAlgebra + Test. No Pkg.add.

using LinearAlgebra
using Test

rotation_2d(θ) = [cos(θ) -sin(θ); sin(θ) cos(θ)]
scaling_2d(sx, sy) = [sx 0.0; 0.0 sy]
shear_x_2d(k) = [1.0 k; 0.0 1.0]
shear_y_2d(k) = [1.0 0.0; k 1.0]
shear_2d(kx, ky) = shear_y_2d(ky) * shear_x_2d(kx)
reflection_x_2d() = [1.0 0.0; 0.0 -1.0]
reflection_y_2d() = [-1.0 0.0; 0.0 1.0]

function rotation_3d_x(θ)
    c, s = cos(θ), sin(θ)
    return [1.0 0.0 0.0; 0.0 c -s; 0.0 s c]
end

function rotation_3d_y(θ)
    c, s = cos(θ), sin(θ)
    return [c 0.0 s; 0.0 1.0 0.0; -s 0.0 c]
end

function rotation_3d_z(θ)
    c, s = cos(θ), sin(θ)
    return [c -s 0.0; s c 0.0; 0.0 0.0 1.0]
end

function transform_point(M, p)
    size(M, 2) == length(p) ||
        throw(ArgumentError("Dimension mismatch: matrix has $(size(M,2)) cols, point has $(length(p)) components"))
    return M * p
end

transform_points(M, points) = [transform_point(M, p) for p in points]

function compose(transforms...)
    isempty(transforms) && throw(ArgumentError("compose() requires at least one transform"))
    result = transforms[1]
    for t in transforms[2:end]
        result = t * result
    end
    return result
end

function det_2x2(M)
    size(M) == (2, 2) || throw(ArgumentError("det_2x2 requires a 2x2 matrix"))
    return M[1,1]*M[2,2] - M[1,2]*M[2,1]
end

function eigenvalues_2x2(M)
    size(M) == (2, 2) || throw(ArgumentError("eigenvalues_2x2 requires a 2x2 matrix"))
    a, b = M[1,1], M[1,2]
    c, d = M[2,1], M[2,2]
    tr = a + d
    det = a*d - b*c
    disc = tr^2 - 4.0*det
    if disc < -1e-12
        re = tr / 2.0
        im = sqrt(-disc) / 2.0
        return (complex(re, im), complex(re, -im))
    elseif disc < 1e-12
        return (tr / 2.0, tr / 2.0)
    else
        sq = sqrt(disc)
        return ((tr + sq) / 2.0, (tr - sq) / 2.0)
    end
end

function eigenvector_2x2(M, λ)
    λ isa Complex && throw(ArgumentError("EIGENVECTOR_REQUIRES_REAL_EIGENVALUE"))
    size(M) == (2, 2) || throw(ArgumentError("eigenvector_2x2 requires a 2x2 matrix"))
    m11 = M[1,1] - λ
    m12 = M[1,2]
    m21 = M[2,1]
    m22 = M[2,2] - λ
    local vx, vy
    if abs(m11) > 1e-12 || abs(m12) > 1e-12
        vx, vy = -m12, m11
    elseif abs(m21) > 1e-12 || abs(m22) > 1e-12
        vx, vy = -m22, m21
    else
        vx, vy = 1.0, 0.0
    end
    n = hypot(vx, vy)
    n < 1e-12 && throw(ArgumentError("ZERO_EIGENVECTOR"))
    return [vx/n, vy/n]
end

function eigendecomposition_2x2(M)
    size(M) == (2, 2) || throw(ArgumentError("eigendecomposition_2x2 requires a 2x2 matrix"))
    a, b = M[1,1], M[1,2]
    c, d = M[2,1], M[2,2]
    if abs(b) < 1e-12 && abs(c) < 1e-12 && abs(a - d) < 1e-12
        V = Matrix{Float64}(I, 2, 2)
        D = [a 0.0; 0.0 a]
        return V, D, V
    end
    vals = eigenvalues_2x2(M)
    any(v -> v isa Complex, vals) && throw(ArgumentError("EIGENDECOMPOSITION_REQUIRES_REAL_EIGENVALUES"))
    v1 = eigenvector_2x2(M, vals[1])
    v2 = eigenvector_2x2(M, vals[2])
    V = [v1[1] v2[1]; v1[2] v2[2]]
    if abs(det(V)) < 1e-12
        throw(ArgumentError("EIGENDECOMPOSITION_NOT_DIAGONALIZABLE"))
    end
    D = [vals[1] 0.0; 0.0 vals[2]]
    Vinv = inv(V)
    if !isapprox(V * D * Vinv, M; atol=1e-9)
        throw(ArgumentError("EIGENDECOMPOSITION_VERIFICATION_FAILED"))
    end
    return V, D, Vinv
end

function analyze_rnn_spectral_stability(M)
    vals = eigenvalues_2x2(M)
    rho = maximum(abs.(collect(vals)))
    mode = if rho < 1.0 - 1e-9
        "DECAY"
    elseif rho > 1.0 + 1e-9
        "GROWTH"
    else
        "MARGINAL"
    end
    return Dict(
        "spectral_radius" => rho,
        "eigenvalues" => vals,
        "mode" => mode,
        "note" => "Non-normal matrices may exhibit transient growth even if rho < 1"
    )
end

function mohr_principal_stresses_2d(σx, σy, τxy)
    tensor = [σx τxy; τxy σy]
    vals = sort(collect(eigenvalues_2x2(tensor)); rev=true)
    center = (σx + σy) / 2.0
    radius = sqrt(((σx - σy) / 2.0)^2 + τxy^2)
    return Dict(
        "sigma_1" => vals[1],
        "sigma_2" => vals[2],
        "center" => center,
        "radius" => radius,
        "max_shear" => radius
    )
end

function run_self_test()
    @testset "Lesson 03 Julia self-test" begin
        R = rotation_2d(π/2)
        @test isapprox(transform_point(R, [1.0, 0.0]), [0.0, 1.0]; atol=1e-9)

        S = scaling_2d(2.0, 3.0)
        @test isapprox(transform_point(S, [1.0, 1.0]), [2.0, 3.0]; atol=1e-9)

        @test isapprox(det_2x2(shear_x_2d(0.5)), 1.0; atol=1e-9)
        @test isapprox(det_2x2(shear_y_2d(0.5)), 1.0; atol=1e-9)
        @test isapprox(det_2x2(reflection_x_2d()), -1.0; atol=1e-9)

        for R3 in (rotation_3d_x(0.7), rotation_3d_y(0.7), rotation_3d_z(0.7))
            @test isapprox(R3' * R3, Matrix{Float64}(I, 3, 3); atol=1e-9)
            @test isapprox(det(R3), 1.0; atol=1e-9)
        end

        R45 = rotation_2d(π/4)
        Sx = scaling_2d(2.0, 1.0)
        @test !isapprox(Sx * R45, R45 * Sx; atol=1e-6)

        A8 = rotation_2d(0.5)
        B8 = scaling_2d(2.0, 3.0)
        @test isapprox(det(A8 * B8), det(A8) * det(B8); atol=1e-9)

        M9 = [2.0 1.0; 1.0 2.0]
        vals9 = sort(collect(eigenvalues_2x2(M9)); rev=true)
        @test isapprox(vals9[1], 3.0; atol=1e-9)
        @test isapprox(vals9[2], 1.0; atol=1e-9)

        R90 = rotation_2d(π/2)
        vals10 = eigenvalues_2x2(R90)
        @test all(v -> v isa Complex, vals10)
        @test isapprox(abs(vals10[1]), 1.0; atol=1e-9)

        # Reference check against LinearAlgebra.eigen
        F = eigen(M9)
        ref_vals = sort(F.values; rev=true)
        our_vals = sort(collect(eigenvalues_2x2(M9)); rev=true)
        @test isapprox(ref_vals, our_vals; atol=1e-9)

        Md = [1.0 1.0; 0.0 1.0]
        @test_throws ArgumentError eigendecomposition_2x2(Md)

        # Composition order
        T1 = scaling_2d(2.0, 2.0)
        T2 = rotation_2d(π/6)
        T3 = shear_x_2d(0.1)
        combined = compose(T1, T2, T3)
        p = [0.3, -0.7]
        stepwise = transform_point(T3, transform_point(T2, transform_point(T1, p)))
        @test isapprox(stepwise, transform_point(combined, p); atol=1e-9)

        # Mohr
        mohr = mohr_principal_stresses_2d(100.0, 50.0, 25.0)
        @test mohr["sigma_1"] >= mohr["sigma_2"]
        @test isapprox(mohr["center"], 75.0; atol=1e-9)
        @test isapprox(mohr["radius"], sqrt(1250.0); atol=1e-9)
    end
    println("ALL JULIA SELF-TESTS PASSED")
end

function run_demo()
    println("=== Julia demo: 2D rotation 45 deg ===")
    R = rotation_2d(π/4)
    for p in ([0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0])
        println("  ", p, " -> ", transform_point(R, p))
    end
    println("=== Eigen of [[2,1],[1,2]] ===")
    M = [2.0 1.0; 1.0 2.0]
    println("  eigenvalues: ", eigenvalues_2x2(M))
    V, D, Vinv = eigendecomposition_2x2(M)
    println("  V = ", V)
    println("  D = ", D)
    println("  V_inv = ", Vinv)
    println("=== Mohr for sigma_x=100, sigma_y=50, tau_xy=25 ===")
    m = mohr_principal_stresses_2d(100.0, 50.0, 25.0)
    println("  ", m)
end

if "--self-test" in ARGS
    run_self_test()
elseif "--demo" in ARGS
    run_demo()
else
    println("Usage: julia transformations.jl --self-test | --demo")
end