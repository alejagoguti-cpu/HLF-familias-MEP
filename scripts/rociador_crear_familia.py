# -*- coding: utf-8 -*-
# Crea familia HLF-ROCIADOR COLGANTE ESCUDO (origen = cara inferior del cielo, geometria hacia abajo)
from Autodesk.Revit.DB import *
import math, os
app = __revit__.Application
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
OUT = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-ROCIADOR COLGANTE ESCUDO.rfa'
MM = 1/304.8
fd = app.NewFamilyDocument(TPL)
log = []

def circle(r):
    a = CurveArray()
    a.Append(Arc.Create(Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ.Zero), r*MM, 0, math.pi, XYZ.BasisX, XYZ.BasisY) if False else Arc.Create(XYZ(r*MM,0,0), XYZ(-r*MM,0,0), XYZ(0,r*MM,0)))
    a.Append(Arc.Create(XYZ(-r*MM,0,0), XYZ(r*MM,0,0), XYZ(0,-r*MM,0)))
    return a

def rrect(w, d, r):
    # rectangulo redondeado centrado, w en X, d en Y
    hx, hy = w/2.0, d/2.0
    a = CurveArray()
    def P(x, y): return XYZ(x*MM, y*MM, 0)
    a.Append(Line.CreateBound(P(-hx+r, -hy), P(hx-r, -hy)))
    a.Append(Arc.Create(P(hx-r, -hy), P(hx, -hy+r), P(hx-r+r*math.cos(math.pi/4), -hy+r-r*math.sin(math.pi/4))))
    a.Append(Line.CreateBound(P(hx, -hy+r), P(hx, hy-r)))
    a.Append(Arc.Create(P(hx, hy-r), P(hx-r, hy), P(hx-r+r*math.cos(math.pi/4), hy-r+r*math.sin(math.pi/4))))
    a.Append(Line.CreateBound(P(hx-r, hy), P(-hx+r, hy)))
    a.Append(Arc.Create(P(-hx+r, hy), P(-hx, hy-r), P(-hx+r-r*math.cos(math.pi/4), hy-r+r*math.sin(math.pi/4))))
    a.Append(Line.CreateBound(P(-hx, hy-r), P(-hx, -hy+r)))
    a.Append(Arc.Create(P(-hx, -hy+r), P(-hx+r, -hy), P(-hx+r-r*math.cos(math.pi/4), -hy+r-r*math.sin(math.pi/4))))
    return a

def rect(x0, y0, x1, y1):
    a = CurveArray()
    pts = [XYZ(x0*MM, y0*MM, 0), XYZ(x1*MM, y0*MM, 0), XYZ(x1*MM, y1*MM, 0), XYZ(x0*MM, y1*MM, 0)]
    for i in range(4):
        a.Append(Line.CreateBound(pts[i], pts[(i+1) % 4]))
    return a

def ext(loops, z0, z1, mat, name):
    caa = CurveArrArray()
    for l in loops:
        # mover a z0
        moved = CurveArray()
        for c in l:
            moved.Append(c.CreateTransformed(Transform.CreateTranslation(XYZ(0, 0, z0*MM))))
        caa.Append(moved)
    sp = SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, z0*MM)))
    e = fd.FamilyCreate.NewExtrusion(True, caa, sp, (z1-z0)*MM)
    e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mat)
    log.append(name)
    return e

t = Transaction(fd, 'rociador'); t.Start()
fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_Sprinklers)
def M(name, rgb):
    mid = Material.Create(fd, name)
    m = fd.GetElement(mid)
    m.Color = Color(*rgb)
    return mid
mW = M('HLF-ROCIADOR ESCUDO BLANCO', (242, 242, 240))
mG = M('HLF-ROCIADOR COPA GRIS', (150, 150, 150))
mC = M('HLF-ROCIADOR CUERPO CROMO', (190, 190, 192))
mR = M('HLF-ROCIADOR TAPA ROJA', (240, 80, 55))
mK = M('HLF-ROCIADOR RANURA OSCURA', (55, 50, 50))

# escudo: anillo plano blanco OD78 / ID48, 5 mm bajo el cielo
ext([circle(39), circle(24)], -5, 0, mW, 'escudo')
# copa interior blanca (aro) OD48 / ID40 que baja un poco
ext([circle(24), circle(20)], -9, -1, mW, 'copa aro')
# fondo de la copa gris (se ve el hueco)
ext([circle(20)], -3, -1, mG, 'fondo copa')
# cuerpo roscado cromado
ext([circle(11)], -18, -3, mC, 'cuerpo')
# collar redondo de la tapa
ext([circle(17)], -20, -14, mR, 'tapa collar')
# tapa roja-naranja redondeada 32x24
ext([rrect(32, 24, 6)], -56, -18, mR, 'tapa')
# ranura vertical oscura en ambas caras (sobresale 0.5 mm)
ext([rect(-2, -12.5, 2, 12.5)], -52, -24, mK, 'ranura')
# punta / deflector oscuro abajo
ext([rect(-4, -4, 4, 4)], -58, -56, mK, 'punta')
t.Commit()

d = os.path.dirname(OUT)
if not os.path.isdir(d):
    os.makedirs(d)
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(OUT, so)
fd.Close(False)
__output__ = {'status': 'completed_unverified', 'saved': OUT, 'exists': os.path.exists(OUT), 'parts': log}
