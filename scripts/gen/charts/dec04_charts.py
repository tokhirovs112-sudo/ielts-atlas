import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({"font.family":"Liberation Sans","font.size":11,"axes.edgecolor":"#333","axes.linewidth":0.8,"savefig.dpi":200})
OUT="/home/claude/work/ielts-atlas/images/task1/"; INK="#1f1f1f"; GRID="#d9d9d9"
def clean(ax):
    for s in ("top","right"): ax.spines[s].set_visible(False)
    ax.set_axisbelow(True)
def title(ax,t): ax.set_title(t,fontsize=13,fontweight="bold",pad=10,color=INK)

# 1. Trains: two graphs
yrs=[str(y) for y in range(2000,2010)]
pas=[36.3,41,42.3,36.7,42,47.5,42.3,42,40,42.3]
ont=[92,93.5,95,95.5,96,94.7,92,93,97,97]
fig,(a,b)=plt.subplots(2,1,figsize=(8.4,8.8)); fig.subplots_adjust(left=0.1,right=0.97,top=0.95,bottom=0.1,hspace=0.42)
a.plot(yrs,pas,color="#1a1a1a",lw=2.4,marker="o",ms=5.5,mfc="white",mew=1.4)
a.set_ylim(0,50); a.set_yticks(range(0,51,10)); a.set_ylabel("Millions",fontweight="bold"); a.yaxis.grid(True,color=GRID); clean(a)
title(a,"Number of train passengers, 2000–2009 (millions)")
b.plot(yrs,[95]*10,color="#7a7a7a",lw=2.2,ls=(0,(6,3)),label="Target (95%)")
b.plot(yrs,ont,color="#1a1a1a",lw=2.4,marker="o",ms=5.5,mfc="white",mew=1.4,label="Trains running on time")
b.set_ylim(89,98); b.set_yticks(range(89,99)); b.set_yticklabels([f"{v}%" for v in range(89,99)]); b.yaxis.grid(True,color=GRID); clean(b)
title(b,"Percentage of trains running on time compared with the target")
b.legend(loc="upper center",bbox_to_anchor=(0.5,-0.1),ncol=2,frameon=False,fontsize=11.5,handlelength=3.2)
for ax in (a,b):
    for t in ax.get_xticklabels(): t.set_fontweight("bold")
fig.savefig(OUT+"trains-punctuality-2000-2009.png",facecolor="white"); plt.close(fig)

# 2. Japan population by age group
yrs=[str(y) for y in range(1960,2041,10)]
S=[("0–14",[30,35,28,29,20,18,15,12,10],dict(ls=(0,(6,3)),marker="s")),
   ("25–64",[65,70,68,70,68,65,60,55,57],dict(ls="-",marker="o")),
   ("65+",[5,5,10,11,15,25,30,30,35],dict(ls=(0,(1,1.6)),marker="^"))]
fig,ax=plt.subplots(figsize=(8.6,5.4)); fig.subplots_adjust(left=0.1,right=0.97,top=0.9,bottom=0.19)
for n,v,st in S: ax.plot(yrs,v,color="#1a1a1a",lw=2.3,ms=5.5,mfc="white",mew=1.4,label=n,**st)
ax.set_xlim(-0.3,8.3); ax.set_ylim(0,80); ax.set_yticks(range(0,81,10)); ax.set_ylabel("Population (%)",fontweight="bold"); ax.yaxis.grid(True,color=GRID); clean(ax)
for t in ax.get_xticklabels(): t.set_fontweight("bold")
title(ax,"Japan's population by age group, 1960–2040")
ax.legend(loc="upper center",bbox_to_anchor=(0.5,-0.1),ncol=3,frameon=False,fontsize=11.5,handlelength=3.4)
fig.savefig(OUT+"japan-population-age-groups.png",facecolor="white"); plt.close(fig)

# 3. Drug company sales by region (stacked 100%)
yrs=["2002","2003","2004","2005","2006"]
asia=[25,30,35,37,40]; eur=[34,35,38,34,30]; am=[41,35,27,29,30]
fig,ax=plt.subplots(figsize=(8.2,5.6)); fig.subplots_adjust(left=0.1,right=0.97,top=0.9,bottom=0.17)
x=np.arange(5); w=0.58
for vals,bot,col,lab,tc in [(asia,[0]*5,"#d9d9d9","Asia","#111"),(eur,asia,"#8c8c8c","Europe","#111"),(am,[a+e for a,e in zip(asia,eur)],"#2e2e2e","America","#fff")]:
    ax.bar(x,vals,w,bottom=bot,color=col,edgecolor="#1a1a1a",linewidth=0.7,label=lab)
    for i,(v,bb) in enumerate(zip(vals,bot)): ax.text(i,bb+v/2,f"{v}%",ha="center",va="center",fontsize=11.5,fontweight="bold",color=tc)
ax.set_xticks(x); ax.set_xticklabels(yrs,fontweight="bold"); ax.set_ylim(0,100); ax.set_yticks(range(0,101,20)); ax.set_yticklabels([f"{v}%" for v in range(0,101,20)])
clean(ax); title(ax,"Percentage of a drug company's sales by region, 2002–2006")
h,l=ax.get_legend_handles_labels(); ax.legend(h[::-1],l[::-1],loc="upper center",bbox_to_anchor=(0.5,-0.08),ncol=3,frameon=False,fontsize=11.5)
fig.savefig(OUT+"drug-company-sales-regions.png",facecolor="white"); plt.close(fig)

# 4. Survey tables 1980 and 2010
rows=["Education","Shops","Environment","Healthcare","Transport system","Accommodation"]
t80=[(82,17,6),(75,11,14),(72,20,8),(64,24,12),(54,31,14),(56,34,10)]
t10=[(76,13,11),(81,9,10),(64,16,20),(83,10,7),(67,22,11),(65,17,18)]
cols=["Good","Neither good nor bad","Bad"]
fig=plt.figure(figsize=(8.6,7.6)); fig.text(0.5,0.955,"Urban residents' opinions of aspects of life, 1980 and 2010 (%)",ha="center",fontsize=13,fontweight="bold",color=INK)
def table(top,yr,data):
    fig.text(0.06,top,yr,fontsize=13,fontweight="bold",color=INK)
    ax=fig.add_axes([0.06,top-0.385,0.88,0.36]); ax.axis("off")
    tb=ax.table(cellText=[[r]+[str(v) for v in d] for r,d in zip(rows,data)],colLabels=[""]+cols,cellLoc="center",colWidths=[0.34,0.2,0.26,0.2],bbox=[0,0,1,1])
    tb.auto_set_font_size(False); tb.set_fontsize(11.5)
    for (r,c),cell in tb.get_celld().items():
        cell.set_edgecolor("#555"); cell.set_linewidth(0.8)
        if r==0: cell.set_facecolor("#e9ebee"); cell.set_text_props(fontweight="bold")
        if c==0 and r>0: cell.set_text_props(fontweight="bold",ha="left"); cell.PAD=0.06
table(0.885,"1980",t80); table(0.445,"2010",t10)
fig.savefig(OUT+"urban-residents-survey-1980-2010.png",facecolor="white"); plt.close(fig)
print("ok")
