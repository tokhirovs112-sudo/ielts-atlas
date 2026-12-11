import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
plt.rcParams["font.family"]="Inter"
labels=["Quality of resources","Suitable degree courses","Close to parents' home","Quality of teaching","Good sports and social activities"]
cols=["#5b8fd6","#e8833a","#a9a9a9","#f2c037","#2f5aa8"]
d={"1987":[21,35,10,15,19],"2007":[17,37,22,8,6]}
fig,axs=plt.subplots(1,2,figsize=(12,5.0),dpi=200)
for ax,(yr,v) in zip(axs,d.items()):
    w,_=ax.pie(v,colors=cols,startangle=90,counterclock=False,wedgeprops=dict(edgecolor="white",linewidth=2))
    import math
    tot=sum(v);ang=90
    for val,wd in zip(v,w):
        th=(wd.theta1+wd.theta2)/2;r=0.68
        x=r*math.cos(math.radians(th));y=r*math.sin(math.radians(th))
        ax.text(x,y,f"{val}%",ha="center",va="center",fontsize=15,fontweight="bold",color="white" if val>=12 and wd.get_facecolor()[0]<0.8 else "#1d2a24")
    ax.set_title(yr,fontsize=20,fontweight="bold",pad=10,color="#1d2a24")
fig.legend(w,labels,loc="center right",frameon=False,fontsize=13,handlelength=1.1,handleheight=1.1)
fig.suptitle("Main reasons for choosing a particular UK university",fontsize=16,color="#1d2a24",y=0.98)
plt.subplots_adjust(left=0.02,right=0.72,top=0.84,bottom=0.02,wspace=0.05)
fig.savefig("/home/claude/work/ielts-atlas/images/task1/uk-university-reasons.webp",facecolor="white")
