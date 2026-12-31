# Makes the README's pictures. Everything in them is made up but real: EXON at work in the private
# network of research.sh, with a demo home folder, so nothing of yours is shown.
#
#   ./research.sh python3 pictures.py ../../build/exon-window FOLDER
#
# The one of the assistant holds a real answer, so it needs a network and your Claude Code:
#
#   unshare -Urmp --mount-proc --fork python3 pictures.py ../../build/exon-window FOLDER assistant
import sys,os,json,time,shutil,subprocess as S
B=os.path.abspath(sys.argv[1]); O=sys.argv[2]; H=O+"/home"; X=os.path.dirname(B)+"/exon"
def w(p,t): os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"w").write(t)
E={k:v for k,v in os.environ.items() if not k.startswith("XDG_") or k=="XDG_RUNTIME_DIR"}; E.update(HOME=H,SHELL="/bin/bash",NMAP_UNPRIVILEGED="1",EDITOR="true",PATH=":".join([p for p in os.environ["PATH"].split(":") if not os.path.exists(p+"/exon")]+[os.path.dirname(B),H+"/.local/share/exon/bin"])); E.pop("WAYLAND_DISPLAY",None); E.pop("DISPLAY",None)
if sys.argv[3:]!=["assistant"]:
    w(O+"/hosts","127.0.0.1 localhost\n10.77.0.2 web01.shop.example\n10.77.0.3 pay.shop.example\n"); w(O+"/nss","hosts: files\n")
    for a,b in (("hosts","/etc/hosts"),("nss",os.path.realpath("/etc/nsswitch.conf"))): S.run(["mount","--bind",f"{O}/{a}",b],check=True)
    S.run(["ip","route","add","default","via","10.77.0.2"]); w(O+"/www/index.html","<title>Shop</title>\n"+"x"*60000); w(O+"/www/big","x"*900000)
    far=lambda *a: S.Popen(["nsenter","-t",os.environ["FAR"],"-n",*a],stdout=S.DEVNULL,stderr=S.DEVNULL)
    listen="import socket,threading,time\nfor p in (22,3306):\n s=socket.create_server(('0.0.0.0',p)); threading.Thread(target=lambda s=s:[s.accept()[0].close() for _ in iter(int,1)],daemon=True).start()\ntime.sleep(900)"
    far(sys.executable,"-I","-m","http.server","80","--directory",O+"/www"); far(sys.executable,"-I","-m","http.server","8080","--directory",O+"/www"); far(sys.executable,"-I","-c",listen)
w(H+"/.bashrc","PS1='\\[\\e[1;33m\\]\\w $\\[\\e[0m\\] '\nHISTFILE=\n[ -r .start ] && . ./.start\n")
def x(*a): return S.run([X,*a],env=E,cwd=H,capture_output=True,text=True)
def demo(folder,*steps):
    """A folder whose shell waits, then shows and runs each command as if it had been typed."""
    w(f"{H}/{folder}/.start","clear\n"+"".join(f"sleep {t}; printf '\\e[1;33m~/{folder} $\\e[0m %s\\n' '{c}'; {c}\n" for t,c in steps)); return f"{H}/{folder}"
def session(name,nodes): w(f"{O}/{name}/exon/session.json",json.dumps({"version":1,"active":0,"tabs":[{"focused":0,"nodes":nodes}]})); return f"{O}/{name}"
def shot(name,ms,*a,state=None):
    e=dict(E); 
    if state:
        e["XDG_STATE_HOME"]=state
        if os.path.isdir(H+"/.local/share/exon/cases/shop"): w(state+"/exon/case","shop\n")
    return S.Popen([B,"--screenshot",f"{O}/{name}.png","--shot-ms",str(ms),*a],env=e,cwd=H)
pane=lambda share,cwd: {"kind":"pane","share":share,"cwd":cwd}
if sys.argv[3:]==["assistant"]:
    x("key","starter"); E["CLAUDE_CONFIG_DIR"]=os.path.expanduser("~/.claude"); [E.pop(v,None) for v in ("CLAUDECODE","CLAUDE_CODE_ENTRYPOINT")]
    w(H+"/shop/shop.py","from flask import Flask\n\napp = Flask(__name__)\n"); E["PATH"]+=":"+os.path.dirname(shutil.which("claude"))
    # A short path for the error in the picture.
    S.run(["mount","--bind",H,"/srv"],check=True); E["HOME"]=H="/srv"
    help=session("help",[{"kind":"across","share":.5,"cwd":""},pane(0,demo("shop",(2,"python3 shop.py"))),pane(0,demo("ask",(4,"python3 ../shop/shop.py 2>&1 | exon ask --yes why does this fail")))])
    shot("assistant",26000,"--boot","off","--resume",state=help).wait(); sys.exit()
time.sleep(.5); x("key","starter"); x("server","add","web01","me@10.77.0.2","--about","Shop front end"); x("server","add","backup","me@10.77.0.9"); x("server","add","db01","me@10.77.0.2:3306")
x("case","new","shop","--allow","*.shop.example","--allow","10.77.0.0/24","--exclude","pay.shop.example","--until","30d","--permission","Statement of work, signed by J. Doe","--about","Web shop")
x("http","web01.shop.example"); x("discover","10.77.0.0/24"); x("ports","pay.shop.example"); x("ports","web01.shop.example","--fast"); x("finding","add","--from","4.1","--fix","Let only the web server reach it."); x("finding","add","Pages are served over http","--severity","medium","--target","web01.shop.example")
busy=S.Popen(["bash","-c","while :; do curl -s -o /dev/null http://10.77.0.2/big; sleep 0.$((RANDOM%9+1)); done"])
main=session("main",[{"kind":"across","share":.58,"cwd":""},pane(0,demo("shop",(8,"exon ports web01.shop.example"),(1,"exon finding"))),{"kind":"down","share":.5,"cwd":""},pane(0,demo("work",(3,"exon case"),(1,"exon ports pay.shop.example"))),pane(0,demo("web",(12,"gear5 web01.shop.example")))])
x("key","add","gear5","ping -c 2 {host}")
jobs=[shot("startup",620,"--boot","glitch"),shot("main",40000,"--boot","off","--resume",state=main)]
jobs[0].wait(); time.sleep(20)
# Later, so that the case has more to show.
jobs+=[shot("cyan",18000,"--boot","off","--theme","cyan","--type","exon case; exon case runs; exon finding show 1"),shot("magenta",18000,"--boot","off","--theme","magenta","--type","exon http web01.shop.example"),shot("palette",9000,"--boot","off","--type","exon key","--palette","case")]
for j in jobs: j.wait()
busy.kill()
