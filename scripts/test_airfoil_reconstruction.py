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
zc_tbl = (yu_tbl + yl_tbl) / 2.0 # [0.036562, 0.061570, 0.078915, 0.087320, 0.086925, 0.077835, 0.060210, 0.034200, 0.0]

# Fit natural cubic splines from x = 0.1111 to 1.0
cs_u = CubicSpline(x_tbl, yu_tbl, bc_type='natural')
cs_l = CubicSpline(x_tbl, yl_tbl, bc_type='natural')
cs_c = CubicSpline(x_tbl, zc_tbl, bc_type='natural')

# 1. Family of Construction Circles in the Leading-Edge Region (x <= 0.1111)
# The camber spine extends forward from x=0.1111 to x=0.01
# Center points along forward camber spine:
# x_c from 0.012 to 0.1111
n_circles = 6
x_circ_centers = np.array([0.015, 0.030, 0.050, 0.070, 0.090, 0.1111])

# The camber line slope at 0.1111:
slope_0 = cs_c.derivative(1)(0.1111) # approx 0.21
# Camber spine values at circle centers
y_circ_centers = zc_tbl[0] - slope_0 * (0.1111 - x_circ_centers) + 0.4 * (0.1111 - x_circ_centers)**2

# Radii of circles: varying radii from nose apex radius r=0.016 up to half-thickness at 0.1111
# At x = 0.1111: yt = (yu - yl)/2 = (0.072367 - 0.000757)/2 = 0.035805
# At x = 0.015: yt = 0.016
r_circles = np.array([0.016, 0.021, 0.026, 0.030, 0.0335, 0.0358])

# Calculate upper and lower envelope points for each circle
# Local slope of the center spine
spine_slopes = np.gradient(y_circ_centers, x_circ_centers)
theta_spine = np.arctan(spine_slopes)

# Envelope tangent points
xu_circ = x_circ_centers - r_circles * np.sin(theta_spine)
yu_circ = y_circ_centers + r_circles * np.cos(theta_spine)

xl_circ = x_circ_centers + r_circles * np.sin(theta_spine)
yl_circ = y_circ_centers - r_circles * np.cos(theta_spine)

# Apex point of the primary nose circle (most forward circle)
x_nose_apex = x_circ_centers[0] - r_circles[0]
y_nose_apex = y_circ_centers[0]

# Construct full upper and lower envelope splines from apex to trailing edge!
all_xu = np.concatenate([[x_nose_apex], xu_circ, x_tbl[1:]])
all_yu = np.concatenate([[y_nose_apex], yu_circ, yu_tbl[1:]])

all_xl = np.concatenate([[x_nose_apex], xl_circ, x_tbl[1:]])
all_yl = np.concatenate([[y_nose_apex], yl_circ, yl_tbl[1:]])

# Sort x and remove duplicates for spline
u_idx = np.argsort(all_xu)
all_xu, all_yu = all_xu[u_idx], all_yu[u_idx]
_, unique_u = np.unique(all_xu, return_index=True)
all_xu, all_yu = all_xu[unique_u], all_yu[unique_u]

l_idx = np.argsort(all_xl)
all_xl, all_yl = all_xl[l_idx], all_yl[l_idx]
_, unique_l = np.unique(all_xl, return_index=True)
all_xl, all_yl = all_xl[unique_l], all_yl[unique_l]

cs_full_u = CubicSpline(all_xu, all_yu, bc_type='clamped')
cs_full_l = CubicSpline(all_xl, all_yl, bc_type='clamped')

# Evaluate high resolution profile
x_eval = np.linspace(all_xu[0], 1.0, 300)
yu_final = cs_full_u(x_eval)
yl_final = cs_full_l(x_eval)

# Generate Validation Plot (reproducing Fig 4 of the revised paper)
fig = plt.figure(figsize=(14, 8), dpi=200)
gs = fig.add_gridspec(2, 1, height_ratios=[1, 1], hspace=0.35)

# Panel (a): Camber Superimposition & Incomplete LE
ax1 = fig.add_subplot(gs[0])
ax1.set_facecolor('#FFFFFF')
# Baseline NACA 0009
x_naca = np.linspace(0, 1, 250)
t = 0.09
yt_naca = 5 * t * (0.2969*np.sqrt(x_naca) - 0.1260*x_naca - 0.3516*x_naca**2 + 0.2843*x_naca**3 - 0.1015*x_naca**4)
ax1.plot(x_naca, yt_naca, '--', color='#6B7280', label='Baseline NACA 0009 Profile (t/c = 9%)')
ax1.plot(x_naca, -yt_naca, '--', color='#6B7280')
ax1.plot([0, 1], [0, 0], ':', color='#9CA3AF', label='Symmetric Chordline')

# Table II Superimposed Coordinates
ax1.scatter(x_tbl, yu_tbl, color='#1E40AF', s=45, zorder=5, label='Superimposed Coordinates (Table II)')
ax1.scatter(x_tbl, yl_tbl, color='#047857', s=45, zorder=5)

# Splines from 0.1111 to 1.0
x_aft = np.linspace(0.1111, 1.0, 150)
ax1.plot(x_aft, cs_u(x_aft), color='#1E40AF', linewidth=2.2, label='Upper Surface Spline (y_u/c)')
ax1.plot(x_aft, cs_l(x_aft), color='#047857', linewidth=2.2, label='Lower Surface Spline (y_l/c)')

ax1.set_title('(a) Camber Superimposition: NACA 0009 Thickness Envelope Mapped onto OPST Camber Distribution', fontsize=12, pad=8)
ax1.set_xlabel('Normalized Chord Station (x/c)', fontsize=10.5)
ax1.set_ylabel('Vertical Coordinate (y/c)', fontsize=10.5)
ax1.set_xlim(-0.05, 1.05)
ax1.set_ylim(-0.07, 0.16)
ax1.grid(True, linestyle='--', alpha=0.5)
ax1.legend(loc='upper right', frameon=True, fontsize=9, ncol=2)

# Panel (b): Circular-Envelope Leading-Edge Shaping & Final Airfoil
ax2 = fig.add_subplot(gs[1])
ax2.set_facecolor('#FFFFFF')

# Shaded finalized airfoil
ax2.fill_between(x_eval, yl_final, yu_final, color='#9CA3AF', alpha=0.7, label='Finalized Airfoil C Profile (Project Outline)')
ax2.plot(x_eval, yu_final, 'k-', linewidth=1.2)
ax2.plot(x_eval, yl_final, 'k-', linewidth=1.2)
ax2.plot([-0.05, 1.05], [0, 0], 'r--', linewidth=1.0, alpha=0.7)

# Draw the Family of Construction Circles in the LE region
for i in range(n_circles):
    circ = patches.Circle((x_circ_centers[i], y_circ_centers[i]), r_circles[i],
                          facecolor='none', edgecolor='#DC2626', linestyle=':', linewidth=1.2, alpha=0.85)
    ax2.add_patch(circ)
    ax2.plot(x_circ_centers[i], y_circ_centers[i], '+', color='#DC2626', markersize=5)
    # Draw tangent markers
    ax2.plot([xu_circ[i]], [yu_circ[i]], 'o', color='#DC2626', markersize=3.5)
    ax2.plot([xl_circ[i]], [yl_circ[i]], 'o', color='#DC2626', markersize=3.5)

# Annotations matching Figure 4
ax2.annotate('Circular-Envelope\nLeading-Edge Nose\n(Multiple Circle Family)',
             xy=(0.01, 0.02), xytext=(0.08, 0.09),
             arrowprops=dict(facecolor='#DC2626', edgecolor='#DC2626', width=1.5, headwidth=6, shrink=0.08),
             bbox=dict(boxstyle="round,pad=0.4", fc="#FEF2F2", ec="#DC2626", lw=1),
             fontsize=9, color='#991B1B')

ax2.annotate(r'Max Camber $Z_{\max} = 8.73\%$' '\nat ' r'$x/c = 0.444$',
             xy=(0.4444, 0.108), xytext=(0.48, 0.12),
             arrowprops=dict(facecolor='#1E40AF', edgecolor='#1E40AF', width=1.5, headwidth=6, shrink=0.08),
             bbox=dict(boxstyle="round,pad=0.4", fc="#EFF6FF", ec="#1E40AF", lw=1),
             fontsize=9, color='#1E40AF')

ax2.annotate('Cusped Trailing Edge\n(t/c -> 0)',
             xy=(1.0, -0.015), xytext=(0.82, 0.08),
             arrowprops=dict(facecolor='#047857', edgecolor='#047857', width=1.5, headwidth=6, shrink=0.08),
             bbox=dict(boxstyle="round,pad=0.4", fc="#ECFDF5", ec="#047857", lw=1),
             fontsize=9, color='#047857')

ax2.set_title('(b) Finalized Airfoil C Profile with Circular-Envelope Leading-Edge Shaping (Replicating Fig. 4)', fontsize=12, pad=8)
ax2.set_xlabel('Normalized Chord Station (x/c)', fontsize=10.5)
ax2.set_ylabel('Vertical Coordinate (y/c)', fontsize=10.5)
ax2.set_xlim(-0.05, 1.05)
ax2.set_ylim(-0.07, 0.16)
ax2.grid(True, linestyle='--', alpha=0.5)

plt.tight_layout()
plt.savefig("test_fig04_replication.png", dpi=200)
plt.close()
print("Saved test_fig04_replication.png successfully!")
