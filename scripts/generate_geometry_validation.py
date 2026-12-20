import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from scipy.interpolate import CubicSpline

# Table II audited coordinates
x_tbl = np.array([0.1111, 0.2222, 0.3333, 0.4444, 0.5555, 0.6666, 0.7777, 0.8888, 0.9999])
yu_tbl = np.array([0.072367, 0.105530, 0.123820, 0.129440, 0.123850, 0.107810, 0.081850, 0.046210, 0.000000])
yl_tbl = np.array([0.000757, 0.017610, 0.034009, 0.045200, 0.050000, 0.047860, 0.038570, 0.022190, 0.000000])
zc_tbl = (yu_tbl + yl_tbl) / 2.0

def naca0009_yt(x):
    x = np.clip(x, 0.0, 1.0)
    t = 0.09
    return 5.0 * t * (0.2969*np.sqrt(x) - 0.1260*x - 0.3516*(x**2) + 0.2843*(x**3) - 0.1015*(x**4))

x_full_c = np.concatenate([[0.0], x_tbl])
zc_full_c = np.concatenate([[0.0], zc_tbl])
cs_camber = CubicSpline(x_full_c, zc_full_c, bc_type='natural')

# Circle family
circle_x_stations = np.array([0.006, 0.018, 0.035, 0.055, 0.080, 0.1111])
circle_centers_x = circle_x_stations
circle_centers_y = cs_camber(circle_x_stations)
circle_slopes = cs_camber.derivative(1)(circle_x_stations)
circle_thetas = np.arctan(circle_slopes)
circle_radii = naca0009_yt(circle_x_stations)

circle_tangent_u_x = circle_centers_x - circle_radii * np.sin(circle_thetas)
circle_tangent_u_y = circle_centers_y + circle_radii * np.cos(circle_thetas)
circle_tangent_l_x = circle_centers_x + circle_radii * np.sin(circle_thetas)
circle_tangent_l_y = circle_centers_y - circle_radii * np.cos(circle_thetas)

# Aft curves
x_dense_aft = np.linspace(0.1111, 1.0, 200)
zc_aft = cs_camber(x_dense_aft)
theta_aft = np.arctan(cs_camber.derivative(1)(x_dense_aft))
yt_aft = naca0009_yt(x_dense_aft)

xu_aft = x_dense_aft - yt_aft * np.sin(theta_aft)
yu_aft = zc_aft + yt_aft * np.cos(theta_aft)
xl_aft = x_dense_aft + yt_aft * np.sin(theta_aft)
yl_aft = zc_aft - yt_aft * np.cos(theta_aft)

th_nose = np.linspace(circle_thetas[0] + np.pi/2, circle_thetas[0] + 3*np.pi/2, 50)
x_nose_cap = circle_centers_x[0] + circle_radii[0] * np.cos(th_nose)
y_nose_cap = circle_centers_y[0] + circle_radii[0] * np.sin(th_nose)

full_upper_x = np.concatenate([xu_aft[1:], circle_tangent_u_x[1:]])
full_upper_y = np.concatenate([yu_aft[1:], circle_tangent_u_y[1:]])
sort_u = np.argsort(full_upper_x)[::-1]
full_upper_x = full_upper_x[sort_u]
full_upper_y = full_upper_y[sort_u]

full_lower_x = np.concatenate([circle_tangent_l_x[1:], xl_aft[1:]])
full_lower_y = np.concatenate([circle_tangent_l_y[1:], yl_aft[1:]])
sort_l = np.argsort(full_lower_x)
full_lower_x = full_lower_x[sort_l]
full_lower_y = full_lower_y[sort_l]

contour_x = np.concatenate([full_upper_x, x_nose_cap, full_lower_x])
contour_y = np.concatenate([full_upper_y, y_nose_cap, full_lower_y])

# Five-stage static comparison: A, B, C, D, E
fig = plt.figure(figsize=(16, 20), dpi=200)
gs = fig.add_gridspec(5, 1, hspace=0.35)

stages = [
    ("A. Original Symmetrical NACA 0009 Profile (Baseline, t/c = 9%, Zero Camber)", 'stage_a'),
    ("B. Optimized Mean Camber Line (TWISTR Output, Z_max = 8.7326% at x/c = 0.4444)", 'stage_b'),
    ("C. Camber-Superimposed Airfoil Before Leading-Edge Closure (Incomplete Gap at x/c < 0.1111)", 'stage_c'),
    ("D. Multiple-Circle Construction Geometry with Connected Tangent-Envelope", 'stage_d'),
    ("E. Final Closed Airfoil Produced by Circular-Envelope Method (Figure 4 Replication)", 'stage_e')
]

x_naca = np.linspace(0, 1, 250)
yt_naca = naca0009_yt(x_naca)

for idx, (title, s_type) in enumerate(stages):
    ax = fig.add_subplot(gs[idx])
    ax.set_facecolor('#0B131E')
    for spine in ax.spines.values():
        spine.set_color('#1E293B')
    ax.set_title(title, fontsize=11, fontweight='bold', color='#38BDF8', pad=6)
    ax.set_xlim(-0.06, 1.06)
    ax.set_ylim(-0.07, 0.16)
    ax.grid(True, linestyle=':', color='#1E293B', alpha=0.6)
    ax.plot([-0.06, 1.06], [0, 0], ':', color='#475569', linewidth=1.0)
    ax.tick_params(colors='#64748B', labelsize=8)
    ax.set_ylabel("y/c, z/c", fontsize=9, color='#94A3B8')
    if idx == 4:
        ax.set_xlabel("Normalized Chord Station (x/c)", fontsize=9.5, color='#94A3B8')

    if s_type == 'stage_a':
        ax.plot(x_naca, yt_naca, color='#94A3B8', linewidth=2.0, label='NACA 0009 Upper')
        ax.plot(x_naca, -yt_naca, color='#94A3B8', linewidth=2.0, label='NACA 0009 Lower')
        ax.fill_between(x_naca, -yt_naca, yt_naca, color='#64748B', alpha=0.25)
        ax.legend(loc='upper right', facecolor='#081018', edgecolor='#1E293B', fontsize=8, labelcolor='#E2E8F0')

    elif s_type == 'stage_b':
        x_dense_c = np.linspace(0, 1, 200)
        ax.plot(x_dense_c, cs_camber(x_dense_c), color='#F59E0B', linewidth=2.5, label='Mean Camber z_c(x)')
        ax.scatter(x_tbl, zc_tbl, color='#F59E0B', s=35, zorder=5, label='TWISTR Station Ordinates')
        ax.plot(0.4444, 0.087326, 'ro', markersize=7)
        ax.annotate(r'$Z_{\max} = 8.7326\%$ at $x/c = 0.4444$', xy=(0.4444, 0.087326), xytext=(0.48, 0.12),
                    arrowprops=dict(facecolor='#EF4444', edgecolor='#EF4444', width=1.4, headwidth=5),
                    fontsize=8.5, color='#EF4444', fontweight='bold',
                    bbox=dict(boxstyle="round,pad=0.3", fc="#1F1318", ec="#EF4444", lw=0.8))
        ax.legend(loc='upper right', facecolor='#081018', edgecolor='#1E293B', fontsize=8, labelcolor='#E2E8F0')

    elif s_type == 'stage_c':
        ax.plot(xu_aft, yu_aft, color='#38BDF8', linewidth=2.2, label='Superimposed Upper Spline')
        ax.plot(xl_aft, yl_aft, color='#10B981', linewidth=2.2, label='Superimposed Lower Spline')
        ax.scatter(x_tbl, yu_tbl, color='#38BDF8', s=35)
        ax.scatter(x_tbl, yl_tbl, color='#10B981', s=35)
        ax.axvspan(-0.06, 0.1111, color='#EF4444', alpha=0.15)
        ax.text(0.025, 0.05, "OPEN NOSE GAP\n(x/c < 0.1111)", color='#EF4444', fontweight='bold', fontsize=8.5, ha='center')
        ax.legend(loc='upper right', facecolor='#081018', edgecolor='#1E293B', fontsize=8, labelcolor='#E2E8F0')

    elif s_type == 'stage_d':
        ax.plot(xu_aft, yu_aft, color='#38BDF8', linewidth=2.0)
        ax.plot(xl_aft, yl_aft, color='#10B981', linewidth=2.0)
        # Circles with tangent envelope
        for i in range(len(circle_x_stations)):
            circ = patches.Circle((circle_centers_x[i], circle_centers_y[i]), circle_radii[i],
                                  facecolor='#EC4899', alpha=0.12, edgecolor='#EC4899', linestyle='--', linewidth=1.2)
            ax.add_patch(circ)
            ax.plot(circle_centers_x[i], circle_centers_y[i], '+', color='#EC4899', markersize=5)
            ax.plot([circle_tangent_u_x[i]], [circle_tangent_u_y[i]], 'o', color='#EC4899', markersize=3.5)
            ax.plot([circle_tangent_l_x[i]], [circle_tangent_l_y[i]], 'o', color='#EC4899', markersize=3.5)
        # Envelope tangents
        ax.plot(full_upper_x[full_upper_x <= 0.1111], full_upper_y[full_upper_x <= 0.1111], color='#38BDF8', linewidth=2.2)
        ax.plot(full_lower_x[full_lower_x <= 0.1111], full_lower_y[full_lower_x <= 0.1111], color='#10B981', linewidth=2.2)
        ax.plot(x_nose_cap, y_nose_cap, color='#F59E0B', linewidth=2.4)
        ax.text(0.14, 0.12, "Envelope of Circle Family Connects Tangentially with G1 Continuity",
                color='#EC4899', fontsize=8.5, fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.3", fc="#1F0D17", ec="#EC4899", lw=0.8))

    elif s_type == 'stage_e':
        ax.fill(contour_x, contour_y, color='#94A3B8', alpha=0.6, label='Finalized Airfoil C Profile (Project Outline)')
        ax.plot(contour_x, contour_y, 'w-', linewidth=1.6)
        ax.annotate(r'$Z_{\max} = 8.73\%$ at $x/c = 0.444$', xy=(0.4444, 0.1294), xytext=(0.48, 0.13),
                    arrowprops=dict(facecolor='#38BDF8', edgecolor='#38BDF8', width=1.4, headwidth=5),
                    fontsize=8.5, color='#38BDF8', fontweight='bold',
                    bbox=dict(boxstyle="round,pad=0.3", fc="#081018", ec="#38BDF8", lw=0.8))
        ax.annotate('Smooth Circular-Envelope Nose', xy=(0.015, 0.02), xytext=(0.06, 0.09),
                    arrowprops=dict(facecolor='#10B981', edgecolor='#10B981', width=1.4, headwidth=5),
                    fontsize=8.5, color='#10B981', fontweight='bold',
                    bbox=dict(boxstyle="round,pad=0.3", fc="#081510", ec="#10B981", lw=0.8))
        ax.annotate('Cusped Trailing Edge', xy=(1.0, 0.0), xytext=(0.82, 0.08),
                    arrowprops=dict(facecolor='#F59E0B', edgecolor='#F59E0B', width=1.4, headwidth=5),
                    fontsize=8.5, color='#F59E0B', fontweight='bold',
                    bbox=dict(boxstyle="round,pad=0.3", fc="#1F1710", ec="#F59E0B", lw=0.8))
        ax.legend(loc='lower center', facecolor='#081018', edgecolor='#1E293B', fontsize=8, labelcolor='#E2E8F0')

plt.savefig("opst_geometry_validation.png", dpi=200, bbox_inches='tight')
plt.close()
print("Saved opst_geometry_validation.png successfully!")
