"""Cuadro interno rev2 (30-nov-2026): totales fijados por Andrés. Deck 2.850.000, baranda 880.000.
Materiales iguales a presu9; mano de obra y adicional ajustados en proporción para cerrar los totales."""
import json
P=json.load(open('presu9.json'));r=lambda v:int(round(v/1000.0))*1000
b=P['base'];o=P['op1']
k=(2850000-b['materiales'])/(b['mo']+b['adicional'])
b['mo']=r(b['mo']*k);b['adicional']=2850000-b['materiales']-b['mo'];b['total']=2850000
o['mo']=880000-o['materiales'];o['total']=880000;o['total_deck']=b['total']+o['total']
b['mo_pct']=round(100*b['mo']/b['materiales']);o['mo_pct']=round(100*o['mo']/o['materiales'])
P['portal']={'deck':{'Madera estructural':1127000,'Madera del deck':1094000,'Tornillería galvanizada':432000,'Pintura de protección y varios':197000},'total_deck':2850000,'baranda':880000,'total_baranda':3730000}
json.dump(P,open('presu10.json','w'),ensure_ascii=False,indent=1)
print(b['materiales'],b['mo'],b['mo_pct'],b['adicional'],b['total'],'|',o['materiales'],o['mo'],o['mo_pct'],o['total'],o['total_deck'])
