# Saved servers against a private SSH server on this machine. Your own ~/.ssh is never touched: a
# stand-in `ssh` runs the real one with its own settings and known hosts.
import sys,os,time,getpass,subprocess as S,json; from xlib import Desk
B=sys.argv[1]; k=Desk(85,sys.argv[2]); ok=k.ok; o=k.out; exon=os.path.dirname(B)+"/exon"; f=o+"/config/exon/servers.toml"; me=getpass.getuser(); P=22985
def script(p,t): open(p,"w").write(t); os.chmod(p,0o755)
os.makedirs(o+"/bin"); [S.run(["ssh-keygen","-q","-t","ed25519","-N","","-f",o+"/"+n]) for n in ("host","key")]
open(o+"/allowed","w").write(open(o+"/key.pub").read())
open(o+"/sshd_config","w").write(f"Port {P}\nListenAddress 127.0.0.1\nHostKey {o}/host\nAuthorizedKeysFile {o}/allowed\nPidFile none\nUsePAM no\nStrictModes no\nPasswordAuthentication no\nKbdInteractiveAuthentication no\nLogLevel ERROR\n")
script(o+"/bin/ssh",f'#!/bin/sh\necho "$@" >> {o}/calls\nexec /usr/bin/ssh -F none -o UserKnownHostsFile={o}/known -o StrictHostKeyChecking=accept-new -o LogLevel=ERROR "$@"\n'); k.env["PATH"]=o+"/bin:"+k.env["PATH"]
sshd=lambda: S.Popen(["/usr/sbin/sshd","-D","-f",o+"/sshd_config","-E",o+"/sshd.log"]); d=sshd(); time.sleep(.4)
def cli(*a): return S.run([exon,"server",*a],env=k.env,capture_output=True,text=True)
calls=lambda: open(o+"/calls").read().splitlines() if os.path.exists(o+"/calls") else []
def lines(): return [l for l in open(f).read().splitlines() if l and l[0]!="#"] if os.path.exists(f) else []
def palette(t): k.cs("p"); time.sleep(.15); k.text(t); time.sleep(.25)
r=cli("add","lab",f"{me}@127.0.0.1:{P}","--key",o+"/key","--about","test"); ok("`exon server add` saves one",r.returncode==0 and "[lab]" in lines())
cli("add","gone","127.0.0.1:1"); r=cli("check"); ok(f"`exon server check` tells up from down",r.stdout.splitlines()[0].startswith("lab: up, ") and r.stdout.splitlines()[1]=="gone: down" and r.returncode==1)
r=cli("add","evil",f"-oProxyCommand=touch {o}/owned"); ok("an address that is really an option is refused",r.returncode==2 and not any("evil" in l for l in lines()))
k.start(B,"--boot","off","--resume"); time.sleep(3.2); k.shot("panel"); ok("nothing connects by itself",calls()==[])
palette("server lab"); k.shot("found"); k.key("Return"); ok("the palette connects in a new tab",k.until(lambda: len(k.shells())==2)); ok("and it really is the other end",k.ready() and "127.0.0.1" in (k.ask("echo $SSH_CONNECTION") or ""))
ok("ssh got the port, the key and the address",calls()==[f"-p {P} -i {o}/key -- {me}@127.0.0.1"])
time.sleep(.5); k.shot("connected"); n=len(calls())
pid=k.ask("echo $PPID"); d.terminate(); d.wait(); S.run(["kill",pid]); S.run(["pkill","-P",pid]); ok("a lost connection keeps its pane",k.until(lambda: len(k.shells())==1)); time.sleep(.4); k.shot("lost")
k.key("Return"); k.until(lambda: len(calls())==n+1); time.sleep(1); ok("connecting while the server is away leaves the pane too",len(calls())==n+1 and len(k.shells())==1 and k.ex.poll() is None)
d=sshd(); time.sleep(.4); k.key("Return"); ok("Enter connects again in the same pane",k.until(lambda: len(k.shells())==2) and k.ready() and "127.0.0.1" in (k.ask("echo $SSH_CONNECTION") or "")); k.shot("again")
time.sleep(1.4); k.ex.kill(); k.ex.wait(); n=len(calls()); k.start(B,"--boot","off","--resume",ready=False); time.sleep(1.5); s=json.load(open(o+"/state/exon/session.json")); ok("after a restart the server's tab is back but waits",len(k.shells())==1 and len(calls())==n and len(s["tabs"])==2)
k.key("Page_Down","Control_L") if s["active"]==0 else None; time.sleep(.2); k.shot("waiting")
k.key("Return"); ok("Enter connects it",k.until(lambda: len(k.shells())==2) and k.ready())
k.text("false"); k.key("Return"); time.sleep(.2); k.text("exit"); k.key("Return"); ok("exit on the server closes the tab",k.until(lambda: len(k.shells())==1)); time.sleep(.3); k.ready()
palette("save a new"); k.key("Return"); time.sleep(.2); k.text("host name"); k.key("Return"); time.sleep(.2); k.shot("refused"); ok("an address with a space is refused",not any("host" in l for l in lines())); [k.key("BackSpace") for _ in range(9)]
k.text(f"{me}@127.0.0.1:{P}"); k.shot("address"); k.key("Return"); time.sleep(.2); [k.key("BackSpace") for _ in range(18)]; k.text("mine"); time.sleep(.1); k.shot("name"); k.key("Return"); time.sleep(.4); k.shot("saved")
ok("a server can be saved in the palette",lambda: "[mine]" in lines() and f'address = "{me}@127.0.0.1:{P}"' in lines()); ok("the file kept what was there","about = \"test\"" in lines())
n=len(calls()); k.key("Return"); ok("and Enter then connects to it",k.until(lambda: len(calls())==n+1)); k.cs("w"); time.sleep(.4)
open(f,"a").write('\n[blackhole]\naddress = "10.255.255.1"\n'); time.sleep(1.3); k.focus(k.windows()[0]); a=time.time(); k.cs("q"); k.until(lambda: not k.windows()); w=time.time()-a; k.until(lambda: k.ex.poll() is not None); ok(f"EXON closes at once even while it looks at a server that never answers ({w:.1f} s, all gone after {time.time()-a:.1f} s)",w<1 and k.ex.poll()==0)
d.terminate(); d.wait(); k.end()
