# -*- coding: utf-8 -*-
from Autodesk.Revit.DB import *
from Autodesk.Revit.DB.Visual import *
from System.Collections.Generic import List
import os
app = __revit__.Application
doc = __revit__.ActiveUIDocument.Document
F = 304.8; MM = 1/F
TPL = r'C:\ProgramData\Autodesk\RVT 2026\Family Templates\English\Metric Generic Model.rft'
LAMP = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-LAMPARA LECTURA LED LATON.rfa'
res = {}
class LO(IFamilyLoadOptions):
    def OnFamilyFound(self, a, b):
        b.Value = True; return True
    def OnSharedFamilyFound(self, a, b, c, d):
        c.Value = FamilySource.Family; d.Value = True; return True

# ---------- 1. familia lampara de lectura
for _d in list(app.Documents):
    if _d.IsFamilyDocument and not _d.PathName:
        try: _d.Close(False)
        except Exception: pass
fd = app.NewFamilyDocument(TPL)
fc = fd.FamilyCreate
t = Transaction(fd, 'lectura'); t.Start()
fd.OwnerFamily.FamilyCategory = fd.Settings.Categories.get_Item(BuiltInCategory.OST_LightingFixtures)
fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_WORK_PLANE_BASED).Set(1)
fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_ALWAYS_VERTICAL).Set(0)
if fd.FamilyManager.CurrentType is None: fd.FamilyManager.NewType('Laton cepillado')
def M(n, rgb):
    m = fd.GetElement(Material.Create(fd, n)); m.Color = Color(*rgb); return m.Id
mL = M('HLF-LATON CEPILLADO', (196, 160, 88)); mW = M('HLF-LENTE LED BLANCO', (250, 248, 240))
def circleXY(cx, cy, r, z):
    a = CurveArray()
    a.Append(Arc.Create(XYZ((cx+r)*MM, cy*MM, z*MM), XYZ((cx-r)*MM, cy*MM, z*MM), XYZ(cx*MM, (cy+r)*MM, z*MM)))
    a.Append(Arc.Create(XYZ((cx-r)*MM, cy*MM, z*MM), XYZ((cx+r)*MM, cy*MM, z*MM), XYZ(cx*MM, (cy-r)*MM, z*MM)))
    return a
def circleXZ(cx, cz, r, y):
    a = CurveArray()
    a.Append(Arc.Create(XYZ((cx+r)*MM, y*MM, cz*MM), XYZ((cx-r)*MM, y*MM, cz*MM), XYZ(cx*MM, y*MM, (cz+r)*MM)))
    a.Append(Arc.Create(XYZ((cx-r)*MM, y*MM, cz*MM), XYZ((cx+r)*MM, y*MM, cz*MM), XYZ(cx*MM, y*MM, (cz-r)*MM)))
    return a
def extZ(loop, z0, z1, mat):
    caa = CurveArrArray(); caa.Append(loop)
    e = fc.NewExtrusion(True, caa, SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, z0*MM))), (z1-z0)*MM)
    e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mat); return e
def extNegY(loop, y0, depth, mat):
    caa = CurveArrArray(); caa.Append(loop)
    e = fc.NewExtrusion(True, caa, SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ(0, -1, 0), XYZ(0, y0*MM, 0))), depth*MM)
    e.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mat); return e
extZ(circleXY(0, 0, 32, 0), 0, 4, mL)            # disco a muro Ø64
extZ(circleXY(0, 0, 6, 4), 4, 22, mL)             # rotula
extNegY(circleXZ(0, 22, 8, 8), 8, 104, mL)       # brazo Ø16 hacia "abajo" (-Y familia), del y=+8 al y=-96
extNegY(circleXZ(0, 22, 6, -96), -96, 1.5, mW)   # lente LED en la punta
t.Commit()
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(LAMP, so); fd.Close(False)

t = Transaction(doc, 'HLF cargar lampara lectura'); t.Start()
doc.LoadFamily(LAMP, LO())
doc.LoadFamily(r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-TOMA DATOS TV GRIS.rfa', LO())
t.Commit()
sL = [s for s in FilteredElementCollector(doc).OfClass(FamilySymbol) if s.Family.Name == 'HLF-LAMPARA LECTURA LED LATON'][0]
sD = [s for s in FilteredElementCollector(doc).OfClass(FamilySymbol) if s.Family.Name == 'HLF-TOMA DATOS TV GRIS'][0]

# ---------- 2. colocar en el cabecero (cara en x≈-3680, normal +X)
v = [x for x in FilteredElementCollector(doc).OfClass(View3D) if x.Name == 'HLF TMP RAYOS'][0]
ri = ReferenceIntersector(ElementClassFilter(Wall), FindReferenceTarget.Face, v)
def place(sym, y, z, refdir, note):
    h = ri.FindNearest(XYZ(-2500*MM, y*MM, z*MM), XYZ(-1, 0, 0))
    ref = h.GetReference(); q = ref.GlobalPoint
    if not sym.IsActive: sym.Activate()
    i = doc.Create.NewFamilyInstance(ref, q, refdir, sym)
    i.LookupParameter('Comentarios').Set('HLF P2 | 215 | ' + note)
    return i
t = Transaction(doc, 'HLF 215 cabecero: lectura + datos'); t.Start()
doc.Delete(ElementId(819745))   # toma doble baja (redes) -> en obra es la toma de datos
made = []
for g, (ysw, ycen) in enumerate(((337379, 337531), (339579, 339731))):
    l = place(sL, ysw - 15, 4100, XYZ(0, 1, 0), 'lampara lectura LED laton cabecero %d (foto obra)' % (g+1))
    d = place(sD, ycen, 3410, XYZ(0, 1, 0), 'toma datos cabecero %d (foto obra)' % (g+1))
    made += [l, d]
doc.Regenerate()
res['placed'] = []
for i in made:
    b = i.get_BoundingBox(None)
    res['placed'].append([int(i.Id.Value), i.Symbol.Family.Name[:30], [round(b.Min.X*F), round(b.Max.X*F), round(b.Min.Y*F), round(b.Max.Y*F), round(b.Min.Z*F), round(b.Max.Z*F)]])
res['commit'] = str(t.Commit())

# ---------- 3. placas a gris grafito (como en obra)
mats = dict((m.Name, m) for m in FilteredElementCollector(doc).OfClass(Material))
base = [a for a in FilteredElementCollector(doc).OfClass(AppearanceAssetElement) if a.Name == 'HLF-ROCIADOR ESCUDO BLANCO APARIENCIA'][0]
GREY = {'Switch - Matte Black': ((92, 92, 95), 0.35), 'Switch - Matte Black Frame': ((80, 80, 83), 0.35),
        'Negro mate - tomacorriente': ((92, 92, 95), 0.35), 'HLF-PLACA GRIS GRAFITO': ((92, 92, 95), 0.35),
        'HLF-LATON CEPILLADO': ((196, 160, 88), 0.7), 'HLF-LENTE LED BLANCO': ((250, 248, 240), 0.5)}
t = Transaction(doc, 'HLF placas gris grafito: apariencia'); t.Start()
for n in GREY:
    m = mats.get(n)
    if m is None: continue
    an = 'HLF ' + n + ' APARIENCIA'
    ex = [a for a in FilteredElementCollector(doc).OfClass(AppearanceAssetElement) if a.Name == an]
    m.AppearanceAssetId = (ex[0] if ex else base.Duplicate(an)).Id
t.Commit()
t = Transaction(doc, 'HLF placas gris grafito: color'); t.Start()
done = []
for n, (rgb, gl) in GREY.items():
    m = mats.get(n)
    if m is None: continue
    with AppearanceAssetEditScope(doc) as sc:
        ed = sc.Start(m.AppearanceAssetId); ed.FindByName('generic_diffuse').SetValueAsColor(Color(*rgb))
        gg = ed.FindByName('generic_glossiness')
        if gg is not None:
            try: gg.Value = gl
            except Exception: pass
        sc.Commit(True)
    m.Color = Color(*rgb); done.append(n)
t.Commit()
res['gris'] = done

# ---------- 4. imagen de revision
vv = [x for x in FilteredElementCollector(doc).OfClass(View3D) if x.Name == 'HLF 215 - CABECERO TOMAS E INTERRUPTORES'][0]
t = Transaction(doc, 'vista'); t.Start()
bb = BoundingBoxXYZ(); bb.Min = XYZ(-3800*MM, 337100*MM, 3250*MM); bb.Max = XYZ(-3000*MM, 337900*MM, 4400*MM); vv.SetSectionBox(bb)
eye = XYZ(0*MM, 337300*MM, 3900*MM); tgt = XYZ(-3700*MM, 337500*MM, 3800*MM)
fw = (tgt-eye).Normalize(); right = fw.CrossProduct(XYZ.BasisZ).Normalize(); up = right.CrossProduct(fw).Normalize()
vv.SetOrientation(ViewOrientation3D(eye, up, fw))
t.Commit()
o = ImageExportOptions(); o.ExportRange = ExportRange.SetOfViews
ids = List[ElementId](); ids.Add(vv.Id); o.SetViewsAndSheets(ids)
o.FilePath = r'C:\Users\aleja\AppData\Local\Temp\claude\47942d041bcb38e0\173f28f2-fb65-434e-9ecc-39842832fc39\scratchpad\cab215'
o.ShadowViewsFileType = ImageFileType.PNG; o.HLRandWFViewsFileType = ImageFileType.PNG
o.ZoomType = ZoomFitType.FitToPage; o.PixelSize = 1400; o.ImageResolution = ImageResolution.DPI_150
doc.ExportImage(o)
doc.Save(SaveOptions())
res['status'] = 'completed_unverified'
__output__ = res
