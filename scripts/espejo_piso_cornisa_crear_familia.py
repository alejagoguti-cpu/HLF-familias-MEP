# -*- coding: utf-8 -*-
# HLF-MOB ESP-03 Espejo Piso Cornisa: rectangular, marco negro delgado, parametrico.
# Origen = centro inferior de la cara del muro. Espejo hacia -Y (vista Front).
from Autodesk.Revit.DB import *
import os
app = __revit__.Application
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
OUT = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-MOB ESP-03 Espejo Piso Cornisa.rfa'
MM = 1/304.8
W, H, B, M, FD, E = 1280, 1955, 0, 25, 30, 6
for _d in list(app.Documents):
    if _d.IsFamilyDocument and not _d.PathName:
        try: _d.Close(False)
        except Exception: pass
fd = app.NewFamilyDocument(TPL)
fc = fd.FamilyCreate; fm = fd.FamilyManager
res = {'aligned': 0, 'align_err': [], 'dims': 0}

views = list(FilteredElementCollector(fd).OfClass(View))
vplan = [v for v in views if v.ViewType == ViewType.FloorPlan and not v.IsTemplate][0]
vfront = [v for v in views if v.ViewType == ViewType.Elevation and v.Name == 'Front'][0]
rps = dict((r.Name, r) for r in FilteredElementCollector(fd).OfClass(ReferencePlane))
cLR = rps['Center (Left/Right)']; cFB = rps['Center (Front/Back)']
lvl = list(FilteredElementCollector(fd).OfClass(Level))[0]

t = Transaction(fd, 'espejo'); t.Start()
fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_GenericModel)
if fm.CurrentType is None:
    fm.NewType('Estandar')

def P(name, val):
    p = fm.AddParameter(name, GroupTypeId.Geometry, SpecTypeId.Length, True)
    return p
pW = P('Ancho', W); pH = P('Alto', H); pB = P('Altura base', B)
pM = P('Ancho marco', M); pF = P('Fondo marco', FD); pE = P('Espesor espejo', E)
pMatM = fm.AddParameter('Material marco', GroupTypeId.Materials, SpecTypeId.Reference.Material, False)
pMatE = fm.AddParameter('Material espejo', GroupTypeId.Materials, SpecTypeId.Reference.Material, False)
for p, v in [(pW, W), (pH, H), (pB, B), (pM, M), (pF, FD), (pE, E)]:
    fm.Set(p, v*MM)

def rpX(x, name):   # plano normal X
    r = fc.NewReferencePlane(XYZ(x*MM, -1, 0), XYZ(x*MM, 1, 0), XYZ.BasisZ, vplan); r.Name = name; return r
def rpZ(z, name):   # plano normal Z
    r = fc.NewReferencePlane(XYZ(-1, 0, z*MM), XYZ(1, 0, z*MM), XYZ.BasisY, vfront); r.Name = name; return r
def rpY(y, name):   # plano normal Y
    r = fc.NewReferencePlane(XYZ(-1, y*MM, 0), XYZ(1, y*MM, 0), XYZ.BasisZ, vplan); r.Name = name; return r
L = rpX(-W/2.0, 'Izquierda'); R = rpX(W/2.0, 'Derecha')
iL = rpX(-W/2.0+M, 'Marco izq'); iR = rpX(W/2.0-M, 'Marco der')
Bo = rpZ(B, 'Base'); To = rpZ(B+H, 'Tope')
iB = rpZ(B+M, 'Marco inf'); iT = rpZ(B+H-M, 'Marco sup')
Fr = rpY(-FD, 'Frente marco'); Gl = rpY(-E, 'Frente espejo')
fd.Regenerate()

def dim(view, refs, line, label=None, eq=False):
    ra = ReferenceArray()
    for r in refs: ra.Append(r)
    d = fc.NewDimension(view, line, ra)
    if label is not None: d.FamilyLabel = label
    if eq: d.AreSegmentsEqual = True
    res['dims'] += 1
    return d
zl = -300*MM; yl = -600*MM
lnX_f = Line.CreateBound(XYZ(-2, 0, zl), XYZ(2, 0, zl))
dim(vfront, [L.GetReference(), R.GetReference()], lnX_f, pW)
dim(vfront, [L.GetReference(), cLR.GetReference(), R.GetReference()], Line.CreateBound(XYZ(-2, 0, zl-150*MM), XYZ(2, 0, zl-150*MM)), eq=True)
dim(vfront, [L.GetReference(), iL.GetReference()], Line.CreateBound(XYZ(-2, 0, zl+150*MM), XYZ(2, 0, zl+150*MM)), pM)
dim(vfront, [iR.GetReference(), R.GetReference()], Line.CreateBound(XYZ(-2, 0, zl+150*MM), XYZ(2, 0, zl+150*MM)), pM)
xl = W/2.0*MM + 400*MM
lnZ = lambda x: Line.CreateBound(XYZ(x, 0, -1), XYZ(x, 0, 10))
dim(vfront, [lvl.GetPlaneReference(), Bo.GetReference()], lnZ(xl), pB)
dim(vfront, [Bo.GetReference(), To.GetReference()], lnZ(xl+150*MM), pH)
dim(vfront, [Bo.GetReference(), iB.GetReference()], lnZ(xl+300*MM), pM)
dim(vfront, [iT.GetReference(), To.GetReference()], lnZ(xl+300*MM), pM)
lnY = Line.CreateBound(XYZ(xl, -2, 0), XYZ(xl, 2, 0))
dim(vplan, [Fr.GetReference(), cFB.GetReference()], lnY, pF)
dim(vplan, [Gl.GetReference(), cFB.GetReference()], Line.CreateBound(XYZ(xl+150*MM, -2, 0), XYZ(xl+150*MM, 2, 0)), pE)
fd.Regenerate()

# geometria
sp = SketchPlane.Create(fd, cFB.Id)
sgn = -1.0 if sp.GetPlane().Normal.Y > 0 else 1.0
def rect(x0, z0, x1, z1):
    a = CurveArray()
    pts = [XYZ(x0*MM, 0, z0*MM), XYZ(x1*MM, 0, z0*MM), XYZ(x1*MM, 0, z1*MM), XYZ(x0*MM, 0, z1*MM)]
    for i in range(4): a.Append(Line.CreateBound(pts[i], pts[(i+1) % 4]))
    return a
caa = CurveArrArray(); caa.Append(rect(-W/2.0, B, W/2.0, B+H)); caa.Append(rect(-W/2.0+M, B+M, W/2.0-M, B+H-M))
frame = fc.NewExtrusion(True, caa, sp, sgn*FD*MM)
cag = CurveArrArray(); cag.Append(rect(-W/2.0+M, B+M, W/2.0-M, B+H-M))
glass = fc.NewExtrusion(True, cag, sp, sgn*E*MM)
fm.AssociateElementParameterToFamilyParameter(frame.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM), pMatM)
fm.AssociateElementParameterToFamilyParameter(glass.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM), pMatE)
def mat(name, rgb):
    ex = [m for m in FilteredElementCollector(fd).OfClass(Material) if m.Name == name]
    mid = ex[0].Id if ex else Material.Create(fd, name)
    fd.GetElement(mid).Color = Color(*rgb)
    return mid
fm.Set(pMatM, mat('HLF-ACERO NEGRO', (25, 25, 25)))
fm.Set(pMatE, mat('HLF-ESPEJO PLATA', (200, 205, 210)))
fd.Regenerate()

def faces(ext):
    o = Options(); o.ComputeReferences = True
    out = []
    for g in ext.get_Geometry(o):
        if isinstance(g, Solid):
            for f in g.Faces:
                if isinstance(f, PlanarFace): out.append(f)
    return out
def align(view, plane, ext, nrm, coord, axis):
    for f in faces(ext):
        n = f.FaceNormal
        if n.IsAlmostEqualTo(nrm) and abs(getattr(f.Origin, axis) - coord*MM) < 0.5*MM:
            try:
                a = fc.NewAlignment(view, plane.GetReference(), f.Reference); a.IsLocked = True
                res['aligned'] += 1; return
            except Exception as ex:
                res['align_err'].append(str(ex)[:60]); return
    res['align_err'].append('no face %s %s' % (plane.Name, ext.Id.Value))
X, Z, Y = XYZ.BasisX, XYZ.BasisZ, XYZ.BasisY
for ext, outer in [(frame, True)]:
    align(vfront, L, ext, -X, -W/2.0, 'X'); align(vfront, R, ext, X, W/2.0, 'X')
    align(vfront, Bo, ext, -Z, B, 'Z'); align(vfront, To, ext, Z, B+H, 'Z')
    align(vfront, iL, ext, X, -W/2.0+M, 'X'); align(vfront, iR, ext, -X, W/2.0-M, 'X')
    align(vfront, iB, ext, Z, B+M, 'Z'); align(vfront, iT, ext, -Z, B+H-M, 'Z')
    align(vplan, Fr, ext, -Y, -FD, 'Y')
align(vfront, iL, glass, -X, -W/2.0+M, 'X'); align(vfront, iR, glass, X, W/2.0-M, 'X')
align(vfront, iB, glass, -Z, B+M, 'Z'); align(vfront, iT, glass, Z, B+H-M, 'Z')
align(vplan, Gl, glass, -Y, -E, 'Y')
t.Commit()

# prueba de flexion
def ext_all():
    xs = []
    for e in (frame, glass):
        bb = e.get_BoundingBox(None); xs.append(bb)
    return [round(min(b.Min.X for b in xs)/MM), round(max(b.Max.X for b in xs)/MM), round(min(b.Min.Y for b in xs)/MM),
            round(max(b.Max.Y for b in xs)/MM), round(min(b.Min.Z for b in xs)/MM), round(max(b.Max.Z for b in xs)/MM)]
res['base'] = ext_all()
t = Transaction(fd, 'flex'); t.Start()
fm.Set(pW, 1500*MM); fm.Set(pH, 2100*MM); fm.Set(pB, 50*MM); fm.Set(pM, 40*MM); fm.Set(pF, 45*MM)
fd.Regenerate()
res['flex'] = ext_all()
t.RollBack()
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(OUT, so)
fd.Close(False)
res['saved'] = os.path.exists(OUT)
res['status'] = 'completed_unverified'
__output__ = res
