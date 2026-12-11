# 1:1 redraw of the owner's trips chart (his copy had a watermark across the bars). Values measured from his picture.
# Owner: light bars = women, dark bars = men (his picture had no legend, so one is added).
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({"font.family":"DejaVu Sans","savefig.dpi":200})
cats=["Day trip","Sports/entertainment","Visiting Friends","Shopping","Travelling to work"]
women=[24,132,206,283,213]; men=[37,142,197,193,334]
fig,ax=plt.subplots(figsize=(7.7,5.9)); fig.subplots_adjust(left=0.3,right=0.95,top=0.84,bottom=0.15)
y=np.arange(len(cats))[::-1]*1.0
ax.barh(y+0.17,women,0.26,color="#e8e8e8",zorder=2,label="Women")
ax.barh(y-0.17,men,0.26,color="#575757",zorder=2,label="Men")
ax.set_xlim(0,350); ax.set_xticks(range(0,351,50)); ax.set_ylim(-0.6,len(cats)-0.4)
ax.xaxis.grid(True,color="#8a8a8a",lw=1.1,zorder=1); ax.set_axisbelow(True)
for s in ax.spines.values(): s.set_visible(False)
ax.axvline(0,color="#8a8a8a",lw=1.1,zorder=1)
ax.set_yticks(y); ax.set_yticklabels(cats,fontsize=12.5,color="#333"); ax.tick_params(length=0,pad=10)
for t in ax.get_xticklabels(): t.set_fontsize(11.5); t.set_color("#444")
fig.suptitle("The number and the purpose of trips made by men and women\nin a certain European country in 2007.",fontsize=14,fontweight="bold",y=0.97,x=0.5)
h,l=ax.get_legend_handles_labels()
leg=ax.legend(h,l,loc="upper center",bbox_to_anchor=(0.42,-0.08),ncol=2,frameon=False,fontsize=11.5)
for p in leg.get_patches(): p.set_edgecolor("#999")
fig.savefig("/home/claude/ielts-atlas/images/task1/trips-men-women-2007.webp",facecolor="white"); plt.close(fig)
