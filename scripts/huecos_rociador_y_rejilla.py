# -*- coding: utf-8 -*-
# 1) vacio en familia rociador (hueco Ø50 en el cielo, tapado por el escudo Ø78) + corte
# 2) hueco rectangular en el faldon para la rejilla lineal (cuello de la rejilla)
from Autodesk.Revit.DB import *
import math
app = __revit__.Application
doc = __revit__.ActiveUIDocument.Document
F = 304.8; MM = 1/F
SPR = r'C:\Users\aleja\Videos\Hotel\04_MODELADO\01_Revit\_familias\HLF-ROCIADOR COLGANTE ESCUDO.rfa'
res = {}

# --- 1. familia rociador con vacio
fd = app.OpenDocumentFile(SPR)
t = Transaction(fd, 'vacio'); t.Start()
p = fd.OwnerFamily.get_Parameter(BuiltInParameter.FAMILY_ALLOW_CUT_WITH_VOIDS)
if p and not p.IsReadOnly: p.Set(1)
r = 25
ca = CurveArray()
ca.Append(Arc.Create(XYZ(r*MM, 0, -1*MM), XYZ(-r*MM, 0, -1*MM), XYZ(0, r*MM, -1*MM)))
ca.Append(Arc.Create(XYZ(-r*MM, 0, -1*MM), XYZ(r*MM, 0, -1*MM), XYZ(0, -r*MM, -1*MM)))
caa = CurveArrArray(); caa.Append(ca)
sp = SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, -1*MM)))
fd.FamilyCreate.NewExtrusion(False, caa, sp, 41*MM)   # -1 .. +40 mm (atraviesa cielo de 13 mm)
# tubo de bajada dentro del hueco (niple cromado Ø27 hasta 300 mm arriba)
cb = CurveArray()
rr = 13.5
cb.Append(Arc.Create(XYZ(rr*MM, 0, 0), XYZ(-rr*MM, 0, 0), XYZ(0, rr*MM, 0)))
cb.Append(Arc.Create(XYZ(-rr*MM, 0, 0), XYZ(rr*MM, 0, 0), XYZ(0, -rr*MM, 0)))
cbb = CurveArrArray(); cbb.Append(cb)
sp0 = SketchPlane.Create(fd, Plane.CreateByNormalAndOrigin(XYZ.BasisZ, XYZ(0, 0, 0)))
pipe = fd.FamilyCreate.NewExtrusion(True, cbb, sp0, 300*MM)
mc = [m for m in FilteredElementCollector(fd).OfClass(Material) if m.Name == 'HLF-ROCIADOR CUERPO CROMO'][0]
pipe.get_Parameter(BuiltInParameter.MATERIAL_ID_PARAM).Set(mc.Id)
t.Commit()
so = SaveAsOptions(); so.OverwriteExistingFile = True
fd.SaveAs(SPR, so)
class LO(IFamilyLoadOptions):
    def OnFamilyFound(self, a, b):
        b.Value = True; return True
    def OnSharedFamilyFound(self, a, b, c, d):
        c.Value = FamilySource.Family; d.Value = True; return True
fd.LoadFamily(doc, LO())
fd.Close(False)

t = Transaction(doc, 'HLF 215 hueco rociador'); t.Start()
spr = doc.GetElement(ElementId(805603))
ceil = doc.GetElement(ElementId(474220))
try:
    InstanceVoidCutUtils.AddInstanceVoidCut(doc, ceil, spr)
except Exception as ex:
    res['spr_err'] = str(ex)[:150]
doc.Regenerate()
res['spr_cuts'] = [int(i.Value) for i in InstanceVoidCutUtils.GetElementsBeingCut(spr)]

# --- 2. hueco en el faldon para la rejilla (tamano del cuello)
g = doc.GetElement(ElementId(796856))
la = g.LookupParameter('Listed Size A').AsDouble()
lb = g.LookupParameter('Listed Size B').AsDouble()
neck_a = la - 0.052; neck_b = lb - 0.052
bb = g.get_BoundingBox(None)
cx = (bb.Min.X + bb.Max.X)/2; cz = (bb.Min.Z + bb.Max.Z)/2
wall = doc.GetElement(ElementId(582901))
y = wall.Location.Curve.Evaluate(0.5, True).Y
p1 = XYZ(cx - neck_a/2, y, cz - neck_b/2); p2 = XYZ(cx + neck_a/2, y, cz + neck_b/2)
op = doc.Create.NewOpening(wall, p1, p2)
op.LookupParameter('Comentarios') and op.LookupParameter('Comentarios').Set('HLF P2 | 215 | hueco rejilla lineal 796856')
doc.Regenerate()
ob = op.get_BoundingBox(None)
res['hueco_rejilla'] = [int(op.Id.Value), round(neck_a*F), round(neck_b*F),
                        [round(ob.Min.X*F), round(ob.Max.X*F), round(ob.Min.Z*F), round(ob.Max.Z*F)] if ob else None]
res['commit'] = str(t.Commit())

# verificacion de balas
bal = [e for e in FilteredElementCollector(doc).OfCategory(BuiltInCategory.OST_LightingFixtures).WhereElementIsNotElementType()
       if (e.LookupParameter('Comentarios').AsString() or '').startswith('HLF P2 | 215')]
res['balas_cortan'] = [[int(e.Id.Value), [int(i.Value) for i in InstanceVoidCutUtils.GetElementsBeingCut(e)]] for e in bal]
doc.Save(SaveOptions())
res['status'] = 'completed_unverified'
__output__ = res
