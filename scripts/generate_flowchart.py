import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, ArrowStyle

def create_flowchart():
    # Large canvas for generous spacing and zero text overlap
    fig = plt.figure(figsize=(16, 32), dpi=300)
    ax = fig.add_subplot(111)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 260)
    ax.axis('off')

    # Color Palette: Clean Dark Engineering Aerospace Theme
    bg_color = "#070C12"
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)

    c_input_hdr = "#0284C7"       # Sky Blue
    c_fortran_hdr = "#0D9488"     # Teal
    c_aero_hdr = "#2563EB"        # Deep Blue
    c_opt_hdr = "#D97706"         # Amber / Orange
    c_twistr_hdr = "#E11D48"      # Rose / Red
    c_post_hdr = "#8B5CF6"        # Violet (Distinct for Post-Processing)
    c_final_hdr = "#10B981"       # Emerald Green

    text_white = "#F8FAFC"
    text_muted = "#94A3B8"

    # Header Title Block
    ax.text(50, 253.0, "OPST / OPSGER WING AERODYNAMIC OPTIMIZATION", 
            ha='center', va='center', fontsize=22, fontweight='bold', color=text_white)
    ax.text(50, 249.5, "Computational Workflow & Geometrical Airfoil Reconstruction", 
            ha='center', va='center', fontsize=13, fontweight='normal', color="#38BDF8")
    ax.text(50, 246.8, "Strict Technical Lineage: FORTRAN 77 Panel Method  -->  TWISTR  -->  Post-Processing Geometric Lofting", 
            ha='center', va='center', fontsize=10.0, fontstyle='italic', color=text_muted)

    # Raw nodes definition: (title, subtitle, items, type)
    raw_nodes = [
        # 1. INPUT PARAMETERS
        ("INPUT PARAMETERS", "Initial Flight & Wing Definition Files (FILE3)", [
            "• Freestream Mach Number (M = 0.294) & Speed of Sound (a = 340 m/s)",
            "• Angle of Attack sweep (0° to 5° parametric, 9° design point)",
            "• Multi-Constraint Selection (CONSTR = 1..6) & Lift Scaling Factor (ALIF = 1.3)",
            "• Planform Chords: Root c_r = 1.0 m, Mid c_m = 0.555 m, Tip c_t = 0.2 m, Semi-span b/2 = 3.090 m",
            "• Planform Sweeps: Leading-Edge Sweep = 20.0°, Trailing-Edge Sweep = 6.0°",
            "• Initial Camber Ordinates ZS(I) & Initial Surface Slopes AZ(I,J) (flat plate baseline = 0)"
        ], 'input'),

        # 2. GEO2W
        ("GEO2W — WING GEOMETRY GENERATION", "FORTRAN Subroutine: Planform Mapping", [
            "• Transforms reference planform to tapered / swept / cranked wing geometry",
            "• Generates panel corner coordinates XP(I,J) and YP(I,J) for I,J = 1..N+1",
            "• Evaluates local panel sweep angles SASW(I,J) and SPSW(I,J)"
        ], 'fortran'),

        # 3. 9x9 PANEL DISCRETIZATION
        ("9 × 9 AERODYNAMIC PANEL DISCRETIZATION", "Semi-Span Surface Discretization (NT = 81 Control Panels)", [
            "• Semi-span partitioned into N = 9 chordwise panels and N = 9 spanwise strips",
            "• Evaluates 81 aerodynamic control points XK(I,J) and YK(I,J) at 7% chord bias",
            "• Computes individual panel planform areas AREA(k) and strip widths PWIDTH"
        ], 'aero'),

        # 4. SUBSUP
        ("SUBSUP — AERODYNAMIC INFLUENCE MATRIX", "FORTRAN Subroutine: Compressible Downwash Integrals", [
            "• Evaluates Prandtl-Glauert compressible potential flow singularity kernels",
            "• Computes panel downwash influence coefficients a(i,j) across all control points",
            "• Integrates mirrored symmetric reflection (IMAGRY = 1, 2) for centerplane boundary"
        ], 'fortran'),

        # 5. SOLVER
        ("SOLVER — INITIAL AERODYNAMIC SOLUTION", "FORTRAN Subroutine: Singularity System Solver", [
            "• Enforces flow tangency kinematic boundary condition: w_i / U = tan(AZ_i - alpha)",
            "• Assembles 81 x 81 linear influence system: [A] {gamma} = {B}",
            "• Solves circulation strengths gamma_k via Gauss-Seidel with relaxation DELTA = 0.90"
        ], 'fortran'),

        # 6. INITIAL DELTA CP
        ("INITIAL ΔCp DISTRIBUTION", "Unoptimized Lifting Surface Pressure Difference", [
            "• Computes panel pressure difference: Delta Cp = 2 * gamma_k / U = Cp_lower - Cp_upper",
            "• Establishes baseline chordwise and spanwise lifting pressure distribution",
            "• Evaluates local spanwise loading: SUMCL(J) = sum(Delta Cp * AREA)"
        ], 'aero'),

        # 7. INTEGRATION OF PANEL LOADING
        ("INTEGRATION OF PANEL LOADING", "Baseline Aerodynamic Performance Evaluation", [
            "• Baseline Lift Coefficient: C_L = 2 * sum(gamma_k * AREA_k) / (U * S)",
            "• Baseline Induced Drag: C_Di = -2 * sum[gamma_k * AREA_k * sin(AZ_k - alpha)] / (U * S)",
            "• Baseline Pitching Moment (AMX) & Wing Root Bending Moment (AMY)"
        ], 'aero'),

        # 8. MULTI-CONSTRAINT OPTIMIZATION
        ("MULTI-CONSTRAINT OPTIMIZATION SETUP", "Augmented Lagrangian Formulation for Minimum Induced Drag", [
            "• Minimizes induced drag: min D = 0.5 * rho * sum sum [AREA_i * a_ij * gamma_i * gamma_j]",
            "• Subject to target lift: L = ALIF * L_baseline (plus optional My, Mx constraints)",
            "• Assembles augmented Hessian matrix H_ij = AREA_i * a_ij + AREA_j * a_ji (order 83 x 84)"
        ], 'opt'),

        # 9. DISTRS
        ("DISTRS — OPTIMIZED LOADING SOLUTION", "FORTRAN Subroutine: Constrained Matrix Optimizer", [
            "• Direct solution of augmented KKT Lagrangian system [H, A^T; A, 0] {gamma, lambda}^T",
            "• Solves optimized circulation distribution gamma_opt & Lagrange multiplier lambda_0",
            "• Uses Gaussian elimination with full row and column pivoting for numerical stability"
        ], 'fortran'),

        # 10. OPTIMIZED DELTA CP
        ("OPTIMIZED ΔCp DISTRIBUTION", "Optimal Lifting Surface Loading (Target C_Di = 3 * C_D0 = 0.060)", [
            "• Optimal pressure differences: Delta Cp_opt = 2 * gamma_opt / U",
            "• Eliminates leading-edge pressure singularities; establishes smooth chordwise roof-top",
            "• Redistributes spanwise circulation toward optimal elliptical/washout offload"
        ], 'opt'),

        # 11. OPTIMIZED AERODYNAMIC PARAMETERS
        ("OPTIMIZED AERODYNAMIC PARAMETERS", "Performance Comparison at Alpha = 9° Design Point", [
            "• Total Lift Coefficient: C_L = 1.0481 (+30.0% lift augmentation over baseline)",
            "• Induced Drag Coefficient: C_Di = 0.0613 (-51.4% induced drag reduction, matching 3*C_D0)",
            "• Moment Ratios: Pitching Moment R_My = 0.6342 | Root Bending Moment R_Mx = 0.7547"
        ], 'opt'),

        # 12. TWISTR
        ("TWISTR — OPTIMAL GEOMETRY RECONSTRUCTION", "FORTRAN Subroutine: Camber & Twist Separation", [
            "• Computes optimal surface downwash slopes: ZX_i = AREA_i * sum(a_ij * gamma_j)",
            "• Chordwise integration of vertical coordinates: ZZ(I,J) = ZZ(I+1,J) - DIS * AZ(I,J)",
            "• Evaluates spanwise geometric twist: RT(J) = -[ZZ(1,J) - ZZ(N+1,J)] / chord(J)",
            "• Isolates pure sectional camber: CAMBER(I,J) = AZ(I,J) - RT(J)",
            "• Integrates non-dimensional % camber: Z_max = 8.7326% at x/c = 0.4444"
        ], 'twistr'),

        # --- POST-PROCESSING SECTION ---
        # 13. NACA 0009 SUPERIMPOSITION (Post-processing)
        ("POST-PROCESSING: NACA 0009 SUPERIMPOSITION", "Analytical Thickness Lofting Normal to Camber Line", [
            "• Baseline Symmetrical NACA 0009 profile: y_t(x) = 5 * 0.09 * (0.2969*sqrt(x) - 0.1260*x - 0.3516*x² + 0.2843*x³ - 0.1015*x⁴)",
            "• Camber slope angle: theta_c(x) = arctan(dz_c / dx)",
            "• Perpendicular lofting: x_u,l = x -/+ y_t * sin(theta_c),  y_u,l = z_c +/- y_t * cos(theta_c)",
            "• Audited discrete coordinates evaluated at 9 stations (x/c = 0.1111 .. 0.9999, Table II)"
        ], 'post'),

        # 14. CIRCULAR-ENVELOPE LEADING-EDGE SHAPING (Post-processing)
        ("POST-PROCESSING: CIRCULAR-ENVELOPE LE NOSE SHAPING", "Singularity Elimination & Smooth Forebody Closure", [
            "• Resolves open leading-edge boundary gap (x/c < 0.1111) from discrete paneling",
            "• Fits natural cubic splines S_u(x), S_l(x) through Table II coordinate stations",
            "• Inscribes nose circle with reported radius r_LE = 0.020c at center (x_c, y_c) = (0.022c, 0.026c)",
            "• Connects circle smoothly to upper/lower splines via tangent lines enforcing G1 continuity"
        ], 'post'),

        # 15. FINAL CLOSED AIRFOIL
        ("FINAL CLOSED OPTIMIZED AIRFOIL", "Manufacturable UAV Wing Airfoil Profile (Ready for Lofting)", [
            "• Continuous, smooth, singularity-free profile contour from x/c = 0.0 to 1.0",
            "• Preserves 8.73% peak mean camber and 9% structural thickness envelope",
            "• Fully suppresses leading-edge suction spikes; validated for cruise loiter efficiency"
        ], 'final')
    ]

    # Calculate dynamic stacking positions
    nodes = []
    current_y = 241.0
    gap = 2.4

    for title, subtitle, items, ntype in raw_nodes:
        n_items = len(items)
        h = 4.2 + n_items * 1.65
        y_center = current_y - h / 2.0
        nodes.append((y_center, h, title, subtitle, items, ntype))
        current_y -= (h + gap)

    # Post-Processing Container Box coordinates
    post_y_top = nodes[12][0] + nodes[12][1]/2.0 + 4.6
    post_y_bot = nodes[14][0] - nodes[14][1]/2.0 - 1.8
    post_h = post_y_top - post_y_bot

    post_box = FancyBboxPatch((5.5, post_y_bot), 89, post_h, boxstyle="round,pad=1.2,rounding_size=2.0",
                             facecolor="#120D22", edgecolor="#7C3AED", linewidth=2.2, linestyle="--", zorder=1)
    ax.add_patch(post_box)
    ax.text(8.5, post_y_top - 2.0, "POST-PROCESSING GEOMETRIC RECONSTRUCTION (Outside FORTRAN OPSGER)", 
            fontsize=11.5, fontweight='bold', color="#C084FC", zorder=2)
    ax.text(93.0, post_y_top - 2.0, "SECTION VI METHODOLOGY", 
            ha='right', fontsize=10.5, fontweight='bold', color="#A855F7", zorder=2)

    # Render each node
    for y, h, title, subtitle, items, ntype in nodes:
        w = 82
        x = 50 - w/2
        
        # Style based on type
        if ntype == 'input':
            hdr_col = c_input_hdr
            bg = "#0D1724"
            border = "#1E293B"
            badge = "INPUT / DEFINITION"
        elif ntype == 'fortran':
            hdr_col = c_fortran_hdr
            bg = "#081C22"
            border = "#0E7490"
            badge = "FORTRAN ROUTINE"
        elif ntype == 'aero':
            hdr_col = c_aero_hdr
            bg = "#0A172A"
            border = "#1D4ED8"
            badge = "AERODYNAMICS"
        elif ntype == 'opt':
            hdr_col = c_opt_hdr
            bg = "#1F160C"
            border = "#B45309"
            badge = "OPTIMIZATION"
        elif ntype == 'twistr':
            hdr_col = c_twistr_hdr
            bg = "#230F15"
            border = "#BE123C"
            badge = "FORTRAN TWISTR"
        elif ntype == 'post':
            hdr_col = c_post_hdr
            bg = "#160F25"
            border = "#7C3AED"
            badge = "POST-PROCESSING"
        elif ntype == 'final':
            hdr_col = c_final_hdr
            bg = "#081F17"
            border = "#059669"
            badge = "FINAL PRODUCT"

        # Card box
        box = FancyBboxPatch((x, y - h/2), w, h, boxstyle="round,pad=0.8,rounding_size=1.2",
                             facecolor=bg, edgecolor=border, linewidth=1.6, zorder=3)
        ax.add_patch(box)

        # Header Pill / Badge
        pill_w = 21
        pill_h = 2.0
        pill = FancyBboxPatch((x + w - pill_w - 2.0, y + h/2 - pill_h - 0.8), pill_w, pill_h,
                              boxstyle="round,pad=0.3,rounding_size=0.6", facecolor=hdr_col, edgecolor="none", zorder=4)
        ax.add_patch(pill)
        ax.text(x + w - pill_w/2 - 2.0, y + h/2 - pill_h/2 - 0.8, badge,
                ha='center', va='center', fontsize=8.0, fontweight='bold', color=text_white, zorder=5)

        # Header Title & Subtitle
        ax.text(x + 2.8, y + h/2 - 1.5, title, fontsize=11.2, fontweight='bold', color=text_white, zorder=4)
        ax.text(x + 2.8, y + h/2 - 2.9, subtitle, fontsize=8.6, fontweight='normal', color=hdr_col, zorder=4)

        # Content Bullet Items with guaranteed line spacing
        top_offset = 4.4
        line_step = 1.62
        for idx, item in enumerate(items):
            iy = (y + h/2 - top_offset) - idx * line_step
            ax.text(x + 3.2, iy, item, fontsize=8.2, color="#E2E8F0", va='top', zorder=4)

    # Draw Connecting Flow Arrows
    arrow_style = ArrowStyle("Simple, tail_width=1.8, head_width=6.0, head_length=6.0")
    for i in range(len(nodes) - 1):
        y_top = nodes[i][0] - nodes[i][1]/2
        y_bot = nodes[i+1][0] + nodes[i+1][1]/2
        
        # Color of arrow indicates transition into post-processing
        if i >= 11:
            arr_col = "#A855F7"
        elif i >= 7:
            arr_col = "#F59E0B"
        else:
            arr_col = "#38BDF8"

        arrow = patches.FancyArrowPatch((50, y_top), (50, y_bot),
                                        arrowstyle=arrow_style,
                                        facecolor=arr_col, edgecolor=arr_col,
                                        linewidth=1.2, zorder=2)
        ax.add_patch(arrow)

    # Save SVG and PNG
    svg_path = "opst_engineering_flowchart.svg"
    png_path = "opst_engineering_flowchart.png"
    plt.savefig(svg_path, format='svg', facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.savefig(png_path, format='png', dpi=300, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close()
    print(f"Flowchart re-rendered successfully:\n - {svg_path}\n - {png_path}")

if __name__ == "__main__":
    create_flowchart()
