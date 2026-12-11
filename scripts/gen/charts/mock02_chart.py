import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"Liberation Sans","font.size":11,"savefig.dpi":160})
OUT="/home/claude/work/ielts-atlas/images/mock/mock-02-task1-chart.webp"
m=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep"]
S=[("Domo",[15,16,17,15.5,20,20,25,24,23],"#1f55c4"),("Lex",[13,10,13,13,14.5,13,15.5,15.5,19],"#ef5a14"),
   ("Sim TX",[9,8,9.5,11,11,14.5,10,9,8],"#8a8a8a"),("Alpha",[5,5,6,7,6,5,10,13,25],"#f2c200")]
fig,ax=plt.subplots(figsize=(8,3.85)); fig.subplots_adjust(left=0.1,right=0.83,top=0.95,bottom=0.12)
for n,v,c in S: ax.plot(m,v,color=c,lw=1.8,marker="o",markersize=5,label=n)
ax.set_ylim(0,30); ax.set_yticks(range(0,31,5)); ax.set_ylabel("Cost (euro)",fontsize=11.5)
ax.yaxis.grid(True,color="#bbb",lw=0.7,ls=":"); ax.set_axisbelow(True)
for s in ("top","right"): ax.spines[s].set_visible(False)
ax.legend(loc="center left",bbox_to_anchor=(1.01,0.6),frameon=False,fontsize=11)
fig.savefig(OUT,facecolor="white"); plt.close(fig); print("ok")
