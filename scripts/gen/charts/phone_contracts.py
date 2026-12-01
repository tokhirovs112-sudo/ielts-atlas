import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"Liberation Sans","font.size":11,"axes.edgecolor":"#333","axes.linewidth":0.8,"savefig.dpi":200})
OUT="/home/claude/work/ielts-atlas/images/task1/"
INK="#1f1f1f"
months=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sept"]
series=[("Domo",  [15,16,17,15.5,20,20,25,24,23], dict(ls="-",  lw=2.4, marker="o")),
        ("Lex",   [13,10,13,13,14.5,13,15.5,15.5,19], dict(ls=(0,(1,1.6)), lw=2.4, marker="s")),
        ("Sim TX",[9,8,9.5,11,11,14.5,10,9,8], dict(ls=(0,(6,3)), lw=2.2, marker="^")),
        ("Alpha", [5,5,6,7,6,5,10,13,25], dict(ls=(0,(7,2.5,1.5,2.5)), lw=2.2, marker="D"))]
fig,ax=plt.subplots(figsize=(8.6,5.4)); fig.subplots_adjust(left=0.1,right=0.97,top=0.88,bottom=0.2)
for name,vals,st in series:
    ax.plot(months,vals,color="#1a1a1a",label=name,markersize=5.5,markerfacecolor="white",markeredgewidth=1.4,**st)
ax.set_ylim(0,30); ax.set_yticks(range(0,31,5)); ax.set_ylabel("Euros (€)",fontsize=11.5,fontweight="bold")
ax.yaxis.grid(True,color="#d9d9d9",lw=0.8); ax.set_axisbelow(True)
for s in ("top","right"): ax.spines[s].set_visible(False)
ax.tick_params(axis="x",labelsize=11)
for t in ax.get_xticklabels(): t.set_fontweight("bold")
ax.set_xlim(-0.3,8.3)
ax.set_title("Average monthly contract cost of four mobile phones, Jan–Sept 2002",fontsize=13.5,fontweight="bold",pad=12,color=INK)
ax.legend(loc="upper center",bbox_to_anchor=(0.5,-0.1),ncol=4,frameon=False,fontsize=11.5,handlelength=3.4)
fig.savefig(OUT+"phone-contract-costs.png",facecolor="white"); plt.close(fig)
print("ok")
