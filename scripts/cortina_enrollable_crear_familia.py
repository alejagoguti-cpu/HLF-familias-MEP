# -*- coding: utf-8 -*-
# HLF-CORTINA ENROLLABLE SCREEN: tubo en el cajillo, tela blanca hasta el piso, barra inferior. Ancho/Alto parametricos.
# Origen = eje superior (montaje). La tela cuelga hacia abajo hasta 'Alto'.
from Autodesk.Revit.DB import *
from Autodesk.Revit.DB.Visual import *
from Autodesk.Revit.DB.Structure import StructuralType
import os
app = __revit__.Application
doc = __revit__.ActiveUIDocument.Document
F = 304.8; MM = 1/F
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
OUT = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-CORTINA ENROLLABLE SCREEN.rfa'
res = {'aligned': 0, 'miss': []}
class LO(IFamilyLoadOptions):
    def OnFamilyFound(self, a, b):
        b.Value = True; return True
    def OnSharedFamilyFound(self, a, b, c, d):
        c.Value = FamilySource.Family; d.Value = True; return True
for _d in list(app.Documents):
    if _d.IsFamilyDocument and not _d.PathName:
        try: _d.Close(False)
        except Exception: pass
fd = app.NewFamilyDocument(TPL); fc = fd.FamilyCreate; fm = fd.FamilyManager
vplan = [v for v in FilteredElementCollector(fd).OfClass(View) if v.ViewType == ViewType.FloorPlan and not v.IsTemplate][0]
vfront = [v for v in FilteredElementCollector(fd).OfClass(View) if v.ViewType == ViewType.Elevation and v.Name == 'Front'][0]
cLR = [r for r in FilteredElementCollector(fd).OfClass(ReferencePlane) if r.Name == 'Center (Left/Right)'][0]
lvl = [l for l in FilteredElementCollector(fd).OfClass(Level)][0]
W0, H0 = 1500, 2000
def rect(x0, y0, x1, y1, z):
    a = CurveArray(); pts = [XYZ(x0*MM, y0*MM, z*MM), XYZ(x1*MM, y0*MM, z*MM), XYZ(x1*MM, y1*MM, z*MM), XYZ(x0*MM, y1*MM, z*MM)]
    for i in range(4): a.Append(Line.CreateBound(pts[i], pts[(i+1) % 4]))
    return a
t = Transaction(fd, 'cortina'); t.Start()
try:
    fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_GenericModel)
    if fm.CurrentType is None: fm.NewType('Screen blanco')
    pW = fm.AddParameter('Ancho cortina', GroupTypeId.Geometry, SpecTypeId.Length, True); fm.Set(pW, W0*MM)
    pH = fm.AddParameter('Alto cortina', GroupTypeId.Geometry, SpecTypeId.Length, True); fm.Set(pH, H0*MM)
    def M(n, rgb):
        m = fd.GetElement(Material.Create(fd, n)); m.Color = Color(*rgb); return m.Id
    mT = M('HLF-CORTINA SCREEN BLANCO', (236, 234, 228)); mA = M('HLF-CORTINA ALUMINIO BLANCO', (242, 242, 240))
    def rX(x, n):
        r = fc.NewReferencePlane(XYZ(x*MM, -1, 0), XYZ(x*MM, 1, 0), XYZ.BasisZ, vplan); r.Name = n; return r
    def rZ(z, n):
        r = fc.NewReferencePlane(XYZ(-1, 0, z*MM), XYZ(1, 0, z*MM), XYZ.BasisY, vfront); r.Name = n; return r
    Lp = rX(-W0/2.0, 'Borde izq'); Rp = rX(W0/2.0, 'Borde der')
    Bp = rZ(-H0, 'Fondo tela'); Tp = rZ(-H0+28, 'Tope barra')
    fd.Regenerate()
    def dimH(refs, y, label=None, eq=False):
        ra = ReferenceArray()
        for r in refs: ra.Append(r)
        d = fc.NewDimension(vfront, Line.CreateBound(XYZ(-3, 0, y*MM), XYZ(3, 0, y*MM)), ra)
        if label: d.FamilyLabel = label
        if eq: d.AreSegmentsEqual = True
        return d
    def dimV(refs, x, label=None, lock=False):
        ra = ReferenceArray()
        for r in refs: ra.Append(r)
        d = fc.NewDimension(vfront, Line.CreateBound(XYZ(x*MM, 0, -10), XYZ(x*MM, 0, 3)), ra)
        if label: d.FamilyLabel = label
        if lock: d.IsLocked = True
        return d
    dimH([Lp.GetReference(), Rp.GetReference()], 300, pW)
    dimH([Lp.GetReference(), cLR.GetReference(), Rp.GetReference()], 400, eq=True)
    dimV([Bp.GetReference(), lvl.GetPlaneReference()], W0/2.0+300, pH)
    dimV([Bp.GetReference(), Tp.GetReference()], W0/2.0+450, lock=True)
    fd.Regenerate()
    def extZ(loop, z0, z1, mat):
        caa = CurveArrArray(); caa.Append(loop)
        e = fc.NewExtrusion(True, caa, SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, z0*MM))), (z1-z0)*MM)
        e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mat); return e
    # tela 1 mm, desde el tubo hasta el fondo
    tela = extZ(rect(-W0/2.0, -0.5, W0/2.0, 0.5, -H0), -H0, -22, mT)
    # barra inferior 28 x 14
    barra = extZ(rect(-W0/2.0, -7, W0/2.0, 7, -H0), -H0, -H0+28, mA)
    # tubo/cofre (seccion octogonal 44) a lo ancho, eje z=-22
    oc = CurveArray(); import math
    P = [XYZ(0, 22*math.cos(math.pi/8+k*math.pi/4)*MM, (-22+22*math.sin(math.pi/8+k*math.pi/4))*MM) for k in range(8)]
    P = [XYZ(-W0/2.0*MM, p.Y, p.Z) for p in P]
    for k in range(8): oc.Append(Line.CreateBound(P[k], P[(k+1) % 8]))
    caa = CurveArrArray(); caa.Append(oc)
    tubo = fc.NewExtrusion(True, caa, SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisX, XYZ(-W0/2.0*MM, 0, 0))), W0*MM)
    tubo.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mA)
    fd.Regenerate()
    def al(view, plane, e_, n, test, tag):
        o = Options(); o.ComputeReferences = True; o.View = view
        for gg in e_.get_Geometry(o):
            if not isinstance(gg, Solid): continue
            for f in gg.Faces:
                if isinstance(f, PlanarFace) and f.FaceNormal.IsAlmostEqualTo(n) and test(f.Origin):
                    try:
                        a = fc.NewAlignment(view, plane.GetReference(), f.Reference); a.IsLocked = True; res['aligned'] += 1; return
                    except Exception as ex:
                        res['miss'].append(tag + ':' + str(ex)[:60]); return
        res['miss'].append(tag)
    X = XYZ.BasisX; Z = XYZ.BasisZ
    nearX = lambda v: (lambda p: abs(p.X - v*MM) < 0.5*MM)
    nearZ = lambda v: (lambda p: abs(p.Z - v*MM) < 0.5*MM)
    for e_, nm in ((tela, 'tela'), (barra, 'barra'), (tubo, 'tubo')):
        al(vplan, Lp, e_, -X, nearX(-W0/2.0), nm + ' L'); al(vplan, Rp, e_, X, nearX(W0/2.0), nm + ' R')
    al(vfront, Bp, tela, -Z, nearZ(-H0), 'tela fondo'); al(vfront, Bp, barra, -Z, nearZ(-H0), 'barra fondo')
    al(vfront, Tp, barra, Z, nearZ(-H0+28), 'barra tope')
    t.Commit()
except Exception:
    t.RollBack(); fd.Close(False); raise
t = Transaction(fd, 'flex'); t.Start()
fm.Set(pW, 900*MM); fm.Set(pH, 1500*MM); fd.Regenerate()
bs = [e.get_BoundingBox(None) for e in FilteredElementCollector(fd).OfClass(GenericForm)]
res['flex_900x1500'] = [round((max(b.Max.X for b in bs) - min(b.Min.X for b in bs))*F), round((max(b.Max.Z for b in bs) - min(b.Min.Z for b in bs))*F)]
t.RollBack()
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(OUT, so); fd.Close(False)
# ---- cargar y colocar 2 panos en el cajillo de la ventana de la 215
t = Transaction(doc, 'HLF cargar cortina'); t.Start()
doc.LoadFamily(OUT, LO()); t.Commit()
sym = [s for s in FilteredElementCollector(doc).OfClass(FamilySymbol) if s.Family.Name == 'HLF-CORTINA ENROLLABLE SCREEN'][0]
lv = [l for l in FilteredElementCollector(doc).OfClass(Level) if l.Name == 'PISO 2'][0]
t = Transaction(doc, 'HLF 215 cortinas enrollables (foto obra)'); t.Start()
if not sym.IsActive: sym.Activate()
out = []
for cx, w in ((-2978.5, 1513), (-1455.5, 1513)):
    i = doc.Create.NewFamilyInstance(XYZ(cx*MM, 334020*MM, lv.Elevation), sym, lv, StructuralType.NonStructural)
    p = i.get_Parameter(BuiltInParameter.INSTANCE_ELEVATION_PARAM)
    if p is None or p.IsReadOnly: p = i.get_Parameter(BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM)
    p.Set(5030*MM - lv.Elevation)
    i.LookupParameter('Ancho cortina').Set(w*MM)
    i.LookupParameter('Alto cortina').Set((5030-3020)*MM)
    i.LookupParameter('Comentarios').Set('HLF P2 | 215 | cortina enrollable screen blanca (foto obra)')
    out.append(i)
res['commit'] = str(t.Commit())
res['cortinas'] = []
for i in out:
    b = i.get_BoundingBox(None)
    res['cortinas'].append([int(i.Id.Value), [round(b.Min.X*F), round(b.Max.X*F), round(b.Min.Y*F), round(b.Max.Y*F), round(b.Min.Z*F), round(b.Max.Z*F)]])
# apariencia
mats = dict((m.Name, m) for m in FilteredElementCollector(doc).OfClass(Material))
base = [a for a in FilteredElementCollector(doc).OfClass(AppearanceAssetElement) if a.Name == 'HLF-ROCIADOR ESCUDO BLANCO APARIENCIA'][0]
SPEC = {'HLF-CORTINA SCREEN BLANCO': ((236, 234, 228), 0.1), 'HLF-CORTINA ALUMINIO BLANCO': ((242, 242, 240), 0.5)}
t = Transaction(doc, 'apariencia'); t.Start()
for n in SPEC:
    m = mats.get(n)
    if not m: continue
    an = n + ' APARIENCIA'; ex = [a for a in FilteredElementCollector(doc).OfClass(AppearanceAssetElement) if a.Name == an]
    m.AppearanceAssetId = (ex[0] if ex else base.Duplicate(an)).Id
t.Commit()
t = Transaction(doc, 'color'); t.Start()
for n, (rgb, gl) in SPEC.items():
    m = mats.get(n)
    if not m: continue
    with AppearanceAssetEditScope(doc) as sc:
        ed = sc.Start(m.AppearanceAssetId); ed.FindByName('generic_diffuse').SetValueAsColor(Color(*rgb))
        g = ed.FindByName('generic_glossiness')
        if g is not None:
            try: g.Value = gl
            except Exception: pass
        sc.Commit(True)
    m.Color = Color(*rgb)
t.Commit()
doc.Save(SaveOptions())
__output__ = res
