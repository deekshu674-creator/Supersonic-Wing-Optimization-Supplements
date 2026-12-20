import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from scipy.interpolate import CubicSpline

# Table II coordinates from paper
x_tbl = np.array([0.1111, 0.2222, 0.3333, 0.4444, 0.5555, 0.6666, 0.7777, 0.8888, 0.9999])
yu_tbl = np.array([0.072367, 0.105530, 0.123820, 0.129440, 0.123850, 0.107810, 0.081850, 0.046210, 0.000000])
yl_tbl = np.array([0.000757, 0.017610, 0.034009, 0.045200, 0.050000, 0.047860, 0.038570, 0.022190, 0.000000])
zc_tbl = (yu_tbl + yl_tbl) / 2.0

# NACA 0009 thickness function
def naca0009_yt(x):
    x = np.clip(x, 0.0, 1.0)
    t = 0.09
    return 5.0 * t * (0.2969*np.sqrt(x) - 0.1260*x - 0.3516*(x**2) + 0.2843*(x**3) - 0.1015*(x**4))

# Fit camber spline from x = 0.1111 to 1.0
cs_c_aft = CubicSpline(x_tbl, zc_tbl, bc_type='natural')

# Extended camber line from x = 0.0 to 1.0
# At x = 0: zc = 0.0
# At x = 0.1111: zc = 0.036562, slope = cs_c_aft.derivative(1)(0.1111)
x_full_c = np.concatenate([[0.0], x_tbl])
# To match Figure 4, camber starts smoothly at origin
zc_full_c = np.concatenate([[0.0], zc_tbl])
cs_camber = CubicSpline(x_full_c, zc_full_c, bc_type='natural')

# Generate the circle family in LE region x in [0.003, 0.1111]
circle_x_stations = np.array([0.006, 0.018, 0.035, 0.055, 0.080, 0.1111])
circle_centers_x = circle_x_stations
circle_centers_y = cs_camber(circle_x_stations)
circle_slopes = cs_camber.derivative(1)(circle_x_stations)
circle_thetas = np.arctan(circle_slopes)

# Radii from NACA 0009 half-thickness
circle_radii = naca0009_yt(circle_x_stations)

# Tangent points for each circle
circle_tangent_u_x = circle_centers_x - circle_radii * np.sin(circle_thetas)
circle_tangent_u_y = circle_centers_y + circle_radii * np.cos(circle_thetas)

circle_tangent_l_x = circle_centers_x + circle_radii * np.sin(circle_thetas)
circle_tangent_l_y = circle_centers_y - circle_radii * np.cos(circle_thetas)

# Full airfoil surfaces:
# Aft section (x >= 0.1111) from Table II splines
x_dense_aft = np.linspace(0.1111, 1.0, 200)
# Camber and thickness perpendicular superimposition
zc_aft = cs_camber(x_dense_aft)
theta_aft = np.arctan(cs_camber.derivative(1)(x_dense_aft))
yt_aft = naca0009_yt(x_dense_aft)

xu_aft = x_dense_aft - yt_aft * np.sin(theta_aft)
yu_aft = zc_aft + yt_aft * np.cos(theta_aft)
xl_aft = x_dense_aft + yt_aft * np.sin(theta_aft)
yl_aft = zc_aft - yt_aft * np.cos(theta_aft)

# Forward nose cap: arc around the primary nose circle (first circle)
th_nose = np.linspace(circle_thetas[0] + np.pi/2, circle_thetas[0] + 3*np.pi/2, 50)
x_nose_cap = circle_centers_x[0] + circle_radii[0] * np.cos(th_nose)
y_nose_cap = circle_centers_y[0] + circle_radii[0] * np.sin(th_nose)

# Combine into continuous closed airfoil contour
# Start from trailing edge upper, go forward to nose, wrap around, go aft to trailing edge lower
full_upper_x = np.concatenate([xu_aft[1:], circle_tangent_u_x[1:]])
full_upper_y = np.concatenate([yu_aft[1:], circle_tangent_u_y[1:]])
# Sort from trailing edge to nose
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

# Generate Wide Validation Figure (4.5:1 ratio)
fig = plt.figure(figsize=(15, 7.5), dpi=200)
gs = fig.add_gridspec(2, 1, height_ratios=[1, 1], hspace=0.32)

# Panel (a): Camber superimposition
ax1 = fig.add_subplot(gs[0])
ax1.plot(np.linspace(0,1,200), naca0009_yt(np.linspace(0,1,200)), '--', color='#6B7280', label='Baseline NACA 0009 (t/c = 9%)')
ax1.plot(np.linspace(0,1,200), -naca0009_yt(np.linspace(0,1,200)), '--', color='#6B7280')
ax1.plot([0, 1], [0, 0], ':', color='#9CA3AF', label='Symmetric Chordline')

# Table II Superimposed Coordinates
ax1.scatter(x_tbl, yu_tbl, color='#1E40AF', s=45, zorder=5, label='Superimposed Coordinates (Table II)')
ax1.scatter(x_tbl, yl_tbl, color='#047857', s=45, zorder=5)

# Upper/Lower splines stopping at 0.1111 (open nose)
ax1.plot(xu_aft, yu_aft, color='#1E40AF', linewidth=2.2, label='Upper Surface Spline (y_u/c)')
ax1.plot(xl_aft, yl_aft, color='#047857', linewidth=2.2, label='Lower Surface Spline (y_l/c)')

ax1.set_title('(a) Camber Superimposition: NACA 0009 Thickness Envelope Mapped onto OPST Camber Distribution', fontsize=11, fontweight='bold', pad=6)
ax1.set_xlabel('Normalized Chord Station (x/c)', fontsize=10)
ax1.set_ylabel('Vertical Coordinate (y/c)', fontsize=10)
ax1.set_xlim(-0.05, 1.05)
ax1.set_ylim(-0.07, 0.16)
ax1.grid(True, linestyle='--', alpha=0.5)
ax1.legend(loc='upper right', frameon=True, fontsize=8.5, ncol=2)

# Panel (b): Circular-Envelope Leading-Edge Shaping with Circle Family
ax2 = fig.add_subplot(gs[1])
ax2.fill(contour_x, contour_y, color='#9CA3AF', alpha=0.75, label='Finalized Airfoil C Profile (Project Outline)')
ax2.plot(contour_x, contour_y, 'k-', linewidth=1.4)
ax2.plot([-0.05, 1.05], [0, 0], 'r--', linewidth=1.0, alpha=0.7)

# Draw the Circle Family & Tangent Points
for i in range(len(circle_x_stations)):
    circ = patches.Circle((circle_centers_x[i], circle_centers_y[i]), circle_radii[i],
                          facecolor='none', edgecolor='#DC2626', linestyle='--', linewidth=1.2, alpha=0.9)
    ax2.add_patch(circ)
    ax2.plot(circle_centers_x[i], circle_centers_y[i], '+', color='#DC2626', markersize=6, markeredgewidth=1.2)
    # Tangent points
    ax2.plot([circle_tangent_u_x[i]], [circle_tangent_u_y[i]], 'o', color='#DC2626', markersize=3.5)
    ax2.plot([circle_tangent_l_x[i]], [circle_tangent_l_y[i]], 'o', color='#DC2626', markersize=3.5)

ax2.annotate('Circular-Envelope\nLeading-Edge Nose\n(Family of Varying Circles)',
             xy=(0.02, 0.03), xytext=(0.10, 0.095),
             arrowprops=dict(facecolor='#DC2626', edgecolor='#DC2626', width=1.5, headwidth=6, shrink=0.08),
             bbox=dict(boxstyle="round,pad=0.4", fc="#FEF2F2", ec="#DC2626", lw=1),
             fontsize=9, color='#991B1B')

ax2.annotate(r'Max Camber $Z_{\max} = 8.73\%$' '\nat ' r'$x/c = 0.444$',
             xy=(0.4444, 0.1294), xytext=(0.48, 0.13),
             arrowprops=dict(facecolor='#1E40AF', edgecolor='#1E40AF', width=1.5, headwidth=6, shrink=0.08),
             bbox=dict(boxstyle="round,pad=0.4", fc="#EFF6FF", ec="#1E40AF", lw=1),
             fontsize=9, color='#1E40AF')

ax2.annotate('Cusped Trailing Edge\n(t/c -> 0)',
             xy=(1.0, 0.0), xytext=(0.82, 0.08),
             arrowprops=dict(facecolor='#047857', edgecolor='#047857', width=1.5, headwidth=6, shrink=0.08),
             bbox=dict(boxstyle="round,pad=0.4", fc="#ECFDF5", ec="#047857", lw=1),
             fontsize=9, color='#047857')

ax2.set_title('(b) Finalized Airfoil C Profile with Circular-Envelope Leading-Edge Shaping (Figure 4 Replication)', fontsize=11, fontweight='bold', pad=6)
ax2.set_xlabel('Normalized Chord Station (x/c)', fontsize=10)
ax2.set_ylabel('Vertical Coordinate (y/c)', fontsize=10)
ax2.set_xlim(-0.05, 1.05)
ax2.set_ylim(-0.07, 0.16)
ax2.grid(True, linestyle='--', alpha=0.5)

plt.savefig("test_fig04_perfect.png", dpi=200, bbox_inches='tight')
plt.close()
print("Saved test_fig04_perfect.png successfully!")
