import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, CheckButtons
from mpl_toolkits.mplot3d import Axes3D

# =====================================
# === ENTRADA DE USUARIO ===
# =====================================
n = int(input("¿Cuántos clusters deseas ingresar?: "))

clusters = []
print("\nIntroduce los datos de cada cluster:\n")

for i in range(n):
    print(f"\nCluster {i+1}:")
    cx = float(input("  Centro x (cx): "))
    cy = float(input("  Centro y (cy): "))
    sigma = float(input("  Sigma: "))
    amp = float(input("  Amplitud: "))

    clusters.append({
        "cx": cx,
        "cy": cy,
        "sigma": sigma,
        "amp": amp,
        "active": True
    })


# ======================================================
# === FUNCIONES AUXILIARES ===
# ======================================================
def gaussian(x, y, cx, cy, s):
    return np.exp(-((x - cx)**2 + (y - cy)**2) / (2*s**2))

def density(x, y, params):
    total = np.zeros_like(x)
    for p in params:
        if p["active"]:
            total += p["amp"] * gaussian(x, y, p["cx"], p["cy"], p["sigma"])
    return total

def update_field():
    Z = density(X, Y, clusters)
    dZdx, dZdy = np.gradient(Z)
    return Z, dZdx, dZdy


# ======================================================
# === MALLA ===
# ======================================================
x = np.linspace(-6, 6, 50)
y = np.linspace(-6, 6, 50)
X, Y = np.meshgrid(x, y)

Z, dZdx, dZdy = update_field()


# ======================================================
# === FIGURA PRINCIPAL ===
# ======================================================
fig = plt.figure(figsize=(14, 7))
fig.patch.set_facecolor("black")  # fondo negro

# 2D
ax2d = fig.add_subplot(1, 2, 1)
ax2d.set_facecolor("black")
ax2d.quiver(X, Y, dZdx, dZdy, Z, cmap="plasma")
ax2d.set_title("Campo de Gradiente 2D", color="white")
ax2d.set_xlim([-6, 6])
ax2d.set_ylim([-6, 6])
ax2d.tick_params(colors='white')
for spine in ax2d.spines.values():
    spine.set_color('white')

# 3D
ax3d = fig.add_subplot(1, 2, 2, projection="3d")
ax3d.plot_surface(X, Y, Z, cmap="cividis")
ax3d.set_title("Densidad 3D", color="white")
ax3d.set_zlim(0, np.max(Z)+1)
ax3d.xaxis.label.set_color('white')
ax3d.yaxis.label.set_color('white')
ax3d.zaxis.label.set_color('white')
ax3d.tick_params(colors='white')

plt.subplots_adjust(left=0.1, bottom=0.32)


# ======================================================
# === SLIDERS DINÁMICOS ===
# ======================================================
axcolor = "#333333"  # gris oscuro para sliders
sliders = []

labels = ["cx", "cy", "sigma"]

base_y = 0.24
spacing = 0.06

for i in range(n):
    cluster_sliders = []
    for j, key in enumerate(labels):
        ypos = base_y - j * spacing
        xpos = 0.1 + i * (0.8 / n)
        
        ax = plt.axes([xpos, ypos, 0.18, 0.03], facecolor=axcolor)
        
        initial_val = clusters[i][key]
        
        slider = Slider(
            ax,
            f"C{i+1} {key}",
            -5 if key != "sigma" else 0.5,
            5 if key != "sigma" else 3.5,
            valinit=initial_val,
            color="orange"  # color del control del slider
        )
        
        # poner el label del slider en blanco
        slider.label.set_color("white")
        
        cluster_sliders.append(slider)
    sliders.append(cluster_sliders)


# ======================================================
# === CHECKBOX DINÁMICO ===
# ======================================================
check_ax = plt.axes([0.02, 0.65, 0.13, 0.25], facecolor=axcolor)
labels_check = [f"Cluster {i+1}" for i in range(n)]
states = [True for _ in range(n)]

check = CheckButtons(check_ax, labels_check, states)
for label in check.labels:
    label.set_color("white")  # texto blanco


# ======================================================
# === FUNCIÓN DE ACTUALIZACIÓN ===
# ======================================================
def update(val):
    for i in range(n):
        clusters[i]["cx"] = sliders[i][0].val
        clusters[i]["cy"] = sliders[i][1].val
        clusters[i]["sigma"] = sliders[i][2].val

    Z, dZdx, dZdy = update_field()

    ax2d.clear()
    ax2d.set_facecolor("black")
    ax2d.quiver(X, Y, dZdx, dZdy, Z, cmap="plasma")
    ax2d.set_xlim([-6, 6])
    ax2d.set_ylim([-6, 6])
    ax2d.set_title("Campo de Gradiente 2D", color="white")
    ax2d.tick_params(colors='white')
    for spine in ax2d.spines.values():
        spine.set_color('white')

    ax3d.clear()
    ax3d.plot_surface(X, Y, Z, cmap="cividis")
    ax3d.set_title("Densidad 3D", color="white")
    ax3d.set_zlim(0, np.max(Z)+1)
    ax3d.xaxis.label.set_color('white')
    ax3d.yaxis.label.set_color('white')
    ax3d.zaxis.label.set_color('white')
    ax3d.tick_params(colors='white')

    fig.canvas.draw_idle()


for group in sliders:
    for s in group:
        s.on_changed(update)


def checkbox_func(label):
    idx = labels_check.index(label)
    clusters[idx]["active"] = not clusters[idx]["active"]
    update(None)

check.on_clicked(checkbox_func)

plt.show()
