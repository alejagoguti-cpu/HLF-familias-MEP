# -*- coding: utf-8 -*-
from Autodesk.Revit.DB import *
from Autodesk.Revit.DB.Structure import StructuralType
from System.Collections.Generic import List
import math, os
app = __revit__.Application
doc = __revit__.ActiveUIDocument.Document
F = 304.8; MM = 1/F
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
APL = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-APLIQUE CABECERO LATON.rfa'
res = {}
class LO(IFamilyLoadOptions):
    def OnFamilyFound(self, a, b):
        b.Value = True; return True
    def OnSharedFamilyFound(self, a, b, c, d):
        c.Value = FamilySource.Family; d.Value = True; return True

# ---------- 1. familia aplique (disco a muro + brazo + pantalla conica)
for _d in list(app.Documents):
    if _d.IsFamilyDocument and not _d.PathName:
        try: _d.Close(False)
        except Exception: pass
fd = app.NewFamilyDocument(TPL); fc = fd.FamilyCreate
t = Transaction(fd, 'aplique'); t.Start()
try:
    fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_LightingFixtures)
    fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_WORK_PLANE_BASED).Set(1)
    fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_ALWAYS_VERTICAL).Set(0)
    if fd.FamilyManager.CurrentType is None: fd.FamilyManager.NewType('Laton cepillado')
    def M(n, rgb):
        m = fd.GetElement(Material.Create(fd, n)); m.Color = Color(*rgb); return m.Id
    mL = M('HLF-LATON CEPILLADO', (196, 160, 88)); mW = M('HLF-LENTE LED BLANCO', (250, 248, 240))
    def cXY(r, z):
        a = CurveArray()
        a.Append(Arc.Create(XYZ(r*MM, 0, z*MM), XYZ(-r*MM, 0, z*MM), XYZ(0, r*MM, z*MM)))
        a.Append(Arc.Create(XYZ(-r*MM, 0, z*MM), XYZ(r*MM, 0, z*MM), XYZ(0, -r*MM, z*MM)))
        return a
    def cXZ(r, y, cz):
        a = CurveArray()
        a.Append(Arc.Create(XYZ(r*MM, y*MM, cz*MM), XYZ(-r*MM, y*MM, cz*MM), XYZ(0, y*MM, (cz+r)*MM)))
        a.Append(Arc.Create(XYZ(-r*MM, y*MM, cz*MM), XYZ(r*MM, y*MM, cz*MM), XYZ(0, y*MM, (cz-r)*MM)))
        return a
    def ext(loop, plane_n, plane_o, depth, mat):
        caa = CurveArrArray(); caa.Append(loop)
        e = fc.NewExtrusion(True, caa, SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(plane_n, plane_o)), depth*MM)
        e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mat); return e
    ext(cXY(52, 0), XYZ.BasisZ, XYZ.Zero, 5, mL)                          # disco a muro Ø104
    # brazo horizontal (hacia afuera, +Z) Ø10
    a = CurveArray()
    a.Append(Arc.Create(XYZ(5*MM, 0, 5*MM), XYZ(-5*MM, 0, 5*MM), XYZ(0, 5*MM, 5*MM)))
    a.Append(Arc.Create(XYZ(-5*MM, 0, 5*MM), XYZ(5*MM, 0, 5*MM), XYZ(0, -5*MM, 5*MM)))
    ext(a, XYZ.BasisZ, XYZ(0, 0, 5*MM), 160, mL)                           # z 5..165
    # varilla vertical hacia abajo (-Y familia) en z=160, de y=+5 a y=-110
    ext(cXZ(5, 5, 160), XYZ(0, -1, 0), XYZ(0, 5*MM, 0), 115, mL)
    # pantalla conica (blend): arriba r=22 en y=-110, abajo r=140 en y=-145
    sp = SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ(0, -1, 0), XYZ(0, -110*MM, 0)))
    bl = fc.NewBlend(True, cXZ(140, -145, 160), cXZ(22, -110, 160), sp)
    bl.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mL)
    ext(cXZ(128, -145, 160), XYZ(0, -1, 0), XYZ(0, -145*MM, 0), 1.5, mW)   # difusor blanco abajo
    t.Commit()
except Exception as ex:
    t.RollBack(); fd.Close(False); raise
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(APL, so); fd.Close(False)

t = Transaction(doc, 'HLF cargar aplique'); t.Start()
doc.LoadFamily(APL, LO()); t.Commit()
sA = [s for s in FilteredElementCollector(doc).OfClass(FamilySymbol) if s.Family.Name == 'HLF-APLIQUE CABECERO LATON'][0]
sM = [s for s in FilteredElementCollector(doc).OfClass(FamilySymbol) if s.Family.Name == 'HLF-MOB MES-01 Mesa Noche Cilindrica Suite'][0]
sV = [s for s in FilteredElementCollector(doc).OfClass(FamilySymbol) if s.Family.Name == 'Triple_Switch_Black_Vertical'][0]
v = [x for x in FilteredElementCollector(doc).OfClass(View3D) if x.Name == 'HLF TMP RAYOS'][0]
ri = ReferenceIntersector(ElementClassFilter(Wall), FindReferenceTarget.Face, v)
lvl = [l for l in FilteredElementCollector(doc).OfClass(Level) if l.Name == 'PISO 2'][0]
t = Transaction(doc, 'HLF 215: apliques de cabecero, mesa 2 sin colgante, interruptor hall'); t.Start()
out = []
# apliques centrados sobre cada par de placas, disco a 3985
for yc in (337531, 339731):
    h = ri.FindNearest(XYZ(-2500*MM, yc*MM, 3985*MM), XYZ(-1, 0, 0)); ref = h.GetReference()
    if not sA.IsActive: sA.Activate()
    i = doc.Create.NewFamilyInstance(ref, ref.GlobalPoint, XYZ(0, 1, 0), sA)
    i.LookupParameter('Comentarios').Set('HLF P2 | 215 | aplique cabecero laton (foto obra)')
    out.append(i)
# mesa de noche 2: Familia2 (masa con colgante) -> MES-01 sin colgante
old = doc.GetElement(ElementId(482343)); tr = old.GetTransform()
if not sM.IsActive: sM.Activate()
m = doc.Create.NewFamilyInstance(XYZ(tr.Origin.X, tr.Origin.Y, 0), sM, lvl, StructuralType.NonStructural)
m.get_Parameter(BuiltInParameter.INSTANCE_ELEVATION_PARAM).Set(tr.Origin.Z - lvl.Elevation)
ang = math.atan2(tr.BasisX.Y, tr.BasisX.X)
if abs(ang) > 1e-6:
    ElementTransformUtils.RotateElement(doc, m.Id, Line.CreateBound(XYZ(tr.Origin.X, tr.Origin.Y, 0), XYZ(tr.Origin.X, tr.Origin.Y, 1)), ang)
doc.Delete(old.Id)
out.append(m)
# interruptor vertical del hall (redes 3978723)
h = ri.FindNearest(XYZ((-1780+400)*MM, 341988*MM, 4072*MM), XYZ(-1, 0, 0)); ref = h.GetReference()
if not sV.IsActive: sV.Activate()
sw = doc.Create.NewFamilyInstance(ref, ref.GlobalPoint, XYZ(0, -1, 0), sV)
sw.LookupParameter('Comentarios').Set('HLF P2 | 215 | Triple_Switch_Black_Vertical | redes 3978723 (repuesto)')
out.append(sw)
doc.Regenerate()
res['placed'] = []
for e in out:
    b = e.get_BoundingBox(None)
    res['placed'].append([int(e.Id.Value), e.Symbol.Family.Name[:30], [round(b.Min.X*F), round(b.Max.X*F), round(b.Min.Y*F), round(b.Max.Y*F), round(b.Min.Z*F), round(b.Max.Z*F)]])
res['commit'] = str(t.Commit())
# imagen
vv = [x for x in FilteredElementCollector(doc).OfClass(View3D) if x.Name == 'HLF 215 - CABECERO TOMAS E INTERRUPTORES'][0]
t = Transaction(doc, 'vista'); t.Start()
vv.UnhideElements(List[ElementId]([x.Id for x in FilteredElementCollector(doc).OfClass(FamilyInstance) if x.Symbol.Family.Name == 'HLF-MOB MES-01 Mesa Noche Cilindrica Suite']))
bb = BoundingBoxXYZ(); bb.Min = XYZ(-3800*MM, 336900*MM, 2990*MM); bb.Max = XYZ(-3000*MM, 340100*MM, 4700*MM); vv.SetSectionBox(bb)
eye = XYZ(1500*MM, 338400*MM, 4100*MM); tgt = XYZ(-3700*MM, 338500*MM, 3700*MM)
fw = (tgt-eye).Normalize(); right = fw.CrossProduct(XYZ.BasisZ).Normalize(); up = right.CrossProduct(fw).Normalize()
vv.SetOrientation(ViewOrientation3D(eye, up, fw))
t.Commit()
o = ImageExportOptions(); o.ExportRange = ExportRange.SetOfViews
ids = List[ElementId](); ids.Add(vv.Id); o.SetViewsAndSheets(ids)
o.FilePath = r'C:\Users\aleja\AppData\Local\Temp\claude\47942d041bcb38e0\173f28f2-fb65-434e-9ecc-39842832fc39\scratchpad\cab215d'
o.ShadowViewsFileType = ImageFileType.PNG; o.HLRandWFViewsFileType = ImageFileType.PNG
o.ZoomType = ZoomFitType.FitToPage; o.PixelSize = 1600; o.ImageResolution = ImageResolution.DPI_150
doc.ExportImage(o)
doc.Save(SaveOptions())
res['status'] = 'completed_unverified'
__output__ = res
