# Drives EXON on a private X server: real key and mouse events, and pictures of the result.
import ctypes as C, os, subprocess as S, time, glob, signal
X=C.CDLL("libX11.so.6"); T=C.CDLL("libXtst.so.6"); P=C.c_void_p; U=C.c_ulong
def sig(f,a,r=None): f.argtypes=a; f.restype=r
sig(X.XOpenDisplay,[C.c_char_p],P); sig(X.XStringToKeysym,[C.c_char_p],U); sig(X.XKeysymToKeycode,[P,U],C.c_ubyte)
sig(T.XTestFakeKeyEvent,[P,C.c_uint,C.c_int,U]); sig(T.XTestFakeMotionEvent,[P,C.c_int,C.c_int,C.c_int,U]); sig(T.XTestFakeButtonEvent,[P,C.c_uint,C.c_int,U])
sig(X.XFlush,[P]); sig(X.XSync,[P,C.c_int]); sig(X.XDefaultRootWindow,[P],U); sig(X.XSetInputFocus,[P,U,C.c_int,U]); sig(X.XGetInputFocus,[P,C.POINTER(U),C.POINTER(C.c_int)]); sig(X.XMoveWindow,[P,U,C.c_int,C.c_int]); sig(X.XFetchName,[P,U,C.POINTER(C.c_char_p)]); sig(X.XRaiseWindow,[P,U])
sig(X.XQueryTree,[P,U,C.POINTER(U),C.POINTER(U),C.POINTER(C.POINTER(U)),C.POINTER(C.c_uint)])
HANDLER=C.CFUNCTYPE(C.c_int,P,P)(lambda a,b:0); X.XSetErrorHandler(HANDLER)
NAMES={" ":"space","/":"slash",".":"period","-":"minus",">":"greater","_":"underscore","$":"dollar",";":"semicolon","&":"ampersand",'"':"quotedbl","=":"equal","@":"at",":":"colon","*":"asterisk","|":"bar","~":"asciitilde","?":"question","<":"less","(":"parenleft",")":"parenright","%":"percent","\\":"backslash","[":"bracketleft","]":"bracketright","'":"apostrophe"}
class Desk:
    def __init__(s,num,out,size="2400x900"):
        s.D=":%d"%num; s.out=out; os.makedirs(out,exist_ok=True)
        said=open(out+"/xwayland","w"); server=lambda: S.Popen(["Xwayland",s.D,"-geometry",size,"-noreset"],stdout=said,stderr=said)
        # It can take many seconds on a busy machine, and gives up at once if the desktop isn't ready for
        # it yet. Going on without it would crash this script.
        end=time.time()+25; s.d=None; s.xs=server()
        while not s.d and time.time()<end:
            time.sleep(.1); s.d=X.XOpenDisplay(s.D.encode())
            if s.xs.poll() is not None: s.d=None; time.sleep(.4); s.xs=server()
        if not s.d: s.xs.kill(); raise SystemExit(f"FAIL the private X server {s.D} did not start: "+open(out+"/xwayland").read()[-300:])
        s.root=X.XDefaultRootWindow(s.d); s.fails=0
        s.env={**os.environ,"DISPLAY":s.D,"XDG_STATE_HOME":out+"/state","XDG_CACHE_HOME":out+"/cache","XDG_CONFIG_HOME":out+"/config","XDG_DATA_HOME":out+"/data"}; [s.env.pop(v,None) for v in ("WAYLAND_DISPLAY","TERM_PROGRAM","TERM_PROGRAM_VERSION")] # the last two name the terminal this runs in
        s.log=open(out+"/log","w")
    def start(s,*cmd,ready=True):
        s.ex=S.Popen(cmd,env=s.env,stdout=s.log,stderr=s.log,cwd=s.out); 
        s.until(lambda: len(s.windows())==1 and s.shells(),8); time.sleep(.4); s.focus(s.windows()[0])
        # A person's .bashrc can take seconds on a busy machine; every check after this is about EXON.
        if ready: s.ready()
        return s.ex
    def ready(s):
        for _ in range(4):
            if s.ask("echo ready",6)=="ready": return True
        return False
    def until(s,f,t=8):
        """Asks until the answer is yes. A process that has just ended, or a file that isn't there or isn't
        whole yet, is a no."""
        def yes():
            try: return bool(f())
            except (OSError,ValueError,LookupError): return False
        end=time.time()+t
        while time.time()<end:
            if yes(): return True
            time.sleep(.03)
        return yes()
    def windows(s):
        r,p,n,ch=U(),U(),C.c_uint(),C.POINTER(U)(); X.XQueryTree(s.d,s.root,C.byref(r),C.byref(p),C.byref(ch),C.byref(n))
        return [ch[i] for i in range(n.value) if "EXON" in s.name(ch[i])]
    def name(s,w):
        c=C.c_char_p(); X.XFetchName(s.d,w,C.byref(c)); return (c.value or b"").decode()
    def focus(s,w):
        # A window that has only just opened may not be on screen yet, and then can't have the keyboard.
        def given():
            X.XRaiseWindow(s.d,w); X.XSetInputFocus(s.d,w,1,0); X.XSync(s.d,0); at,how=U(),C.c_int(); X.XGetInputFocus(s.d,C.byref(at),C.byref(how)); return at.value==w
        s.until(given,5); time.sleep(.15)
    def move(s,w,x,y): X.XMoveWindow(s.d,w,x,y); X.XSync(s.d,0); time.sleep(.1)
    def key(s,sym,*mods):
        k=lambda v:X.XKeysymToKeycode(s.d,X.XStringToKeysym(v.encode()))
        for m in mods: T.XTestFakeKeyEvent(s.d,k(m),1,0)
        T.XTestFakeKeyEvent(s.d,k(sym),1,0); T.XTestFakeKeyEvent(s.d,k(sym),0,0)
        for m in reversed(mods): T.XTestFakeKeyEvent(s.d,k(m),0,0)
        X.XFlush(s.d); time.sleep(.01)
    def hold(s,down,*mods):
        for m in mods: T.XTestFakeKeyEvent(s.d,X.XKeysymToKeycode(s.d,X.XStringToKeysym(m.encode())),down,0)
        X.XFlush(s.d); time.sleep(.02)
    def cs(s,l): s.key(l,"Control_L","Shift_L")
    def text(s,t):
        for c in t: s.key(NAMES.get(c,c),*(("Shift_L",) if c in '>_$&"@:*|~?()%' or c.isupper() else ()))
    def ask(s,cmd,wait=8):
        """Runs a command in the focused terminal and returns what it wrote."""
        f=s.out+"/answer"
        if os.path.exists(f): os.remove(f)
        s.text(cmd+" > "+f+"x; mv "+f+"x "+f); s.key("Return"); s.until(lambda: os.path.exists(f),wait)
        return open(f).read().strip() if os.path.exists(f) else None
    def at(s,x,y): T.XTestFakeMotionEvent(s.d,-1,int(x),int(y),0); X.XFlush(s.d); time.sleep(.03)
    def btn(s,down): T.XTestFakeButtonEvent(s.d,1,down,0); X.XFlush(s.d); time.sleep(.03)
    def click(s,x,y): s.at(x,y); s.btn(1); s.btn(0); time.sleep(.12)
    def drag(s,x,y,x2,y2):
        s.at(x,y); s.btn(1)
        for i in range(1,9): s.at(x+(x2-x)*i/8,y+(y2-y)*i/8)
        s.btn(0); time.sleep(.3)
    def shells(s): return S.run(["pgrep","-P",str(s.ex.pid)],capture_output=True,text=True).stdout.split()
    def shot(s,name): S.run(["import","-display",s.D,"-window","root",s.out+"/"+name+".png"],stderr=S.DEVNULL)
    def pixel(s,x,y):
        """The color at a point, as (red, green, blue)."""
        t=S.run(["import","-display",s.D,"-window","root","-crop",f"1x1+{x}+{y}","+repage","-depth","8","rgb:-"],capture_output=True).stdout
        return tuple(t[:3])
    def ok(s,name,c):
        """Checks a value, or a function that is asked again for a while: for what EXON shows or writes a
        moment later, which takes longer on a busy machine. Values are for what must already be so."""
        if callable(c): c=s.until(c,6)
        s.fails+=not c; print(("PASS " if c else "FAIL ")+name,flush=True)
    def by_processor(s): return any(open(f).read().startswith("llvmpipe-") for f in glob.glob(f"/proc/{s.ex.pid}/task/*/comm"))
    def end(s):
        if s.ex.poll() is None: s.ex.kill()
        s.ex.wait(); s.xs.terminate(); s.xs.wait(); s.log.close(); t=open(s.out+"/log").read()
        print("failures:",s.fails,"| log:",t[-500:] or "empty")
