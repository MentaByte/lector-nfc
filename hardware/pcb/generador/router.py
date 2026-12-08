"""Ruteador en grilla (A*) de 2 capas para esta placa.

Uso: python router.py entrada.json salida.json
Necesita numpy y scipy. Lee pads/agujeros exportados por geom.py y devuelve pistas y vías.
La validación final la hace el DRC de KiCad.
"""
import heapq
import json
import math
import sys

import numpy as np
from scipy.ndimage import distance_transform_edt

G = 0.1            # paso de grilla (mm)
CLR = 0.2          # separación cobre-cobre (mm)
MARGEN = 0.13      # margen por cuantización
EDGE = 0.35        # cobre al borde (mm)
COSTO_B = 3.0      # la capa inferior es el plano de tierra: se usa poco
COSTO_VIA = 25.0
COSTO_GIRO = 0.6

# Orden de ruteo y anchos (mm); si no cabe se prueba el siguiente ancho
REDES = [
    ("VBAT", [0.8, 0.6, 0.5]), ("VOUT", [0.8, 0.6, 0.5]), ("VSYS", [0.8, 0.6, 0.5]),
    ("+5V", [0.8, 0.6, 0.5]), ("5V_XIAO", [0.8, 0.6, 0.5]), ("+3V3", [0.4, 0.3, 0.25]),
    ("SPI_SCK", [0.25, 0.2]), ("SPI_MISO", [0.25, 0.2]), ("SPI_MOSI", [0.25, 0.2]),
    ("PN_NSS", [0.25, 0.2]), ("PN_RST", [0.25, 0.2]), ("PN_BUSY", [0.25, 0.2]),
    ("VIBE", [0.25, 0.2]), ("GATE", [0.25, 0.2]), ("BTN1", [0.25, 0.2]), ("BTN2", [0.25, 0.2]),
    ("VBAT_SENSE", [0.25, 0.2]),
]
VIA_POT = (1.0, 0.5)
VIA_SEN = (0.9, 0.5)

DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]


class Placa:
    def __init__(self, d):
        self.W, self.H = d["ancho"], d["alto"]
        self.nx, self.ny = int(round(self.W / G)), int(round(self.H / G))
        xs = (np.arange(self.nx) + 0.5) * G
        ys = (np.arange(self.ny) + 0.5) * G
        self.X, self.Y = np.meshgrid(xs, ys)
        self.edge = np.minimum(np.minimum(self.X, self.W - self.X), np.minimum(self.Y, self.H - self.Y))
        self.cobre = {}   # net -> [maskF, maskB]
        self.pads = d["pads"]
        self.padmask = []  # (pad, maskF, maskB)
        for p in self.pads:
            mf = self.poly_mask(p["capas"].get("F", []))
            mb = self.poly_mask(p["capas"].get("B", []))
            self.padmask.append((p, mf, mb))
            c = self.net(p["net"] or f"__{p['ref']}_{p['num']}")
            c[0] |= mf
            c[1] |= mb
        for k, h in enumerate(d["holes"]):
            m = (self.X - h["cx"]) ** 2 + (self.Y - h["cy"]) ** 2 <= h["r"] ** 2
            c = self.net(h["net"] or f"__hole{k}")
            c[0] |= m
            c[1] |= m
        self.tracks, self.vias = [], []

    def net(self, n):
        if n not in self.cobre:
            self.cobre[n] = [np.zeros((self.ny, self.nx), bool), np.zeros((self.ny, self.nx), bool)]
        return self.cobre[n]

    def poly_mask(self, polys):
        m = np.zeros((self.ny, self.nx), bool)
        for poly in polys:
            pts = np.array(poly)
            x0, y0 = pts.min(0)
            x1, y1 = pts.max(0)
            j0, j1 = max(int(x0 / G) - 1, 0), min(int(x1 / G) + 2, self.nx)
            i0, i1 = max(int(y0 / G) - 1, 0), min(int(y1 / G) + 2, self.ny)
            X, Y = self.X[i0:i1, j0:j1], self.Y[i0:i1, j0:j1]
            dentro = np.zeros(X.shape, bool)
            n = len(pts)
            for k in range(n):
                xa, ya = pts[k]
                xb, yb = pts[(k + 1) % n]
                cond = ((ya > Y) != (yb > Y))
                with np.errstate(divide="ignore", invalid="ignore"):
                    xint = (xb - xa) * (Y - ya) / (yb - ya) + xa
                dentro ^= cond & (X < xint)
            m[i0:i1, j0:j1] |= dentro
        return m

    def seg_mask(self, a, b, r):
        (xa, ya), (xb, yb) = a, b
        j0 = max(int((min(xa, xb) - r) / G) - 1, 0)
        j1 = min(int((max(xa, xb) + r) / G) + 2, self.nx)
        i0 = max(int((min(ya, yb) - r) / G) - 1, 0)
        i1 = min(int((max(ya, yb) + r) / G) + 2, self.ny)
        X, Y = self.X[i0:i1, j0:j1], self.Y[i0:i1, j0:j1]
        dx, dy = xb - xa, yb - ya
        L2 = dx * dx + dy * dy
        t = np.clip(((X - xa) * dx + (Y - ya) * dy) / L2, 0, 1) if L2 > 0 else 0
        d2 = (X - xa - t * dx) ** 2 + (Y - ya - t * dy) ** 2
        m = np.zeros((self.ny, self.nx), bool)
        m[i0:i1, j0:j1] = d2 <= r * r
        return m

    def distancias(self, net):
        otros = [np.zeros((self.ny, self.nx), bool), np.zeros((self.ny, self.nx), bool)]
        for n, (mf, mb) in self.cobre.items():
            if n != net:
                otros[0] |= mf
                otros[1] |= mb
        return [distance_transform_edt(~o) * G for o in otros]

    def libre(self, dist, w):
        lim = CLR + w / 2 + MARGEN
        return [(dist[l] >= lim) & (self.edge >= EDGE + w / 2) for l in (0, 1)]

    def via_ok(self, dist, dv, net):
        lim = CLR + dv / 2 + MARGEN
        ok = (dist[0] >= lim) & (dist[1] >= lim) & (self.edge >= 0.5 + dv / 2)
        for p, mf, mb in self.padmask:  # sin vías dentro de pads SMD
            if p["smd"]:
                ok &= ~mf
        return ok

    # ---------------------------------------------------------------- A*
    def astar(self, inicio, objetivo, libre, viaok, centros):
        ny, nx = self.ny, self.nx
        INF = float("inf")
        best = {}
        pq = []
        cnt = 0
        ci = [(c[1] / G, c[0] / G) for c in centros]

        def h(i, j):
            m = INF
            for (ti, tj) in ci:
                di, dj = abs(i - ti), abs(j - tj)
                v = max(di, dj) + 0.414 * min(di, dj)
                if v < m:
                    m = v
            return max(m - 15, 0)

        for (l, i, j) in inicio:
            s = (l, i, j, -1)
            best[s] = 0.0
            heapq.heappush(pq, (h(i, j), 0.0, cnt, s, None))
            cnt += 1
        padre = {}
        while pq:
            f, g, _, s, prev = heapq.heappop(pq)
            if g > best.get(s, INF):
                continue
            if s in padre:
                continue
            padre[s] = prev
            l, i, j, d = s
            if objetivo[l][i, j]:
                camino = []
                while s is not None:
                    camino.append(s[:3])
                    s = padre[s]
                return camino[::-1]
            fac = 1.0 if l == 0 else COSTO_B
            for k, (di, dj) in enumerate(DIRS):
                ii, jj = i + di, j + dj
                if not (0 <= ii < ny and 0 <= jj < nx) or not libre[l][ii, jj]:
                    continue
                if k >= 4 and not (libre[l][i, jj] or libre[l][ii, j]):
                    continue
                c = (1.0 if k < 4 else 1.414) * fac
                if d != -1 and d != k:
                    c += COSTO_GIRO
                ns = (l, ii, jj, k)
                ng = g + c
                if ng < best.get(ns, INF):
                    best[ns] = ng
                    heapq.heappush(pq, (ng + h(ii, jj), ng, cnt, ns, s))
                    cnt += 1
            if viaok[i, j]:
                ns = (1 - l, i, j, -1)
                ng = g + COSTO_VIA
                if libre[1 - l][i, j] and ng < best.get(ns, INF):
                    best[ns] = ng
                    heapq.heappush(pq, (ng + h(i, j), ng, cnt, ns, s))
                    cnt += 1
        return None

    def celda(self, i, j):
        return ((j + 0.5) * G, (i + 0.5) * G)

    def agregar_camino(self, net, camino, w, via):
        mask = self.net(net)
        tramo = [camino[0]]
        segs = []
        for p in camino[1:]:
            if p[0] != tramo[-1][0]:
                segs.append(tramo)
                x, y = self.celda(p[1], p[2])
                self.vias.append(dict(net=net, x=round(x, 3), y=round(y, 3), d=via[0], drill=via[1]))
                vm = (self.X - x) ** 2 + (self.Y - y) ** 2 <= (via[0] / 2) ** 2
                mask[0] |= vm
                mask[1] |= vm
                tramo = [p]
            else:
                tramo.append(p)
        segs.append(tramo)
        for tr in segs:
            if len(tr) < 2:
                continue
            l = tr[0][0]
            pts = [tr[0]]
            for k in range(1, len(tr) - 1):
                a, b, c = pts[-1], tr[k], tr[k + 1]
                d1 = (b[1] - a[1], b[2] - a[2])
                d2 = (c[1] - b[1], c[2] - b[2])
                if d1[0] * d2[1] != d1[1] * d2[0] or d1[0] * d2[0] + d1[1] * d2[1] < 0:
                    pts.append(b)
            pts.append(tr[-1])
            for a, b in zip(pts, pts[1:]):
                pa, pb = self.celda(a[1], a[2]), self.celda(b[1], b[2])
                self.tracks.append(dict(net=net, capa="FB"[l], w=w,
                                        a=[round(pa[0], 3), round(pa[1], 3)],
                                        b=[round(pb[0], 3), round(pb[1], 3)]))
                mask[l] |= self.seg_mask(pa, pb, w / 2)

    def rutear_red(self, net, anchos):
        pads = [(p, mf, mb) for (p, mf, mb) in self.padmask if p["net"] == net]
        if len(pads) < 2:
            return True
        for w in anchos:
            via = VIA_POT if w >= 0.5 else VIA_SEN
            dist = self.distancias(net)
            libre = self.libre(dist, w)
            viaok = self.via_ok(dist, via[0], net)
            # El cobre propio también es transitable
            arbol = [pads[0][1].copy(), pads[0][2].copy()]
            pendientes = pads[1:]
            caminos = []
            ok = True
            while pendientes:
                lib = [libre[l] | arbol[l] for l in (0, 1)]
                obj = [np.zeros_like(arbol[0]), np.zeros_like(arbol[0])]
                for p, mf, mb in pendientes:
                    obj[0] |= mf
                    obj[1] |= mb
                lib = [lib[l] | obj[l] for l in (0, 1)]
                ini = [(l, i, j) for l in (0, 1) for i, j in zip(*np.nonzero(arbol[l] & lib[l]))]
                centros = [(p["cx"], p["cy"]) for p, _, _ in pendientes]
                cam = self.astar(ini, obj, lib, viaok, centros)
                if cam is None:
                    ok = False
                    break
                l, i, j = cam[-1]
                hecho = None
                for k, (p, mf, mb) in enumerate(pendientes):
                    if (mf if l == 0 else mb)[i, j]:
                        hecho = k
                p, mf, mb = pendientes.pop(hecho)
                arbol[0] |= mf
                arbol[1] |= mb
                for (l2, i2, j2) in cam:
                    arbol[l2][i2, j2] = True
                caminos.append(cam)
            if ok:
                for cam in caminos:
                    self.agregar_camino(net, cam, w, via)
                print(f"  {net}: ok con {w} mm", flush=True)
                return True
            print(f"  {net}: no cabe con {w} mm", flush=True)
        return False

    def gnd_fanout(self, w=0.4):
        """Cada pad SMD de GND baja al plano inferior con una vía cercana."""
        dist = self.distancias("GND")
        libre = self.libre(dist, w)
        viaok = self.via_ok(dist, VIA_SEN[0], "GND")
        gnd = self.net("GND")
        for p, mf, mb in self.padmask:
            if p["net"] != "GND" or not p["smd"]:
                continue
            obj = [viaok & ~mf & libre[0], np.zeros_like(mf)]
            lib = [libre[0] | mf, np.zeros_like(mf)]
            ini = [(0, i, j) for i, j in zip(*np.nonzero(mf))]
            ci = np.nonzero(obj[0])
            if len(ci[0]) == 0:
                continue
            k = np.argmin((self.X[ci] - p["cx"]) ** 2 + (self.Y[ci] - p["cy"]) ** 2)
            cen = [(self.X[ci][k], self.Y[ci][k])]
            cam = self.astar(ini, obj, lib, np.zeros_like(mf), cen)
            if cam is None:
                print("  sin fanout", p["ref"], p["num"])
                continue
            # recorta el tramo dentro del pad
            while len(cam) > 1 and mf[cam[1][1], cam[1][2]]:
                cam = cam[1:]
            self.agregar_camino("GND", cam, w, VIA_SEN)
            x, y = self.celda(cam[-1][1], cam[-1][2])
            self.vias.append(dict(net="GND", x=round(x, 3), y=round(y, 3), d=VIA_SEN[0], drill=VIA_SEN[1]))
            vm = (self.X - x) ** 2 + (self.Y - y) ** 2 <= (VIA_SEN[0] / 2) ** 2
            gnd[0] |= vm
            gnd[1] |= vm
            dist = self.distancias("GND")
            libre = self.libre(dist, w)
            viaok = self.via_ok(dist, VIA_SEN[0], "GND")
            print(f"  GND fanout {p['ref']}.{p['num']}")

    def costuras(self, paso=4.0, excluir=()):
        """Vías de unión entre los planos de GND."""
        dist = self.distancias("GND")
        lim = CLR + VIA_SEN[0] / 2 + 0.25
        ok = (dist[0] >= lim) & (dist[1] >= lim) & (self.edge >= 1.0)
        for p, mf, mb in self.padmask:
            ok &= ~mf & ~mb
        n = 0
        y = paso / 2
        while y < self.H:
            x = paso / 2
            while x < self.W:
                if not any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in excluir):
                    i, j = int(y / G), int(x / G)
                    if ok[i, j]:
                        xx, yy = self.celda(i, j)
                        self.vias.append(dict(net="GND", x=round(xx, 3), y=round(yy, 3),
                                              d=VIA_SEN[0], drill=VIA_SEN[1]))
                        n += 1
                x += paso
            y += paso
        print(f"  {n} vias de union GND")


def main(inp, out):
    d = json.load(open(inp))
    orden = list(REDES)
    for intento in range(6):
        placa = Placa(d)
        fallas = []
        for net, anchos in orden:
            print("ruteando", net, flush=True)
            if not placa.rutear_red(net, anchos):
                fallas.append(net)
        if not fallas:
            break
        print(f"intento {intento + 1}: fallan {fallas}; se rutean primero", flush=True)
        orden = [r for r in orden if r[0] in fallas] + [r for r in orden if r[0] not in fallas]
    placa.gnd_fanout()
    excl = [tuple(r) for r in d.get("sin_costuras", [])]
    placa.costuras(excluir=excl)
    json.dump(dict(tracks=placa.tracks, vias=placa.vias, fallas=fallas), open(out, "w"))
    print("FALLAS:", fallas)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
