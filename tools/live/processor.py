# EXON without a graphics card, as in a virtual machine: what it leaves out by itself, and what it costs.
import sys,os,time,glob; from xlib import Desk
B=sys.argv[1]; k=Desk(93,sys.argv[2]); ok=k.ok; f=k.out+"/config/exon/settings.toml"
icd=glob.glob("/usr/share/vulkan/icd.d/lvp_icd*.json")
if not icd: raise SystemExit("FAIL needs Mesa's software renderer (mesa-vulkan-drivers)")
k.env["VK_DRIVER_FILES"]=icd[0]; k.env.pop("LP_NUM_THREADS",None)
used=lambda: sum(map(int,open(f"/proc/{k.ex.pid}/stat").read().rsplit(")",1)[1].split()[11:13]))/os.sysconf("SC_CLK_TCK")
def cost(s=6): time.sleep(1.5); a,t=used(),time.time(); time.sleep(s); return (used()-a)/(time.time()-t)*100
# On the filled tab, every third line is a dark one; the edge of the pane is lit on both sides.
lines=lambda: sum(k.pixel(420,39))-sum(k.pixel(420,38)); lit=lambda: sum(k.pixel(246,400))>sum(k.pixel(238,400))+10
k.start(B,"--boot","off"); ok("the processor draws",k.by_processor()); k.shot("usual"); ok("there are no scanlines, but the glow is there",lambda: lines()==0 and lit())
c=cost(); ok(f"so it costs little ({c:.0f}% of a core)",c<60)
os.makedirs(os.path.dirname(f),exist_ok=True); open(f,"w").write("[effects]\nscanlines = 0.3\n[text]\ncursor_blink = true\n"); ok("whoever asks for scanlines gets them",lambda: lines()>20); k.shot("asked"); print(f"     with scanlines and a blinking cursor: {cost():.0f}% of a core")
ok("programs don't inherit EXON's own settings",k.ask("env | grep -cE '^(LP_|MESA_VK)'")=="0"); k.ex.kill(); k.ex.wait()
if os.cpu_count()>1:
    os.remove(f); k.start("taskset","-c","0",B,"--boot","off"); ok("it knows on a single core too",lambda: k.by_processor() and lines()==0); ok("where programs don't inherit it either",k.ask("env | grep -cE '^(LP_|MESA_VK)'")=="0")
k.end()
