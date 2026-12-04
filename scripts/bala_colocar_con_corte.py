# -*- coding: utf-8 -*-
from Autodesk.Revit.DB import *
from Autodesk.Revit.DB.Structure import StructuralType
from Autodesk.Revit.DB.Visual import *
from System.Collections.Generic import List
import clr
doc = __revit__.ActiveUIDocument.Document
F = 304.8; MM = 1/F
FAM = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-BALA LED EMPOTRADA.rfa'
res = {}
class LO(IFamilyLoadOptions):
    def OnFamilyFound(self, a, b):
        b.Value = True; return True
    def OnSharedFamilyFound(self, a, b, c, d):
        c.Value = FamilySource.Family; d.Value = True; return True
t = Transaction(doc, 'HLF cargar bala'); t.Start()
fr = clr.Reference[Family]()
doc.LoadFamily(FAM, LO(), fr)
t.Commit()
fam = [f for f in FilteredElementCollector(doc).OfClass(Family) if f.Name == 'HLF-BALA LED EMPOTRADA'][0]
sym = doc.GetElement(list(fam.GetFamilySymbolIds())[0])

# apariencias
SPECS = {'HLF-BALA ARO BLANCO': ((245, 245, 243), 0.4),
         'HLF-BALA REFLECTOR GRIS': ((150, 150, 152), 0.85),
         'HLF-BALA REFLECTOR OSCURO': ((90, 90, 92), 0.8),
         'HLF-BALA LAMPARA': ((240, 236, 225), 0.3)}
mats = dict((m.Name, m) for m in FilteredElementCollector(doc).OfClass(Material))
base = [a for a in FilteredElementCollector(doc).OfClass(AppearanceAssetElement) if a.Name == 'HLF-ROCIADOR ESCUDO BLANCO APARIENCIA'][0]
t = Transaction(doc, 'HLF apariencia bala'); t.Start()
for name in SPECS:
    m = mats.get(name)
    if m is None: continue
    an = name + ' APARIENCIA'
    ex = [a for a in FilteredElementCollector(doc).OfClass(AppearanceAssetElement) if a.Name == an]
    m.AppearanceAssetId = (ex[0] if ex else base.Duplicate(an)).Id
t.Commit()
t = Transaction(doc, 'HLF color bala'); t.Start()
for name, (rgb, gl) in SPECS.items():
    m = mats.get(name)
    if m is None: continue
    with AppearanceAssetEditScope(doc) as sc:
        ed = sc.Start(m.AppearanceAssetId)
        ed.FindByName('generic_diffuse').SetValueAsColor(Color(*rgb))
        g = ed.FindByName('generic_glossiness')
        if g is not None:
            try: g.Value = gl
            except Exception: pass
        sc.Commit(True)
    m.Color = Color(*rgb)
t.Commit()

# reemplazo
OLD = {805640: 474213, 805642: 474213, 805644: 474213, 805646: 474229, 805648: 474229, 805650: 474220}
lvl = [l for l in FilteredElementCollector(doc).OfClass(Level) if l.Name == 'PISO 2'][0]
made = []; errs = []
t = Transaction(doc, 'HLF 215 balas empotradas'); t.Start()
if not sym.IsActive: sym.Activate()
for oid, cid in OLD.items():
    o = doc.GetElement(ElementId(oid))
    p = o.GetTransform().Origin
    cm = o.LookupParameter('Comentarios').AsString()
    c = doc.GetElement(ElementId(cid))
    zb = c.get_BoundingBox(None).Min.Z
    n = doc.Create.NewFamilyInstance(XYZ(p.X, p.Y, 0), sym, lvl, StructuralType.NonStructural)
    n.get_Parameter(BuiltInParameter.INSTANCE_ELEVATION_PARAM).Set(zb - lvl.Elevation)
    n.LookupParameter('Comentarios').Set(cm.replace('bala D100', 'bala LED empotrada'))
    doc.Delete(o.Id)
    doc.Regenerate()
    try:
        InstanceVoidCutUtils.AddInstanceVoidCut(doc, c, n)
    except Exception as ex:
        errs.append([oid, str(ex)[:100]])
    b = n.get_BoundingBox(None)
    made.append([int(n.Id.Value), round(p.X*F), round(p.Y*F), round(b.Min.Z*F), round(b.Max.Z*F), [int(x.Value) for x in InstanceVoidCutUtils.GetElementsBeingCut(n)]])
res['commit'] = str(t.Commit())
res['made'] = made; res['errs'] = errs

# imagen
v = [x for x in FilteredElementCollector(doc).OfClass(View3D) if x.Name == 'HLF 215 - HALL ROCIADOR Y BALA (FOTO)'][0]
o = ImageExportOptions(); o.ExportRange = ExportRange.SetOfViews
ids = List[ElementId](); ids.Add(v.Id); o.SetViewsAndSheets(ids)
o.FilePath = r'C:\Users\aleja\AppData\Local\Temp\claude\47942d041bcb38e0\173f28f2-fb65-434e-9ecc-39842832fc39\scratchpad\hall215g'
o.ShadowViewsFileType = ImageFileType.PNG; o.HLRandWFViewsFileType = ImageFileType.PNG
o.ZoomType = ZoomFitType.FitToPage; o.PixelSize = 1600; o.ImageResolution = ImageResolution.DPI_150
doc.ExportImage(o)
doc.Save(SaveOptions())
res['status'] = 'completed_unverified'
__output__ = res
