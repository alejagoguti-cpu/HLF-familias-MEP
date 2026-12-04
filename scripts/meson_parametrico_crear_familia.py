# -*- coding: utf-8 -*-
# HLF-MOB BAÑO MESON MARMOL PARAMETRICO
# Origen: centro de la cara posterior (contra el muro) al nivel de piso. Frente hacia -Y.
from Autodesk.Revit.DB import *
import os
app = __revit__.Application
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
OUT = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-MOB BAÑO MESON MARMOL PARAMETRICO.rfa'
MM = 1/304.8
V = {'Ancho': 970, 'Fondo': 560, 'Altura meson': 860, 'Espesor tablero': 30, 'Alto cajon': 200,
     'Espesor faldon': 20, 'Espesor lateral': 20, 'Espesor fondo cajon': 20,
     'Altura entrepano': 360, 'Espesor entrepano': 40, 'Retroceso entrepano': 40,
     'Ancho hueco lavamanos': 490, 'Fondo hueco lavamanos': 355, 'Retiro hueco lavamanos': 128, 'Desfase lavamanos': 0}
W, D, HT, TT, HC = V['Ancho'], V['Fondo'], V['Altura meson'], V['Espesor tablero'], V['Alto cajon']
TF, TS, TB = V['Espesor faldon'], V['Espesor lateral'], V['Espesor fondo cajon']
HE, TE, RS = V['Altura entrepano'], V['Espesor entrepano'], V['Retroceso entrepano']
WH, DH, RH, OH = V['Ancho hueco lavamanos'], V['Fondo hueco lavamanos'], V['Retiro hueco lavamanos'], V['Desfase lavamanos']
res = {'aligned': 0, 'miss': [], 'dims': 0}
for _d in list(app.Documents):
    if _d.IsFamilyDocument and not _d.PathName:
        try: _d.Close(False)
        except Exception: pass
fd = app.NewFamilyDocument(TPL); fc = fd.FamilyCreate; fm = fd.FamilyManager
views = list(FilteredElementCollector(fd).OfClass(View))
vplan = [v for v in views if v.ViewType == ViewType.FloorPlan and not v.IsTemplate][0]
vfront = [v for v in views if v.ViewType == ViewType.Elevation and v.Name == 'Front'][0]
rps = dict((r.Name, r) for r in FilteredElementCollector(fd).OfClass(ReferencePlane))
cLR = rps['Center (Left/Right)']; cFB = rps['Center (Front/Back)']
lvl = list(FilteredElementCollector(fd).OfClass(Level))[0]
t = Transaction(fd, 'meson'); t.Start()
try:
    fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_Casework)
    if fm.CurrentType is None: fm.NewType('Marmol gris')
    P = {}
    for n, val in V.items():
        P[n] = fm.AddParameter(n, GroupTypeId.Geometry, SpecTypeId.Length, True)
        fm.Set(P[n], val*MM)
    pMat = fm.AddParameter('Material marmol', GroupTypeId.Materials, SpecTypeId.Reference.Material, False)
    mid = Material.Create(fd, 'HLF-MESON MARMOL GRIS'); fd.GetElement(mid).Color = Color(165, 165, 160)
    fm.Set(pMat, mid)
    def rX(x, n):
        r = fc.NewReferencePlane(XYZ(x*MM, -1, 0), XYZ(x*MM, 1, 0), XYZ.BasisZ, vplan); r.Name = n; return r
    def rY(y, n):
        r = fc.NewReferencePlane(XYZ(-1, y*MM, 0), XYZ(1, y*MM, 0), XYZ.BasisZ, vplan); r.Name = n; return r
    def rZ(z, n):
        r = fc.NewReferencePlane(XYZ(-1, 0, z*MM), XYZ(1, 0, z*MM), XYZ.BasisY, vfront); r.Name = n; return r
    L = rX(-W/2.0, 'Izquierda'); R = rX(W/2.0, 'Derecha'); Li = rX(-W/2.0+TS, 'Lateral izq int'); Ri = rX(W/2.0-TS, 'Lateral der int')
    HCp = rX(OH, 'Eje lavamanos'); HL = rX(OH-WH/2.0, 'Hueco izq'); HR = rX(OH+WH/2.0, 'Hueco der')
    Fr = rY(-D, 'Frente'); FrI = rY(-D+TF, 'Faldon int'); SF = rY(-D+RS, 'Frente entrepano')
    HB = rY(-RH, 'Hueco atras'); HF = rY(-RH-DH, 'Hueco adelante')
    Tp = rZ(HT, 'Cara superior'); TBt = rZ(HT-TT, 'Bajo tablero'); BB = rZ(HT-HC, 'Fondo cajon'); BBi = rZ(HT-HC+TB, 'Fondo cajon int')
    ST = rZ(HE, 'Entrepano arriba'); SB = rZ(HE-TE, 'Entrepano abajo')
    fd.Regenerate()
    def dim(view, refs, line, label=None, eq=False):
        ra = ReferenceArray()
        for r in refs: ra.Append(r)
        d = fc.NewDimension(view, line, ra)
        if label is not None: d.FamilyLabel = label
        if eq: d.AreSegmentsEqual = True
        res['dims'] += 1
    hx = lambda y: Line.CreateBound(XYZ(-3, y*MM, 0), XYZ(3, y*MM, 0))
    vy = lambda x: Line.CreateBound(XYZ(x*MM, -3, 0), XYZ(x*MM, 3, 0))
    g = lambda r: r.GetReference()
    dim(vplan, [g(L), g(R)], hx(300), P['Ancho'])
    dim(vplan, [g(L), g(cLR), g(R)], hx(400), eq=True)
    dim(vplan, [g(L), g(Li)], hx(500), P['Espesor lateral'])
    dim(vplan, [g(Ri), g(R)], hx(500), P['Espesor lateral'])
    dim(vplan, [g(cLR), g(HCp)], hx(600), P['Desfase lavamanos'])
    dim(vplan, [g(HL), g(HR)], hx(700), P['Ancho hueco lavamanos'])
    dim(vplan, [g(HL), g(HCp), g(HR)], hx(800), eq=True)
    dim(vplan, [g(Fr), g(cFB)], vy(W/2.0+300), P['Fondo'])
    dim(vplan, [g(Fr), g(FrI)], vy(W/2.0+400), P['Espesor faldon'])
    dim(vplan, [g(Fr), g(SF)], vy(W/2.0+500), P['Retroceso entrepano'])
    dim(vplan, [g(HB), g(cFB)], vy(W/2.0+600), P['Retiro hueco lavamanos'])
    dim(vplan, [g(HF), g(HB)], vy(W/2.0+700), P['Fondo hueco lavamanos'])
    vz = lambda x: Line.CreateBound(XYZ(x*MM, 0, -1), XYZ(x*MM, 0, 5))
    dim(vfront, [lvl.GetPlaneReference(), g(Tp)], vz(W/2.0+300), P['Altura meson'])
    dim(vfront, [g(TBt), g(Tp)], vz(W/2.0+400), P['Espesor tablero'])
    dim(vfront, [g(BB), g(Tp)], vz(W/2.0+500), P['Alto cajon'])
    dim(vfront, [g(BB), g(BBi)], vz(W/2.0+600), P['Espesor fondo cajon'])
    dim(vfront, [lvl.GetPlaneReference(), g(ST)], vz(W/2.0+700), P['Altura entrepano'])
    dim(vfront, [g(SB), g(ST)], vz(W/2.0+800), P['Espesor entrepano'])
    fd.Regenerate()
    def rect(x0, y0, x1, y1, z):
        a = CurveArray(); pts = [XYZ(x0*MM, y0*MM, z*MM), XYZ(x1*MM, y0*MM, z*MM), XYZ(x1*MM, y1*MM, z*MM), XYZ(x0*MM, y1*MM, z*MM)]
        for i in range(4): a.Append(Line.CreateBound(pts[i], pts[(i+1) % 4]))
        return a
    def ext(loops, z0, z1):
        caa = CurveArrArray()
        for l in loops: caa.Append(l)
        e = fc.NewExtrusion(True, caa, SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, z0*MM))), (z1-z0)*MM)
        fm.AssociateElementParameterToFamilyParameter(e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM), pMat)
        return e
    tab = ext([rect(-W/2.0, -D, W/2.0, 0, HT-TT), rect(OH-WH/2.0, -RH-DH, OH+WH/2.0, -RH, HT-TT)], HT-TT, HT)
    fal = ext([rect(-W/2.0, -D, W/2.0, -D+TF, HT-HC+TB)], HT-HC+TB, HT-TT)
    lal = ext([rect(-W/2.0, -D+TF, -W/2.0+TS, 0, HT-HC+TB)], HT-HC+TB, HT-TT)
    lar = ext([rect(W/2.0-TS, -D+TF, W/2.0, 0, HT-HC+TB)], HT-HC+TB, HT-TT)
    fon = ext([rect(-W/2.0, -D, W/2.0, 0, HT-HC)], HT-HC, HT-HC+TB)
    ent = ext([rect(-W/2.0, -D+RS, W/2.0, 0, HE-TE)], HE-TE, HE)
    fd.Regenerate()
    X, Y, Z = XYZ.BasisX, XYZ.BasisY, XYZ.BasisZ
    def al(view, plane, ext_, n, coord, axis, tag):
        o = Options(); o.ComputeReferences = True
        for gg in ext_.get_Geometry(o):
            if not isinstance(gg, Solid): continue
            for f in gg.Faces:
                if isinstance(f, PlanarFace) and f.FaceNormal.IsAlmostEqualTo(n):
                    vals = [getattr(f.Evaluate(UV(u, w)), axis) for (u, w) in ((f.GetBoundingBox().Min.U, f.GetBoundingBox().Min.V),)]
                    if abs(vals[0] - coord*MM) < 0.5*MM:
                        try:
                            a = fc.NewAlignment(view, plane.GetReference(), f.Reference); a.IsLocked = True; res['aligned'] += 1
                        except Exception as ex:
                            res['miss'].append(tag + ' ' + str(ex)[:40])
                        return
        res['miss'].append(tag + ' sin cara')
    cFBp = cFB
    # tablero
    al(vplan, L, tab, -X, -W/2.0, 'X', 'tab L'); al(vplan, R, tab, X, W/2.0, 'X', 'tab R')
    al(vplan, Fr, tab, -Y, -D, 'Y', 'tab F'); al(vplan, cFBp, tab, Y, 0, 'Y', 'tab B')
    al(vplan, HL, tab, X, OH-WH/2.0, 'X', 'hueco L'); al(vplan, HR, tab, -X, OH+WH/2.0, 'X', 'hueco R')
    al(vplan, HF, tab, Y, -RH-DH, 'Y', 'hueco F'); al(vplan, HB, tab, -Y, -RH, 'Y', 'hueco B')
    al(vfront, Tp, tab, Z, HT, 'Z', 'tab top'); al(vfront, TBt, tab, -Z, HT-TT, 'Z', 'tab bot')
    # faldon
    al(vplan, L, fal, -X, -W/2.0, 'X', 'fal L'); al(vplan, R, fal, X, W/2.0, 'X', 'fal R')
    al(vplan, Fr, fal, -Y, -D, 'Y', 'fal F'); al(vplan, FrI, fal, Y, -D+TF, 'Y', 'fal I')
    al(vfront, BBi, fal, -Z, HT-HC+TB, 'Z', 'fal bot'); al(vfront, TBt, fal, Z, HT-TT, 'Z', 'fal top')
    # laterales
    for e_, lx, ix, nm in ((lal, L, Li, 'lal'), (lar, R, Ri, 'lar')):
        s = -1 if nm == 'lal' else 1
        al(vplan, lx, e_, X.Multiply(s), s*W/2.0, 'X', nm + ' ext'); al(vplan, ix, e_, X.Multiply(-s), s*(W/2.0-TS), 'X', nm + ' int')
        al(vplan, FrI, e_, -Y, -D+TF, 'Y', nm + ' F'); al(vplan, cFBp, e_, Y, 0, 'Y', nm + ' B')
        al(vfront, BBi, e_, -Z, HT-HC+TB, 'Z', nm + ' bot'); al(vfront, TBt, e_, Z, HT-TT, 'Z', nm + ' top')
    # fondo cajon
    al(vplan, L, fon, -X, -W/2.0, 'X', 'fon L'); al(vplan, R, fon, X, W/2.0, 'X', 'fon R')
    al(vplan, Fr, fon, -Y, -D, 'Y', 'fon F'); al(vplan, cFBp, fon, Y, 0, 'Y', 'fon B')
    al(vfront, BB, fon, -Z, HT-HC, 'Z', 'fon bot'); al(vfront, BBi, fon, Z, HT-HC+TB, 'Z', 'fon top')
    # entrepano
    al(vplan, L, ent, -X, -W/2.0, 'X', 'ent L'); al(vplan, R, ent, X, W/2.0, 'X', 'ent R')
    al(vplan, SF, ent, -Y, -D+RS, 'Y', 'ent F'); al(vplan, cFBp, ent, Y, 0, 'Y', 'ent B')
    al(vfront, SB, ent, -Z, HE-TE, 'Z', 'ent bot'); al(vfront, ST, ent, Z, HE, 'Z', 'ent top')
    t.Commit()
except Exception:
    t.RollBack(); fd.Close(False); raise
# flexion
def ext_all():
    bs = [e.get_BoundingBox(None) for e in FilteredElementCollector(fd).OfClass(GenericForm)]
    return [round(min(b.Min.X for b in bs)/MM), round(max(b.Max.X for b in bs)/MM), round(min(b.Min.Y for b in bs)/MM), round(max(b.Max.Y for b in bs)/MM), round(min(b.Min.Z for b in bs)/MM), round(max(b.Max.Z for b in bs)/MM)]
res['base'] = ext_all()
t = Transaction(fd, 'flex'); t.Start()
for n, v in (('Ancho', 1600), ('Fondo', 500), ('Altura meson', 900), ('Desfase lavamanos', -300), ('Altura entrepano', 250)):
    fm.Set(P[n], v*MM)
fd.Regenerate(); res['flex'] = ext_all()
t.RollBack()
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(OUT, so); fd.Close(False)
res['saved'] = os.path.exists(OUT)
res['status'] = 'completed_unverified'
__output__ = res
