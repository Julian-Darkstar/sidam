from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
root=Path(__file__).resolve().parents[2]
plt.rcParams.update({'font.size':11,'axes.titlesize':12,'axes.labelsize':10,'legend.fontsize':8})
cases=[('+X','orientaciones_01.csv',4,8),('−X','orientacion_continua_01.csv',167.36,183.94),('+Y','orientaciones_02.csv',6,14),('−Y','orientaciones_01.csv',24,30),('+Z','orientaciones_02.csv',18,24),('−Z','orientaciones_01.csv',14,18)]
fig,axes=plt.subplots(2,3,figsize=(10,6.6),sharey=True)
for ax,(label,name,a,b) in zip(axes.flat,cases):
 with (root/'evidencias'/name).open() as f:rows=list(csv.DictReader(f))
 t0=float(rows[0]['t_ms'])
 selected=[r for r in rows if a <= (float(r['t_ms'])-t0)/1000 <= b]
 t=[(float(r['t_ms'])-t0)/1000-a for r in selected]
 for axis,col in zip('xyz',['#c53b3b','#28864a','#296ac1']):
  ax.plot(t,[float(r[f'a{axis}_g']) for r in selected],lw=.8,label=axis.upper(),color=col)
 ax.set(title=f'Posición {label}',xlabel='Tiempo del tramo (s)',ylim=(-1.25,1.25));ax.set_ylabel('Aceleración (g)');ax.grid(alpha=.25);ax.legend(loc='lower right',ncol=3)
fig.tight_layout();fig.savefig(root/'informe/rubrica/seis_orientaciones.png',dpi=180);plt.close(fig)
fig,ax=plt.subplots(figsize=(11,4.8));ax.set(xlim=(0,11),ylim=(0,4.8));ax.axis('off')
boxes=[(.2,3.2,'1. Iniciar I2C\ny verificar identidad'),(4.1,3.2,'2. Configurar sensor\ny leer de vuelta'),(8,3.2,'3. Consultar DATA_RDY\ny leer 14 bytes'),(8,.7,'4. Convertir seis ejes\ny aplicar EMA'),(4.1,.7,'5. Emitir CSV\ny mostrar gráficas'),(.2,.7,'6. Esperar próximo ciclo\n(tarea de 20 ms)')]
for x,y,label in boxes:
 ax.add_patch(FancyBboxPatch((x,y),2.8,1,boxstyle='round,pad=.12',facecolor='#eef4fa',edgecolor='#32689a',lw=1.5));ax.text(x+1.4,y+.5,label,ha='center',va='center',fontsize=11)
for a,b in [((3.1,3.7),(4,3.7)),((7,3.7),(7.9,3.7)),((9.4,3.1),(9.4,1.8)),((7.9,1.2),(7,1.2)),((4,1.2),(3.1,1.2))]:ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=16,color='#32689a',lw=1.6))
ax.plot([1.6,1.6,10.95,10.95,9.4],[.57,.2,.2,4.55,4.55],color='#7d8a9a',ls='--',lw=1.2)
ax.add_patch(FancyArrowPatch((9.4,4.55),(9.4,4.32),arrowstyle='->',mutation_scale=13,color='#7d8a9a',lw=1.2))
ax.text(5.5,2.5,'Sin dato nuevo: no publicar muestra repetida.\nError de lectura: omitir muestra y reiniciar EMA.\nError de inicialización: informar y detener adquisición.',ha='center',va='center',fontsize=10,color='#36475a',bbox={'facecolor':'white','edgecolor':'none','pad':6})
fig.tight_layout();fig.savefig(root/'informe/rubrica/flujo_adquisicion.png',dpi=180);plt.close(fig)
print('Figuras generadas desde CSV y flujo del código existente.')
