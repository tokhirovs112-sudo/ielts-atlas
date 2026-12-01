import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams.update({"font.family":"Liberation Sans","font.size":11,"axes.edgecolor":"#333","axes.linewidth":0.8,"savefig.dpi":200})
OUT="/home/claude/work/ielts-atlas/images/task1/"
INK="#1f1f1f"

# 1. Dairy production (horizontal bars in four groups)
groups=[("Milk",[("EU**",142970),("India",127000),("United States",90038)]),
        ("Cheese",[("EU**",7120),("United States",4925),("Brazil",700)]),
        ("Butter",[("India",4500),("EU**",2040),("United States",810)]),
        ("Milk Powder",[("China",1200),("New Zealand",1110),("EU**",770)])]
fig=plt.figure(figsize=(8.6,6.4)); fig.patch.set_facecolor("white")
fig.text(0.5,0.955,"Dairy production in MT* – top three world producers, 2012",ha="center",fontsize=13.5,fontweight="bold",color=INK)
top=0.88; gh=0.19
for gi,(name,rows) in enumerate(groups):
    y0=top-gi*gh
    ax=fig.add_axes([0.33,y0-gh+0.03,0.55,gh-0.03])
    vals=[v for _,v in rows]; mx=max(vals)
    ys=list(range(len(rows)))[::-1]
    ax.barh(ys,[v/mx for v in vals],height=0.62,color="#5b5b5b",edgecolor="#222",linewidth=0.8)
    ax.set_xlim(0,1.08); ax.set_ylim(-0.6,len(rows)-0.4)
    ax.set_title(name,fontsize=11.5,fontweight="bold",pad=3,color=INK)
    ax.axis("off")
    for y,(lab,v) in zip(ys,rows):
        fig.text(0.04,0,lab,transform=ax.get_yaxis_transform() if False else None) if False else None
        ax.text(-0.53,y,lab,ha="left",va="center",fontsize=11,color=INK,transform=ax.transData)
        ax.text(-0.02,y,f"{v:,}",ha="right",va="center",fontsize=11,fontweight="bold",color=INK)
fig.text(0.06,0.045,"*MT = metric tons     1 MT = 1,000 kg\n**EU = European Union",fontsize=9.5,color="#333",va="bottom",linespacing=1.5)
fig.add_artist(Rectangle((0.02,0.03),0.96,0.89,transform=fig.transFigure,fill=False,lw=1,ec="#444"))
fig.savefig(OUT+"dairy-production-2012.png",facecolor="white"); plt.close(fig)

# 2. Medical care table
rows=[("Physicians\n(per 1,000 people)",[("Austria",0.8,0.9,1.0),("France",2.4,2.2,1.3),("Sweden",3.6,3.0,3.8)]),
      ("Hospital beds\n(per 1,000 people)",[("Austria",1.4,3.1,3.7),("France",0.2,0.8,1.6),("Sweden",6.4,6.4,6.9)]),
      ("Average stay in\nhospital (in days)",[("Austria",18,6,8),("France",9,7,5),("Sweden",23,18,21)])]
fig=plt.figure(figsize=(8.6,6.0)); ax=fig.add_axes([0.03,0.03,0.94,0.86]); ax.axis("off")
fig.text(0.5,0.94,"Medical care in three European countries, 1980–2000",ha="center",fontsize=13.5,fontweight="bold",color=INK)
cols=[0,0.30,0.52,0.68,0.84,1.0]; nrow=10; rh=1/nrow
def cell(c0,c1,r0,r1,fc):
    ax.add_patch(Rectangle((cols[c0],1-r1*rh),cols[c1]-cols[c0],(r1-r0)*rh,fc=fc,ec="#555",lw=0.9))
cell(0,2,0,1,"#e9ecef")
for i,yr in enumerate(["1980","1990","2000"]):
    cell(2+i,3+i,0,1,"#e9ecef"); ax.text((cols[2+i]+cols[3+i])/2,1-0.5*rh,yr,ha="center",va="center",fontweight="bold",fontsize=12)
for gi,(cat,rs) in enumerate(rows):
    r0=1+gi*3; fc="#ffffff" if gi%2==0 else "#f7f8f9"
    cell(0,1,r0,r0+3,fc); ax.text(0.02,1-(r0+1.5)*rh,cat,va="center",fontweight="bold",fontsize=11.5,linespacing=1.3)
    for j,(c,a,b,d) in enumerate(rs):
        r=r0+j; cell(1,2,r,r+1,fc); ax.text(cols[1]+0.02,1-(r+0.5)*rh,c,va="center",fontsize=11.5)
        for k,v in enumerate((a,b,d)):
            cell(2+k,3+k,r,r+1,fc); ax.text((cols[2+k]+cols[3+k])/2,1-(r+0.5)*rh,str(v),ha="center",va="center",fontsize=11.5)
ax.set_xlim(0,1); ax.set_ylim(0,1)
fig.savefig(OUT+"medical-care-europe.png",facecolor="white"); plt.close(fig)

# 3. Skilled migrants to Australia
import numpy as np
cats=["Accountant","Cook","Software\nengineer","Computer\nprogrammer"]
data={"2009":[20,17,19,2],"2010":[28,15,20,4],"2011":[22,18,21,2],"2012":[21,16,17,5]}
styles=[("#1a1a1a",None),("#ffffff","////"),("#9a9a9a",None),("#ffffff","...")]
fig,ax=plt.subplots(figsize=(8.6,5.2)); fig.subplots_adjust(left=0.1,right=0.84,top=0.88,bottom=0.15)
x=np.arange(len(cats)); w=0.19
for i,((yr,vals),(fc,h)) in enumerate(zip(data.items(),styles)):
    ax.bar(x+(i-1.5)*w,vals,w,label=yr,color=fc,hatch=h,edgecolor="#1a1a1a",linewidth=0.8)
ax.set_xticks(x); ax.set_xticklabels(cats,fontsize=11.5,fontweight="bold")
ax.set_ylim(0,30); ax.set_yticks(range(0,31,5)); ax.set_ylabel("in thousand workers",fontsize=11)
ax.yaxis.grid(True,color="#d9d9d9",lw=0.8); ax.set_axisbelow(True)
for s in ("top","right"): ax.spines[s].set_visible(False)
ax.set_title("Skilled migrants to Australia, 2009–2012",fontsize=13.5,fontweight="bold",pad=12)
ax.legend(loc="center left",bbox_to_anchor=(1.01,0.55),frameon=True,edgecolor="#999",fontsize=11,handleheight=1.3)
fig.savefig(OUT+"skilled-migrants-australia.png",facecolor="white"); plt.close(fig)
print("ok")
