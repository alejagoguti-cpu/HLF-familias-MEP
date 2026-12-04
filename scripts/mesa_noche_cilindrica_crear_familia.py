# -*- coding: utf-8 -*-
# Mesa de noche cilindrica como en obra: cuerpo cuero taupe + tapa redonda oscura empotrada. Sin lampara.
from Autodesk.Revit.DB import *
import os, math
app = __revit__.Application
doc = __revit__.ActiveUIDocument.Document
F = 304.8; MM = 1/F
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
WDIR = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\mesanoche_v4'
OUT = os.path.join(WDIR, 'HLF-MOB MES-01 Mesa Noche Cilindrica Suite.rfa')
R, H = 225, 600
res = {}
if not os.path.isdir(WDIR): os.makedirs(WDIR)
class LO(IFamilyLoadOptions):
    def OnFamilyFound(self, a, b):
        b.Value = True; return True
    def OnSharedFamilyFound(self, a, b, c, d):
        c.Value = FamilySource.Family; d.Value = True; return True
for _d in list(app.Documents):
    if _d.IsFamilyDocument and not _d.PathName:
        try: _d.Close(False)
        except Exception: pass
fd = app.NewFamilyDocument(TPL); fc = fd.FamilyCreate
t = Transaction(fd, 'mesa'); t.Start()
try:
    fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_Furniture)
    if fd.FamilyManager.CurrentType is None: fd.FamilyManager.NewType('Cilindrica 450')
    def M(n, rgb):
        m = fd.GetElement(Material.Create(fd, n)); m.Color = Color(*rgb); return m.Id
    mC = M('HLF-MESA NOCHE CUERO TAUPE', (130, 110, 95)); mT = M('HLF-MESA NOCHE TAPA OSCURA', (62, 54, 48))
    # perfil de revolucion en el plano XZ (y=0), eje Z
    P = lambda x, z: XYZ(x*MM, 0, z*MM)
    pts = [(0, 0), (195, 0), (R, 40), (R, H-6), (R-6, H), (R-18, H), (R-18, H-14), (0, H-14)]
    prof = CurveArray()
    for i in range(len(pts)):
        a = pts[i]; b = pts[(i+1) % len(pts)]
        prof.Append(Line.CreateBound(P(*a), P(*b)))
    caa = CurveArrArray(); caa.Append(prof)
    sp = SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisY, XYZ.Zero))
    axis = Line.CreateBound(XYZ.Zero, XYZ(0, 0, 1))
    rv = fc.NewRevolution(True, caa, sp, axis, 0, 2*math.pi)
    rv.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mC)
    # tapa empotrada
    c = CurveArray(); r = R-22
    c.Append(Arc.Create(XYZ(r*MM, 0, (H-14)*MM), XYZ(-r*MM, 0, (H-14)*MM), XYZ(0, r*MM, (H-14)*MM)))
    c.Append(Arc.Create(XYZ(-r*MM, 0, (H-14)*MM), XYZ(r*MM, 0, (H-14)*MM), XYZ(0, -r*MM, (H-14)*MM)))
    ca2 = CurveArrArray(); ca2.Append(c)
    tp = fc.NewExtrusion(True, ca2, SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, (H-14)*MM))), 11*MM)
    tp.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mT)
    t.Commit()
except Exception:
    t.RollBack(); fd.Close(False); raise
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(OUT, so)
# centros actuales de todas las mesas (para conservar posicion)
fam = [x for x in FilteredElementCollector(doc).OfClass(Family) if x.Name == 'HLF-MOB MES-01 Mesa Noche Cilindrica Suite'][0]
before = {}
for i in FilteredElementCollector(doc).OfClass(FamilyInstance):
    if i.Symbol.Family.Id == fam.Id:
        b = i.get_BoundingBox(None)
        before[i.Id.Value] = XYZ((b.Min.X+b.Max.X)/2, (b.Min.Y+b.Max.Y)/2, b.Min.Z)
fd.LoadFamily(doc, LO()); fd.Close(False)
fam = [x for x in FilteredElementCollector(doc).OfClass(Family) if x.Name == 'HLF-MOB MES-01 Mesa Noche Cilindrica Suite'][0]
t = Transaction(doc, 'HLF mesas de noche: conservar centro'); t.Start()
moved = 0
for iid, c0 in before.items():
    i = doc.GetElement(ElementId(iid))
    if i is None: continue
    doc.Regenerate()
    b = i.get_BoundingBox(None)
    c1 = XYZ((b.Min.X+b.Max.X)/2, (b.Min.Y+b.Max.Y)/2, b.Min.Z)
    d = c0 - c1
    if d.GetLength() > 1*MM:
        ElementTransformUtils.MoveElement(doc, i.Id, d); moved += 1
t.Commit()
res['instancias'] = len(before); res['movidas'] = moved
i = doc.GetElement(ElementId(530027)); b = i.get_BoundingBox(None)
res['mesa_215'] = [round(b.Min.X*F), round(b.Max.X*F), round(b.Min.Y*F), round(b.Max.Y*F), round(b.Min.Z*F), round(b.Max.Z*F)]
doc.Save(SaveOptions())
res['status'] = 'completed_unverified'
__output__ = res
