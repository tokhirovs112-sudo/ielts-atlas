import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({"font.family":"Liberation Sans","font.size":11,"axes.edgecolor":"#333","axes.linewidth":0.8,"savefig.dpi":200})
OUT="/home/claude/work/ielts-atlas/images/task1/"
rows=[("France",30,70),("Italy",20,60),("Czech Republic",20,63),("Germany",20,62),("Finland",25,50),("Switzerland",40,70),("The US",45,120)]
fig,ax=plt.subplots(figsize=(8.6,5.6)); fig.subplots_adjust(left=0.19,right=0.97,top=0.9,bottom=0.17)
y=np.arange(len(rows))[::-1]; h=0.36
ax.barh(y+h/2,[r[1] for r in rows],h,color="#a6a6a6",edgecolor="#1a1a1a",linewidth=0.7,label="Other workers")
ax.barh(y-h/2,[r[2] for r in rows],h,color="#2b2b2b",edgecolor="#1a1a1a",linewidth=0.7,label="Doctors")
ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows],fontsize=11.5,fontweight="bold")
ax.set_xlim(0,140); ax.set_xticks(range(0,141,20)); ax.set_xlabel("Thousands of US dollars",fontsize=11)
ax.xaxis.grid(True,color="#d9d9d9",lw=0.8); ax.set_axisbelow(True)
for s in ("top","right"): ax.spines[s].set_visible(False)
ax.set_title("Annual pay for doctors and other workers in seven countries, 2004",fontsize=13.5,fontweight="bold",pad=12,color="#1f1f1f")
ax.legend(loc="upper center",bbox_to_anchor=(0.42,-0.11),ncol=2,frameon=False,fontsize=11.5)
fig.savefig(OUT+"doctors-pay-2004.png",facecolor="white"); plt.close(fig); print("ok")
