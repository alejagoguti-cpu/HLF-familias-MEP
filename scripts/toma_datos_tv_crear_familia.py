# -*- coding: utf-8 -*-
# HLF-TOMA DATOS TV (coaxial F + puerto red), placa gris grafito, basada en plano de trabajo.
# Placa en el plano XY del nivel de referencia; sobresale en +Z (hacia el recinto al colocarla en una cara).
from Autodesk.Revit.DB import *
import os, math
app = __revit__.Application
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
OUT = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-TOMA DATOS TV GRIS.rfa'
MM = 1/304.8
W, H, T = 120, 80, 8
for _d in list(app.Documents):
    if _d.IsFamilyDocument and not _d.PathName:
        try: _d.Close(False)
        except Exception: pass
fd = app.NewFamilyDocument(TPL)
fc = fd.FamilyCreate; fm = fd.FamilyManager
res = {'aligned': 0, 'errs': []}
views = list(FilteredElementCollector(fd).OfClass(View))
vplan = [v for v in views if v.ViewType == ViewType.FloorPlan and not v.IsTemplate][0]
rps = dict((r.Name, r) for r in FilteredElementCollector(fd).OfClass(ReferencePlane))
cLR = rps['Center (Left/Right)']; cFB = rps['Center (Front/Back)']
lvl = list(FilteredElementCollector(fd).OfClass(Level))[0]
t = Transaction(fd, 'datos'); t.Start()
fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_DataDevices)
p = fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_WORK_PLANE_BASED)
if p and not p.IsReadOnly: p.Set(1)
if fm.CurrentType is None: fm.NewType('120x80 mm')
pW = fm.AddParameter('Ancho', GroupTypeId.Geometry, SpecTypeId.Length, False)
pH = fm.AddParameter('Alto', GroupTypeId.Geometry, SpecTypeId.Length, False)
pM = fm.AddParameter('Material placa', GroupTypeId.Materials, SpecTypeId.Reference.Material, False)
fm.Set(pW, W*MM); fm.Set(pH, H*MM)
def rpX(x, n):
    r = fc.NewReferencePlane(XYZ(x*MM, -1, 0), XYZ(x*MM, 1, 0), XYZ.BasisZ, vplan); r.Name = n; return r
def rpY(y, n):
    r = fc.NewReferencePlane(XYZ(-1, y*MM, 0), XYZ(1, y*MM, 0), XYZ.BasisZ, vplan); r.Name = n; return r
L = rpX(-W/2.0, 'Izquierda'); R = rpX(W/2.0, 'Derecha'); B = rpY(-H/2.0, 'Abajo'); Tp = rpY(H/2.0, 'Arriba')
fd.Regenerate()
def dim(refs, line, label=None, eq=False):
    ra = ReferenceArray()
    for r in refs: ra.Append(r)
    d = fc.NewDimension(vplan, line, ra)
    if label is not None: d.FamilyLabel = label
    if eq: d.AreSegmentsEqual = True
dim([L.GetReference(), R.GetReference()], Line.CreateBound(XYZ(-1, -0.6, 0), XYZ(1, -0.6, 0)), pW)
dim([L.GetReference(), cLR.GetReference(), R.GetReference()], Line.CreateBound(XYZ(-1, -0.75, 0), XYZ(1, -0.75, 0)), eq=True)
dim([B.GetReference(), Tp.GetReference()], Line.CreateBound(XYZ(0.6, -1, 0), XYZ(0.6, 1, 0)), pH)
dim([B.GetReference(), cFB.GetReference(), Tp.GetReference()], Line.CreateBound(XYZ(0.75, -1, 0), XYZ(0.75, 1, 0)), eq=True)
def M(n, rgb):
    m = fd.GetElement(Material.Create(fd, n)); m.Color = Color(*rgb); return m.Id
mPlaca = M('HLF-PLACA GRIS GRAFITO', (118, 118, 120))
mMod = M('HLF-PLACA MODULO GRIS', (150, 150, 152))
mNeg = M('HLF-PLACA PUERTO NEGRO', (25, 25, 25))
mCro = M('HLF-PLACA CONECTOR CROMO', (200, 200, 205))
mEti = M('HLF-PLACA ETIQUETA BLANCA', (235, 235, 230))
fm.Set(pM, mPlaca)
sp0 = SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ.Zero))
def rect(x0, y0, x1, y1, z=0):
    a = CurveArray(); pts = [XYZ(x0*MM, y0*MM, z*MM), XYZ(x1*MM, y0*MM, z*MM), XYZ(x1*MM, y1*MM, z*MM), XYZ(x0*MM, y1*MM, z*MM)]
    for i in range(4): a.Append(Line.CreateBound(pts[i], pts[(i+1) % 4]))
    return a
def circ(cx, cy, r, z=0):
    a = CurveArray()
    a.Append(Arc.Create(XYZ((cx+r)*MM, cy*MM, z*MM), XYZ((cx-r)*MM, cy*MM, z*MM), XYZ(cx*MM, (cy+r)*MM, z*MM)))
    a.Append(Arc.Create(XYZ((cx-r)*MM, cy*MM, z*MM), XYZ((cx+r)*MM, cy*MM, z*MM), XYZ(cx*MM, (cy-r)*MM, z*MM)))
    return a
def ext(loops, z0, z1, mat):
    caa = CurveArrArray()
    for l in loops: caa.Append(l)
    sp = SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, z0*MM)))
    e = fc.NewExtrusion(True, caa, sp, (z1-z0)*MM)
    e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mat)
    return e
caa = CurveArrArray(); caa.Append(rect(-W/2.0, -H/2.0, W/2.0, H/2.0))
plate = fc.NewExtrusion(True, caa, sp0, T*MM)
fm.AssociateElementParameterToFamilyParameter(plate.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM), pM)
# modulo centrado (tamaño fijo, como el mecanismo real)
ext([rect(-36, -18, 36, 18, T)], T, T+1, mMod)
# puerto de red redondo (izquierda) y conector coaxial F (derecha)
ext([circ(-14, 0, 7.5, T+1)], T+1, T+2, mNeg)
ext([circ(-14, 0, 4.5, T+2)], T+2, T+3, mNeg)
ext([circ(13, 0, 6, T+1)], T+1, T+3.5, mCro)           # base hexagonal (aprox.)
ext([circ(13, 0, 4.7, T+3.5)], T+3.5, T+12, mCro)             # rosca F
ext([circ(13, 0, 1.2, T+12)], T+12, T+13, mCro)           # pin
# etiqueta pequeña arriba a la izquierda (como la foto)
ext([rect(-36, 20, -14, 26, T)], T, T+1, mEti)
fd.Regenerate()
# amarrar la placa a los planos
o = Options(); o.ComputeReferences = True
for g in plate.get_Geometry(o):
    if not isinstance(g, Solid): continue
    for f in g.Faces:
        if not isinstance(f, PlanarFace): continue
        n = f.FaceNormal
        for plane, nv, coord, ax in ((L, -XYZ.BasisX, -W/2.0, 'X'), (R, XYZ.BasisX, W/2.0, 'X'), (B, -XYZ.BasisY, -H/2.0, 'Y'), (Tp, XYZ.BasisY, H/2.0, 'Y')):
            if n.IsAlmostEqualTo(nv) and abs(getattr(f.Origin, ax) - coord*MM) < 0.5*MM:
                try:
                    a = fc.NewAlignment(vplan, plane.GetReference(), f.Reference); a.IsLocked = True; res['aligned'] += 1
                except Exception as ex:
                    res['errs'].append(str(ex)[:60])
t.Commit()
t = Transaction(fd, 'flex'); t.Start()
fm.Set(pW, 150*MM); fm.Set(pH, 100*MM); fd.Regenerate()
bb = plate.get_BoundingBox(None); res['flex'] = [round((bb.Max.X-bb.Min.X)/MM), round((bb.Max.Y-bb.Min.Y)/MM)]
t.RollBack()
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(OUT, so); fd.Close(False)
res['saved'] = os.path.exists(OUT)
res['status'] = 'completed_unverified'
__output__ = res
