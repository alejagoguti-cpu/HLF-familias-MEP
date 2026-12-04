# -*- coding: utf-8 -*-
from Autodesk.Revit.DB import *
from Autodesk.Revit.DB.Visual import *
from System.Collections.Generic import List
import os
app = __revit__.Application
doc = __revit__.ActiveUIDocument.Document
F = 304.8; MM = 1/F
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
DIR = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias'
TERMO = os.path.join(DIR, 'HLF-TERMOSTATO AIRE PARED.rfa')
TOAL = os.path.join(DIR, 'HLF-TOALLERO BARRA CROMO.rfa')
res = {'aligned': 0, 'miss': []}
class LO(IFamilyLoadOptions):
    def OnFamilyFound(self, a, b):
        b.Value = True; return True
    def OnSharedFamilyFound(self, a, b, c, d):
        c.Value = FamilySource.Family; d.Value = True; return True
def newfam(cat):
    for _d in list(app.Documents):
        if _d.IsFamilyDocument and not _d.PathName:
            try: _d.Close(False)
            except Exception: pass
    fd = app.NewFamilyDocument(TPL)
    return fd
def rect(x0, y0, x1, y1, z):
    a = CurveArray(); pts = [XYZ(x0*MM, y0*MM, z*MM), XYZ(x1*MM, y0*MM, z*MM), XYZ(x1*MM, y1*MM, z*MM), XYZ(x0*MM, y1*MM, z*MM)]
    for i in range(4): a.Append(Line.CreateBound(pts[i], pts[(i+1) % 4]))
    return a
def circ(cx, cy, r, z):
    a = CurveArray()
    a.Append(Arc.Create(XYZ((cx+r)*MM, cy*MM, z*MM), XYZ((cx-r)*MM, cy*MM, z*MM), XYZ(cx*MM, (cy+r)*MM, z*MM)))
    a.Append(Arc.Create(XYZ((cx-r)*MM, cy*MM, z*MM), XYZ((cx+r)*MM, cy*MM, z*MM), XYZ(cx*MM, (cy-r)*MM, z*MM)))
    return a

# ---------- 1. termostato (caja blanca vertical 86x120, pantalla y 3 botones)
fd = newfam(None); fc = fd.FamilyCreate
t = Transaction(fd, 'termostato'); t.Start()
try:
    try: fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_MechanicalControlDevices)
    except Exception: fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_ElectricalFixtures)
    fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_WORK_PLANE_BASED).Set(1)
    fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_ALWAYS_VERTICAL).Set(0)
    if fd.FamilyManager.CurrentType is None: fd.FamilyManager.NewType('Control pared 86x120')
    def M(n, rgb):
        m = fd.GetElement(Material.Create(fd, n)); m.Color = Color(*rgb); return m.Id
    mB = M('HLF-TERMOSTATO BLANCO', (238, 238, 234)); mP = M('HLF-PANTALLA NEGRA', (22, 24, 28)); mT = M('HLF-TERMOSTATO BOTON GRIS', (170, 170, 172))
    def ext(loop, z0, z1, mat):
        caa = CurveArrArray(); caa.Append(loop)
        e = fc.NewExtrusion(True, caa, SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, z0*MM))), (z1-z0)*MM)
        e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mat); return e
    ext(rect(-43, -60, 43, 60, 0), 0, 16, mB)          # cuerpo
    ext(rect(-38, -55, 38, 55, 16), 16, 18, mB)        # frente biselado
    ext(rect(-28, 5, 28, 42, 18), 18, 19, mP)          # pantalla
    for x in (-20, 0, 20):
        ext(circ(x, -25, 6, 18), 18, 20, mT)            # botones
    t.Commit()
except Exception:
    t.RollBack(); fd.Close(False); raise
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(TERMO, so); fd.Close(False)

# ---------- 2. toallero parametrico (barra plana cromada sobre 2 soportes)
fd = newfam(None); fc = fd.FamilyCreate; fm = fd.FamilyManager
vplan = [v for v in FilteredElementCollector(fd).OfClass(View) if v.ViewType == ViewType.FloorPlan and not v.IsTemplate][0]
vfront = [v for v in FilteredElementCollector(fd).OfClass(View) if v.ViewType == ViewType.Elevation and v.Name == 'Front'][0]
cLR = [r for r in FilteredElementCollector(fd).OfClass(ReferencePlane) if r.Name == 'Center (Left/Right)'][0]
L0 = 500
t = Transaction(fd, 'toallero'); t.Start()
try:
    fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_GenericModel)
    fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_WORK_PLANE_BASED).Set(1)
    fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_ALWAYS_VERTICAL).Set(0)
    if fm.CurrentType is None: fm.NewType('Cromo')
    pL = fm.AddParameter('Largo toallero', GroupTypeId.Geometry, SpecTypeId.Length, True); fm.Set(pL, L0*MM)
    mC = Material.Create(fd, 'HLF-CROMO BRILLANTE'); fd.GetElement(mC).Color = Color(210, 212, 216)
    def rX(x, n):
        r = fc.NewReferencePlane(XYZ(x*MM, -1, 0), XYZ(x*MM, 1, 0), XYZ.BasisZ, vplan); r.Name = n; return r
    Lp = rX(-L0/2.0, 'Extremo izq'); Rp = rX(L0/2.0, 'Extremo der')
    Li = rX(-L0/2.0+18, 'Soporte izq'); Ri = rX(L0/2.0-18, 'Soporte der')
    fd.Regenerate()
    def dim(refs, y, label=None, eq=False):
        ra = ReferenceArray()
        for r in refs: ra.Append(r)
        d = fc.NewDimension(vfront, Line.CreateBound(XYZ(-3, 0, -y*MM), XYZ(3, 0, -y*MM)), ra)
        if label: d.FamilyLabel = label
        if eq: d.AreSegmentsEqual = True
    dim([Lp.GetReference(), Rp.GetReference()], 200, pL)
    dim([Lp.GetReference(), cLR.GetReference(), Rp.GetReference()], 260, eq=True)
    pS = fm.AddParameter('Ancho soporte', GroupTypeId.Geometry, SpecTypeId.Length, False); fm.Set(pS, 18*MM)
    dim([Lp.GetReference(), Li.GetReference()], 320, pS)
    dim([Ri.GetReference(), Rp.GetReference()], 320, pS)
    fd.Regenerate()
    def ext(loop, z0, z1):
        caa = CurveArrArray(); caa.Append(loop)
        e = fc.NewExtrusion(True, caa, SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, z0*MM))), (z1-z0)*MM)
        e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mC); return e
    bar = ext(rect(-L0/2.0, -10, L0/2.0, 10, 32), 32, 40)                 # barra plana 20 x 8
    s1 = ext(rect(-L0/2.0, -9, -L0/2.0+18, 9, 0), 0, 32)                  # soporte izq (roseta cuadrada)
    s2 = ext(rect(L0/2.0-18, -9, L0/2.0, 9, 0), 0, 32)                    # soporte der
    fd.Regenerate()
    X = XYZ.BasisX
    def al(plane, e_, n, coord, tag):
        o = Options(); o.ComputeReferences = True
        for gg in e_.get_Geometry(o):
            if not isinstance(gg, Solid): continue
            for f in gg.Faces:
                if isinstance(f, PlanarFace) and f.FaceNormal.IsAlmostEqualTo(n) and abs(f.Origin.X - coord*MM) < 0.5*MM:
                    a = fc.NewAlignment(vplan, plane.GetReference(), f.Reference); a.IsLocked = True; res['aligned'] += 1; return
        res['miss'].append(tag)
    al(Lp, bar, -X, -L0/2.0, 'bar L'); al(Rp, bar, X, L0/2.0, 'bar R')
    al(Lp, s1, -X, -L0/2.0, 's1 L'); al(Li, s1, X, -L0/2.0+18, 's1 I')
    al(Rp, s2, X, L0/2.0, 's2 R'); al(Ri, s2, -X, L0/2.0-18, 's2 I')
    t.Commit()
except Exception:
    t.RollBack(); fd.Close(False); raise
t = Transaction(fd, 'flex'); t.Start()
fm.Set(pL, 800*MM); fd.Regenerate()
bs = [e.get_BoundingBox(None) for e in FilteredElementCollector(fd).OfClass(GenericForm)]
res['toallero_flex800'] = round((max(b.Max.X for b in bs) - min(b.Min.X for b in bs))*F)
t.RollBack()
fd.SaveAs(TOAL, so); fd.Close(False)

# ---------- 3. cargar y colocar en la 215
t = Transaction(doc, 'HLF cargar termostato y toallero'); t.Start()
doc.LoadFamily(TERMO, LO()); doc.LoadFamily(TOAL, LO()); t.Commit()
sT = [s for s in FilteredElementCollector(doc).OfClass(FamilySymbol) if s.Family.Name == 'HLF-TERMOSTATO AIRE PARED'][0]
sW = [s for s in FilteredElementCollector(doc).OfClass(FamilySymbol) if s.Family.Name == 'HLF-TOALLERO BARRA CROMO'][0]
v = [x for x in FilteredElementCollector(doc).OfClass(View3D) if x.Name == 'HLF TMP RAYOS'][0]
riW = ReferenceIntersector(ElementClassFilter(Wall), FindReferenceTarget.Face, v)
riM = ReferenceIntersector(ElementIdSetFilter(List[ElementId]([ElementId(835284)])), FindReferenceTarget.Face, v)
t = Transaction(doc, 'HLF 215 termostato del aire + toallero del meson'); t.Start()
for s in (sT, sW):
    if not s.IsActive: s.Activate()
h = riW.FindNearest(XYZ(-2330*MM, 338500*MM, 4450*MM), XYZ.BasisY); ref = h.GetReference()
th = doc.Create.NewFamilyInstance(ref, ref.GlobalPoint, XYZ(1, 0, 0), sT)
th.LookupParameter('Comentarios').Set('HLF P2 | 215 | termostato / control del aire (foto obra)')
res['termo_muro'] = doc.GetElement(ref.ElementId).Name
h = riM.FindNearest(XYZ(-2427*MM, 341000*MM, 3755*MM), XYZ.BasisY); ref = h.GetReference()
tw = doc.Create.NewFamilyInstance(ref, ref.GlobalPoint, XYZ(1, 0, 0), sW)
tw.LookupParameter('Comentarios').Set('HLF P2 | 215 | toallero frente al lavamanos (logica 214)')
doc.Regenerate()
for k, e in (('termostato', th), ('toallero', tw)):
    b = e.get_BoundingBox(None)
    res[k] = [int(e.Id.Value), [round(b.Min.X*F), round(b.Max.X*F), round(b.Min.Y*F), round(b.Max.Y*F), round(b.Min.Z*F), round(b.Max.Z*F)]]
res['commit'] = str(t.Commit())
# apariencias
mats = dict((m.Name, m) for m in FilteredElementCollector(doc).OfClass(Material))
base = [a for a in FilteredElementCollector(doc).OfClass(AppearanceAssetElement) if a.Name == 'HLF-ROCIADOR ESCUDO BLANCO APARIENCIA'][0]
SPEC = {'HLF-TERMOSTATO BLANCO': ((238, 238, 234), 0.5), 'HLF-PANTALLA NEGRA': ((22, 24, 28), 0.9), 'HLF-TERMOSTATO BOTON GRIS': ((170, 170, 172), 0.5)}
t = Transaction(doc, 'apariencia'); t.Start()
for n in SPEC:
    m = mats.get(n)
    if m and m.AppearanceAssetId == ElementId.InvalidElementId:
        m.AppearanceAssetId = base.Duplicate(n + ' APARIENCIA').Id
t.Commit()
t = Transaction(doc, 'color'); t.Start()
for n, (rgb, gl) in SPEC.items():
    m = mats.get(n)
    if not m: continue
    with AppearanceAssetEditScope(doc) as sc:
        ed = sc.Start(m.AppearanceAssetId); ed.FindByName('generic_diffuse').SetValueAsColor(Color(*rgb))
        sc.Commit(True)
t.Commit()
doc.Save(SaveOptions())
res['status'] = 'completed_unverified'
__output__ = res
