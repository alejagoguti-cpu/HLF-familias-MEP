# -*- coding: utf-8 -*-
from Autodesk.Revit.DB import *
from Autodesk.Revit.DB.Visual import *
from System.Collections.Generic import List
import os
app = __revit__.Application
doc = __revit__.ActiveUIDocument.Document
F = 304.8; MM = 1/F
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
OUT = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-ESPEJO AUMENTO LED BRAZO.rfa'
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
fd = app.NewFamilyDocument(TPL); fc = fd.FamilyCreate
t = Transaction(fd, 'espejo aumento'); t.Start()
try:
    fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_GenericModel)
    fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_WORK_PLANE_BASED).Set(1)
    fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_ALWAYS_VERTICAL).Set(0)
    if fd.FamilyManager.CurrentType is None: fd.FamilyManager.NewType('Aumento LED 230')
    def M(n, rgb):
        ex = [m for m in FilteredElementCollector(fd).OfClass(Material) if m.Name == n]
        if ex: return ex[0].Id
        m = fd.GetElement(Material.Create(fd, n)); m.Color = Color(*rgb); return m.Id
    mC = M('HLF-CROMO BRILLANTE', (210, 212, 216)); mB = M('HLF-ESPEJO AUMENTO CARCASA BLANCA', (242, 242, 240))
    mL = M('HLF-LED AZUL FRIO', (175, 215, 255)); mM = M('Mirror', (190, 200, 205))
    def circ(r, z, cx=0, cy=0):
        a = CurveArray()
        a.Append(Arc.Create(XYZ((cx+r)*MM, cy*MM, z*MM), XYZ((cx-r)*MM, cy*MM, z*MM), XYZ(cx*MM, (cy+r)*MM, z*MM)))
        a.Append(Arc.Create(XYZ((cx-r)*MM, cy*MM, z*MM), XYZ((cx+r)*MM, cy*MM, z*MM), XYZ(cx*MM, (cy-r)*MM, z*MM)))
        return a
    def ext(loops, z0, z1, mat):
        caa = CurveArrArray()
        for l in loops: caa.Append(l)
        e = fc.NewExtrusion(True, caa, SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, z0*MM))), (z1-z0)*MM)
        e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mat); return e
    ext([circ(35, 0)], 0, 12, mC)                       # roseta a muro Ø70
    ext([circ(6, 12)], 12, 150, mC)                     # brazo Ø12 (sale del muro)
    ext([circ(9, 150)], 150, 170, mC)                   # rotula
    ext([circ(6, 170)], 170, 205, mC)                   # brazo corto al cabezal
    ext([circ(118, 205)], 205, 230, mB)                 # carcasa blanca Ø236
    ext([circ(115, 230), circ(98, 230)], 230, 233, mL)  # aro LED
    ext([circ(98, 230)], 230, 232, mM)                  # vidrio de aumento
    t.Commit()
except Exception:
    t.RollBack(); fd.Close(False); raise
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(OUT, so); fd.Close(False)
t = Transaction(doc, 'HLF cargar espejo aumento'); t.Start()
doc.LoadFamily(OUT, LO()); t.Commit()
sym = [s for s in FilteredElementCollector(doc).OfClass(FamilySymbol) if s.Family.Name == 'HLF-ESPEJO AUMENTO LED BRAZO'][0]
v = [x for x in FilteredElementCollector(doc).OfClass(View3D) if x.Name == 'HLF TMP RAYOS'][0]
ri = ReferenceIntersector(ElementClassFilter(Wall), FindReferenceTarget.Face, v)
t = Transaction(doc, 'HLF 215 espejo de aumento LED (foto obra)'); t.Start()
h = ri.FindNearest(XYZ(-2500*MM, 341990*MM, 4450*MM), XYZ.BasisX)
ref = h.GetReference()
if not sym.IsActive: sym.Activate()
i = doc.Create.NewFamilyInstance(ref, ref.GlobalPoint, XYZ(0, -1, 0), sym)
i.LookupParameter('Comentarios').Set('HLF P2 | 215 | espejo aumento LED con brazo (foto obra)')
doc.Regenerate()
b = i.get_BoundingBox(None)
res['espejo'] = [int(i.Id.Value), doc.GetElement(ref.ElementId).Name, [round(b.Min.X*F), round(b.Max.X*F), round(b.Min.Y*F), round(b.Max.Y*F), round(b.Min.Z*F), round(b.Max.Z*F)]]
res['commit'] = str(t.Commit())
# apariencias
mats = dict((m.Name, m) for m in FilteredElementCollector(doc).OfClass(Material))
base = [a for a in FilteredElementCollector(doc).OfClass(AppearanceAssetElement) if a.Name == 'HLF-ROCIADOR ESCUDO BLANCO APARIENCIA'][0]
SPEC = {'HLF-CROMO BRILLANTE': ((210, 212, 216), 0.95), 'HLF-ESPEJO AUMENTO CARCASA BLANCA': ((242, 242, 240), 0.6), 'HLF-LED AZUL FRIO': ((175, 215, 255), 0.7)}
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
# vista del baño
src = doc.GetElement(ElementId(780135))
old = [x for x in FilteredElementCollector(doc).OfClass(View3D) if x.Name == 'HLF 215 - BANO MESON Y ESPEJO AUMENTO']
t = Transaction(doc, 'vista'); t.Start()
for x in old: doc.Delete(x.Id)
vv = doc.GetElement(src.Duplicate(ViewDuplicateOption.Duplicate)); vv.Name = 'HLF 215 - BANO MESON Y ESPEJO AUMENTO'
bb = BoundingBoxXYZ(); bb.Min = XYZ(-3100*MM, 340900*MM, 3000*MM); bb.Max = XYZ(-1900*MM, 342300*MM, 5100*MM); vv.SetSectionBox(bb)
eye = XYZ(-2400*MM, 338000*MM, 4200*MM); tgt = XYZ(-2300*MM, 342200*MM, 4200*MM)
fw = (tgt-eye).Normalize(); right = fw.CrossProduct(XYZ.BasisZ).Normalize(); up = right.CrossProduct(fw).Normalize()
vv.SetOrientation(ViewOrientation3D(eye, up, fw)); vv.CropBoxActive = False
t.Commit()
o = ImageExportOptions(); o.ExportRange = ExportRange.SetOfViews
ids = List[ElementId](); ids.Add(vv.Id); o.SetViewsAndSheets(ids)
o.FilePath = r'C:\Users\aleja\AppData\Local\Temp\claude\47942d041bcb38e0\173f28f2-fb65-434e-9ecc-39842832fc39\scratchpad\bano215'
o.ShadowViewsFileType = ImageFileType.PNG; o.HLRandWFViewsFileType = ImageFileType.PNG
o.ZoomType = ZoomFitType.FitToPage; o.PixelSize = 1600; o.ImageResolution = ImageResolution.DPI_150
doc.ExportImage(o)
doc.Save(SaveOptions())
res['status'] = 'completed_unverified'
__output__ = res
