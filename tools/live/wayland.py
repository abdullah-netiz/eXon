# Types into EXON on a private Wayland desktop through the desktop's own remote-control interface.
import gi,os,sys,time,subprocess as S,glob
from gi.repository import Gio,GLib
B,out=map(os.path.abspath,sys.argv[1:3]); bus=Gio.bus_get_sync(Gio.BusType.SESSION); N="org.gnome.Mutter.RemoteDesktop"
call=lambda path,iface,m,a=None: bus.call_sync(N,path,iface,m,a,None,0,5000,None)
for _ in range(50): # the desktop opens its socket before it answers here
    if bus.call_sync("org.freedesktop.DBus","/org/freedesktop/DBus","org.freedesktop.DBus","NameHasOwner",GLib.Variant("(s)",(N,)),None,0,5000,None).unpack()[0]: break
    time.sleep(.1)
ses=call("/org/gnome/Mutter/RemoteDesktop",N,"CreateSession").unpack()[0]; call(ses,N+".Session","Start")
def key(*syms):
    for s in syms: call(ses,N+".Session","NotifyKeyboardKeysym",GLib.Variant("(ub)",(s,True))); time.sleep(.01)
    for s in reversed(syms): call(ses,N+".Session","NotifyKeyboardKeysym",GLib.Variant("(ub)",(s,False))); time.sleep(.01)
CT,SH,AL,RET=0xffe3,0xffe1,0xffe9,0xff0d
def text(t):
    for c in t: key(*((SH,) if c in '>$_' or c.isupper() else ()),ord(c))
    key(RET)
env={**os.environ,"XDG_STATE_HOME":out+"/state","XDG_CACHE_HOME":out+"/cache","XDG_CONFIG_HOME":out+"/config","XDG_DATA_HOME":out+"/data"}; log=open(out+"/log","w")
start=lambda: S.Popen([B,"--boot","off"],env=env,stdout=log,stderr=log,cwd=out)
shells=lambda p: S.run(["pgrep","-P",str(p.pid)],capture_output=True,text=True).stdout.split()
fds=lambda p: sum("socket" in os.readlink(f) for f in glob.glob(f"/proc/{p.pid}/fd/*") if os.path.islink(f))
def cpu(p): return sum(int(open(f).read().split()[0]) for f in glob.glob(f"/proc/{p.pid}/task/*/schedstat"))/1e6
def cost(p,s): a=cpu(p); time.sleep(s); return (cpu(p)-a)/s/10
def ok(n,c): print(("PASS " if c else "FAIL ")+n,flush=True)
def ask(c):
    if os.path.exists(out+"/b"): os.remove(out+"/b")
    text(c+" > a; mv a b"); end=time.time()+8
    while time.time()<end and not os.path.exists(out+"/b"): time.sleep(.02)
    return open(out+"/b").read().strip() if os.path.exists(out+"/b") else None
e=start(); time.sleep(3); [ask("echo $$") for _ in range(2)]; one=ask("echo $$"); ok("typing works on Wayland",one==shells(e)[0]); base=fds(e)
key(CT,SH,ord("r")); time.sleep(.7); ask("echo $$"); two=ask("echo $$"); ok("split right",two!=one and len(shells(e))==2)
key(AL,0xff51); time.sleep(.1); ok("Alt+Left",ask("echo $$")==one); key(AL,0xff53); time.sleep(.1)
text("cat -v > q"); time.sleep(.3); key(CT,ord("q")); time.sleep(.3); key(CT,ord("v")); key(CT,ord("q")); key(RET); key(CT,ord("d")); time.sleep(.5)
ok("Ctrl+Q goes to the program instead of closing EXON",e.poll() is None and len(shells(e))==2)
stalls=0
for _ in range(5): ask("echo $$"); c=cpu(e); time.sleep(2.2); stalls+=cpu(e)-c<9
ok(f"the picture keeps moving when nothing else does ({stalls} stalls in 5 tries)",stalls==0)
ok("shells don't inherit EXON's own settings",ask("env | grep -c MESA_VK")=="0")
time.sleep(1); print(f"     one window, visible: {cost(e,8):.2f}% of a core")
key(CT,SH,ord("o")); time.sleep(1.5); ok("pop out opens a second window",fds(e)>base); ok("the desktop gives it the keyboard, same shell",ask("echo $$")==two)
print(f"     with one popped-out terminal: {cost(e,8):.2f}% of a core")
key(CT,SH,ord("o")); time.sleep(.8); ok("put back",fds(e)==base and ask("echo $$")==two)
# The last full reading and the first refused frame are part of being covered, not of staying so.
t=start(); time.sleep(7); c=cost(e,6); t.terminate(); t.wait(); a=cpu(e); time.sleep(1.6); back=cpu(e)-a
ok(f"covered, it nearly stops ({c:.2f}% of a core)",c<.4); ok(f"uncovered, it draws again at once ({back:.0f} ms of work in 1.6 s, {c*16:.0f} while covered)",back>c*16+5)
text("exit"); time.sleep(1); ask("echo $$"); text("exit"); time.sleep(.6); ok("exit closes EXON at once",e.poll()==0); e.poll() is None and e.kill(); print("log:",open(out+"/log").read()[-300:] or "empty")
