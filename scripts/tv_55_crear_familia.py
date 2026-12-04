# -*- coding: utf-8 -*-
# HLF-TV LED 55 PARED: TV delgado como en obra, soporte 35 mm (no choca con la toma de datos)
from Autodesk.Revit.DB import *
from Autodesk.Revit.DB.Visual import *
import os
app = __revit__.Application
doc = __revit__.ActiveUIDocument.Document
F = 304.8; MM = 1/F
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
OUT = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-TV LED 55 PARED.rfa'
res = {}
class LO(IFamilyLoadOptions):
    def OnFamilyFound(self, a, b):
        b.Value = True; return True
    def OnSharedFamilyFound(self, a, b, c, d):
        c.Value = FamilySource.Family; d.Value = True; return True
for _d in list(app.Documents):
    if _d.IsFamilyDocument and not _d.PathName:
        try: _d.Close(False)
        except Exception: pass
def rect(x0, y0, x1, y1, z):
    a = CurveArray(); pts = [XYZ(x0*MM, y0*MM, z*MM), XYZ(x1*MM, y0*MM, z*MM), XYZ(x1*MM, y1*MM, z*MM), XYZ(x0*MM, y1*MM, z*MM)]
    for i in range(4): a.Append(Line.CreateBound(pts[i], pts[(i+1) % 4]))
    return a
fd = app.NewFamilyDocument(TPL); fc = fd.FamilyCreate
t = Transaction(fd, 'tv'); t.Start()
try:
    fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_ElectricalEquipment)
    fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_WORK_PLANE_BASED).Set(1)
    fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_ALWAYS_VERTICAL).Set(0)
    if fd.FamilyManager.CurrentType is None: fd.FamilyManager.NewType('55 pulgadas')
    def M(n, rgb):
        m = fd.GetElement(Material.Create(fd, n)); m.Color = Color(*rgb); return m.Id
    mF = M('HLF-TV MARCO NEGRO MATE', (28, 28, 30)); mS = M('HLF-TV PANTALLA NEGRA BRILLANTE', (12, 14, 18)); mA = M('HLF-TV SOPORTE ACERO NEGRO', (40, 40, 42))
    def ext(loop, z0, z1, mat):
        caa = CurveArrArray(); caa.Append(loop)
        e = fc.NewExtrusion(True, caa, SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, z0*MM))), (z1-z0)*MM)
        e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mat); return e
    W, H = 1232, 712
    ext(rect(-200, -200, 200, 200, 0), 0, 35, mA)                     # soporte de pared
    ext(rect(-300, -250, 300, 250, 35), 35, 60, mF)                   # caja trasera
    ext(rect(-W/2.0, -H/2.0, W/2.0, H/2.0, 60), 60, 82, mF)           # cuerpo / marco
    ext(rect(-W/2.0+8, -H/2.0+14, W/2.0-8, H/2.0-8, 82), 82, 83, mS)  # pantalla (borde inferior mas ancho)
    t.Commit()
except Exception:
    t.RollBack(); fd.Close(False); raise
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(OUT, so); fd.Close(False)
t = Transaction(doc, 'HLF cargar TV 55'); t.Start()
doc.LoadFamily(OUT, LO()); t.Commit()
sym = [s for s in FilteredElementCollector(doc).OfClass(FamilySymbol) if s.Family.Name == 'HLF-TV LED 55 PARED'][0]
old = doc.GetElement(ElementId(560623)); ob = old.get_BoundingBox(None)
cy = (ob.Min.Y+ob.Max.Y)/2; cz = (ob.Min.Z+ob.Max.Z)/2
v = [x for x in FilteredElementCollector(doc).OfClass(View3D) if x.Name == 'HLF TMP RAYOS'][0]
ri = ReferenceIntersector(ElementIdSetFilter(List[ElementId]([ElementId(559545)])) if False else ElementClassFilter(Wall), FindReferenceTarget.Face, v)
t = Transaction(doc, 'HLF 215 TV 55 en pared (foto obra)'); t.Start()
h = ri.FindNearest(XYZ(-1500*MM, cy, cz), XYZ.BasisX)
ref = h.GetReference()
if not sym.IsActive: sym.Activate()
i = doc.Create.NewFamilyInstance(ref, ref.GlobalPoint, XYZ(0, -1, 0), sym)
i.LookupParameter('Comentarios').Set('HLF P2 | 215 | TV 55 en pared, soporte 35 mm (foto obra)')
doc.Regenerate()
b = i.get_BoundingBox(None)
ElementTransformUtils.MoveElement(doc, i.Id, XYZ(0, cy-(b.Min.Y+b.Max.Y)/2, cz-(b.Min.Z+b.Max.Z)/2))
doc.Delete(old.Id)
res['commit'] = str(t.Commit())
b = i.get_BoundingBox(None)
res['tv'] = [int(i.Id.Value), doc.GetElement(ref.ElementId).Name, [round(b.Min.X*F), round(b.Max.X*F), round(b.Min.Y*F), round(b.Max.Y*F), round(b.Min.Z*F), round(b.Max.Z*F)]]
# apariencias
mats = dict((m.Name, m) for m in FilteredElementCollector(doc).OfClass(Material))
base = [a for a in FilteredElementCollector(doc).OfClass(AppearanceAssetElement) if a.Name == 'HLF-ROCIADOR ESCUDO BLANCO APARIENCIA'][0]
SPEC = {'HLF-TV MARCO NEGRO MATE': ((28, 28, 30), 0.3), 'HLF-TV PANTALLA NEGRA BRILLANTE': ((12, 14, 18), 0.95), 'HLF-TV SOPORTE ACERO NEGRO': ((40, 40, 42), 0.4)}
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
