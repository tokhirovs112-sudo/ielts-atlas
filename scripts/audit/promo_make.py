from PIL import Image, ImageDraw, ImageFont, ImageFilter
F="/usr/share/fonts/opentype/inter/"
O="/home/claude/audit/promo/"
W,H=2000,1250
icon=Image.open("/home/claude/work/ielts-atlas/assets/englisity-app-icon-192.png").convert("RGBA").resize((64,64))
items=[
 ("s2.png","1","The real computer-delivered IELTS screen","Practise Reading and Listening on the same layout you will see on exam day."),
 ("s3.png","2","Full mock Writing, timed like the exam","Task on the left, your answer on the right. AI marks it when you finish."),
 ("s1.png","3","Your own IELTS dashboard","Continue your mock test, answer the question of the day, keep your streak."),
 ("s4.png","4","Vocabulary library: 209 IELTS words","Every word coloured by what you know, with examples and common mistakes."),
 ("s5.png","5","See your estimated band for every skill","Listening, Reading, Writing and Speaking results in one place."),
]
def rounded(im,r):
    m=Image.new("L",im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,im.width,im.height),r,fill=255);im.putalpha(m);return im
for src,n,title,sub in items:
    bg=Image.new("RGB",(W,H),"#0f5c43")
    g=Image.new("RGB",(W,H));gd=ImageDraw.Draw(g)
    for y in range(H):
        t=y/H;gd.line([(0,y),(W,y)],fill=(int(16+8*t),int(110-30*t),int(80-20*t)))
    bg=g
    d=ImageDraw.Draw(bg)
    # soft circles
    ov=Image.new("RGBA",(W,H),(0,0,0,0));od=ImageDraw.Draw(ov)
    od.ellipse((W-520,-260,W+220,480),fill=(255,255,255,18));od.ellipse((-300,H-380,380,H+300),fill=(255,255,255,12))
    bg=Image.alpha_composite(bg.convert("RGBA"),ov)
    d=ImageDraw.Draw(bg)
    bg.paste(icon,(90,70),icon)
    d.text((172,78),"Englisity",font=ImageFont.truetype(F+"Inter-Bold.otf",40),fill="white")
    d.text((172,124),"Free IELTS practice",font=ImageFont.truetype(F+"Inter-Medium.otf",22),fill="#bfeedd")
    pill=ImageFont.truetype(F+"Inter-SemiBold.otf",24);pt="NEW · "+n+"/5"
    tw=d.textlength(pt,font=pill)
    pl=Image.new("RGBA",(W,H),(0,0,0,0));ImageDraw.Draw(pl).rounded_rectangle((W-90-tw-40,86,W-90,134),24,fill=(255,255,255,46))
    bg=Image.alpha_composite(bg,pl);d=ImageDraw.Draw(bg);d.text((W-90-tw-20,95),pt,font=pill,fill="white")
    d.text((90,190),title,font=ImageFont.truetype(F+"Inter-ExtraBold.otf",66),fill="white")
    d.text((92,282),sub,font=ImageFont.truetype(F+"Inter-Medium.otf",32),fill="#d6f3e8")
    shot=Image.open(O+src).convert("RGBA")
    sw=W-180;sh=int(shot.height*sw/shot.width);shot=shot.resize((sw,sh),Image.LANCZOS)
    top=370;vis=H-top+40
    shot=shot.crop((0,0,sw,min(sh,vis)))
    # browser bar
    bar=Image.new("RGBA",(sw,44),"#f1f4f2");bd=ImageDraw.Draw(bar)
    for i,c in enumerate(["#ff5f57","#febc2e","#28c840"]):bd.ellipse((18+i*26,15,32+i*26,29),fill=c)
    bd.rounded_rectangle((sw//2-260,9,sw//2+260,35),13,fill="white");bd.text((sw//2-235,12),"englisity.tokhirovs112.workers.dev",font=ImageFont.truetype(F+"Inter-Medium.otf",18),fill="#5f6b66")
    frame=Image.new("RGBA",(sw,44+shot.height));frame.paste(bar,(0,0));frame.paste(shot,(0,44))
    frame=rounded(frame,22)
    sh_=Image.new("RGBA",(W,H),(0,0,0,0));sd=ImageDraw.Draw(sh_);sd.rounded_rectangle((90,top+18,90+sw,top+18+frame.height),26,fill=(0,0,0,110));sh_=sh_.filter(ImageFilter.GaussianBlur(22))
    bg=Image.alpha_composite(bg,sh_);bg.paste(frame,(90,top),frame)
    bg.convert("RGB").save(O+f"englisity-new-{n}.png",optimize=True)
print("ok")
