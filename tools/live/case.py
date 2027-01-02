# Research cases in the window: the panel, and the palette's way to the modules.
import sys,os,time,subprocess as S; from xlib import Desk
B=sys.argv[1]; k=Desk(86,sys.argv[2]); ok=k.ok; o=k.out; C=o+"/data/exon/cases"; exon=os.path.dirname(B)+"/exon"
k.env["HOME"]=o+"/home"; os.makedirs(o+"/home")  # your .bashrc may put another `exon` first
k.env["PATH"]=":".join(p for p in k.env["PATH"].split(":") if not os.path.exists(p+"/exon"))
def palette(t): k.cs("p"); time.sleep(.15); k.text(t); time.sleep(.25)
def has(path,text): return os.path.exists(path) and text in open(path).read()
k.start(B,"--boot","off"); time.sleep(1.2); k.shot("empty")
ok("a pane finds `exon` even when it is not on PATH",(k.ask("command -v exon") or "")==exon)
palette("case start"); k.shot("palette"); k.key("Return"); time.sleep(.8)
for answer in ("lab","*.lab.example 10.77.0.0/24","pay.lab.example","14d","J. Doe"): k.text(answer); k.key("Return"); time.sleep(.25)
ok("the palette starts a case, which asks for what it needs",k.until(lambda: has(C+"/lab/case.toml",'"*.lab.example"')) and has(C+"/lab/case.toml",'permission = "J. Doe"')); k.ready()
k.text("exon http http://localhost:9/"); k.key("Return"); time.sleep(.5); k.ready(); k.text("exon http other.example"); k.key("Return"); time.sleep(.6); k.ready(); S.run([exon,"finding","add","Demo","--severity","high"],env=k.env); time.sleep(1.6); k.shot("panel")
ok("runs and refusals are written down",lambda: has(C+"/lab/runs.jsonl",'"refused"') and has(C+"/lab/runs.jsonl",'"failed"'))
palette("open ports"); k.key("Return"); time.sleep(.3); k.text("127.0.0.1 --ports 9 --fast"); k.shot("typed"); n=len(open(C+"/lab/runs.jsonl").read().splitlines()); ok("a module waits for its target",n==3); k.key("c","Control_L"); time.sleep(.2); k.ready()
palette("write the report"); k.key("Return"); ok("the report is written from the palette",k.until(lambda: has(C+"/lab/report.md","| High | 1 | 0 |"))); k.ready()
palette("lab close it"); k.key("Return"); ok("and the case is closed",k.until(lambda: not has(o+"/state/exon/case","lab"))); time.sleep(1.4); k.shot("closed"); k.end()
