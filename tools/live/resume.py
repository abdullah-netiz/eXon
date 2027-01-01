# Tabs, splits and folders after a crash, a second window and a damaged file.
import sys,os,time,json,signal,subprocess as S; from xlib import Desk
B=sys.argv[1]; k=Desk(83,sys.argv[2]); ok=k.ok; f=k.out+"/state/exon/session.json"
cwds=lambda: sorted(os.readlink(f"/proc/{p}/cwd") for p in k.shells())
def go(d): k.ready(); k.text("cd "+d); k.key("Return"); time.sleep(.3)
k.start(B,"--boot","off","--resume"); go("/usr/share"); k.cs("r"); k.until(lambda: len(k.shells())==2); time.sleep(.3); go("/etc"); k.cs("t"); k.until(lambda: len(k.shells())==3); time.sleep(.3); go("/var")
ok("three folders are open",lambda: cwds()==["/etc","/usr/share","/var"]); ok("the file lists them",lambda: os.path.exists(f) and [[n.get("cwd") for n in t["nodes"] if n.get("cwd")] for t in json.load(open(f))["tabs"]]==[["/usr/share","/etc"],["/var"]]); saved=open(f).read()
kids=lambda p: S.run(["pgrep","-P",str(p)],capture_output=True).stdout.count(b"\n")
first=k.ex; e2=S.Popen([B,"--boot","off","--resume"],env=k.env,stdout=k.log,stderr=k.log,cwd=k.out); k.until(lambda: kids(e2.pid)>=1,5); time.sleep(1.5)
ok("a second EXON starts fresh and leaves the file alone",kids(e2.pid)==1 and open(f).read()==saved); e2.kill(); e2.wait()
first.send_signal(signal.SIGKILL); first.wait(); time.sleep(.3); k.start(B,"--boot","off","--resume"); k.until(lambda: len(k.shells())==3,5); time.sleep(.5)
ok("after a crash everything is back",lambda: cwds()==["/etc","/usr/share","/var"]); ok("with the same tab in front",k.ask("pwd")=="/var"); k.key("Page_Up","Control_L"); time.sleep(.3); ok("and the same pane focused in the split",k.ask("pwd")=="/etc"); k.shot("resumed")
k.ex.send_signal(signal.SIGTERM); k.ex.wait(); d=json.loads(open(f).read()); d["tabs"][0]["nodes"][1]["cwd"]="/no/such/folder"; open(f,"w").write(json.dumps(d)); k.start(B,"--boot","off","--resume"); k.until(lambda: len(k.shells())==3,5); time.sleep(.3)
ok("a folder that is gone becomes home",lambda: cwds()==sorted(["/etc",os.environ["HOME"],"/var"]))
k.ex.kill(); k.ex.wait(); open(f,"w").write("{broken"); k.start(B,"--boot","off","--resume"); ok("a damaged file means a fresh start",len(k.shells())==1); time.sleep(.3); k.text("exit"); k.key("Return"); ok("exit still closes EXON",k.until(lambda: k.ex.poll()==0)); k.end()
