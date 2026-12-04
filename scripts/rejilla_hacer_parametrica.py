# -*- coding: utf-8 -*-
from Autodesk.Revit.DB import *
import shutil, os
app = __revit__.Application
doc = __revit__.ActiveUIDocument.Document
F = 304.8; MM = 1/F
SRC = [d for d in app.Documents if d.Title.startswith('L-BG_AxB')][0].PathName
DST = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-REJILLA LINEAL PARAMETRICA.rfa'
shutil.copyfile(SRC, DST)
res = {'src': SRC}

fd = app.OpenDocumentFile(DST)
fm = fd.FamilyManager
t = Transaction(fd, 'parametrica'); t.Start()
def getp(n):
    for p in fm.Parameters:
        if p.Definition.Name == n: return p
pL = getp('Largo') or fm.AddParameter('Largo', GroupTypeId.Geometry, SpecTypeId.Length, True)
pA = getp('Alto') or fm.AddParameter('Alto', GroupTypeId.Geometry, SpecTypeId.Length, True)
for ft in fm.Types:
    fm.CurrentType = ft
    fm.Set(pL, 854*MM)
    fm.Set(pA, 144*MM)
fm.SetFormula(getp('Listed Size A'), "Largo - 0.135'")
fm.SetFormula(getp('Listed Size B'), "Alto - 0.135'")
t.Commit()
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(DST, so)
fd.Close(False)

class LO(IFamilyLoadOptions):
    def OnFamilyFound(self, a, b):
        b.Value = True; return True
    def OnSharedFamilyFound(self, a, b, c, d):
        c.Value = FamilySource.Family; d.Value = True; return True

t = Transaction(doc, 'HLF rejilla parametrica'); t.Start()
fam = clr_out = None
import clr
fref = clr.Reference[Family]()
doc.LoadFamily(DST, LO(), fref)
fam = fref.Value
inst = doc.GetElement(ElementId(796856))
old_sym = inst.Symbol.Name
sym = [doc.GetElement(i) for i in fam.GetFamilySymbolIds() if doc.GetElement(i).Name == old_sym][0]
if not sym.IsActive: sym.Activate()
inst.ChangeTypeId(sym.Id)
doc.Regenerate()
inst = doc.GetElement(ElementId(796856))
inst.LookupParameter('Largo').Set(854*MM)
inst.LookupParameter('Alto').Set(144*MM)
doc.Regenerate()
res['commit'] = str(t.Commit())
inst = doc.GetElement(ElementId(796856))
sol = []
opt = Options(); opt.DetailLevel = ViewDetailLevel.Fine
def walk(g):
    for ob in g:
        if isinstance(ob, Solid) and ob.Volume > 0:
            b = ob.GetBoundingBox(); tt = b.Transform; a = tt.OfPoint(b.Min); c = tt.OfPoint(b.Max)
            sol.append([min(a.X,c.X), max(a.X,c.X), min(a.Y,c.Y), max(a.Y,c.Y), min(a.Z,c.Z), max(a.Z,c.Z)])
        elif isinstance(ob, GeometryInstance): walk(ob.GetInstanceGeometry())
walk(inst.get_Geometry(opt))
res['family'] = inst.Symbol.Family.Name
res['geom_min'] = [round(min(s[i] for s in sol)*F) for i in (0, 2, 4)]
res['geom_max'] = [round(max(s[i] for s in sol)*F) for i in (1, 3, 5)]
res['nsol'] = len(sol)
res['status'] = 'completed_unverified'
__output__ = res
