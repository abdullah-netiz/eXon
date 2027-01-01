# Links with a real pointer. The browser and the editor are stand-ins that keep a list.
import sys,os,time; from xlib import Desk
B=sys.argv[1]; k=Desk(92,sys.argv[2]); ok=k.ok; o=k.out; H=o+"/home"; [os.makedirs(d) for d in (H+"/src",o+"/bin")]; os.makedirs(o+"/run",mode=0o700)
def script(n,t): open(o+"/bin/"+n,"w").write("#!/bin/sh\n"+t); os.chmod(o+"/bin/"+n,0o755)
script("xdg-open",f'echo "$1|$MESA_VK_WSI_PRESENT_MODE|$TERM_PROGRAM" >> {o}/opened\n'); script("nvim",f'echo "$*" >> {o}/edited; sleep 1.5\n'); open(H+"/.bashrc","w").write("export EDITOR=nvim\nPS1='$ '\n")
open(H+"/src/main.c","w").write("int main;\n"); open(H+"/tool.bin","wb").write(b"\x7fELF\0\0"); open(H+"/shot.png","wb").write(b"\x89PNG\0\0"); open(H+"/run.sh","w").write(f"#!/bin/sh\ntouch {o}/ran\n"); os.chmod(H+"/run.sh",0o755)
k.env.update(HOME=H,XDG_RUNTIME_DIR=o+"/run",PATH=o+"/bin:"+k.env["PATH"]); k.env["EDITOR"]="/usr/bin/nano"
lines=lambda f: open(o+"/"+f).read().splitlines() if os.path.exists(o+"/"+f) else []
def show(c): k.text("clear; "+c); k.key("Return"); time.sleep(.35)
def ctrl(x,y,*more): k.hold(1,"Control_L",*more); k.at(x-3,y); k.at(x,y); time.sleep(.1); k.btn(1); k.btn(0); k.hold(0,"Control_L",*more); time.sleep(.45)
X0,Y0=257+30,71 # inside the first line of output
k.start(B,"--boot","off"); k.text("cd ~"); k.key("Return"); time.sleep(.3)
show("printf 'https://example.com/a?b=1 and more\\n'"); k.at(X0,Y0); time.sleep(.2); k.shot("hover"); k.click(X0,Y0); time.sleep(.3); ok("a plain click opens nothing",lines("opened")==[]); ctrl(X0,Y0); ok("Ctrl+click opens the address",lambda: [l.split("|")[0] for l in lines("opened")]==["https://example.com/a?b=1"]); ok("the browser doesn't inherit EXON's own settings",lines("opened")[:1]==["https://example.com/a?b=1||"])
show(r"printf '\e]8;;https://real.example/x\e\\click here\e]8;;\e\\\n'"); k.at(X0,Y0); time.sleep(.2); k.shot("named"); ctrl(X0,Y0); ok("a link with words of its own opens what it names",lambda: lines("opened")[-1].startswith("https://real.example/x|"))
n=len(lines("opened")); show(r"printf '\e]8;;javascript:alert(1)\e\\click here\e]8;;\e\\\n'"); ctrl(X0,Y0); ok("other kinds of address are not opened",len(lines("opened"))==n)
show("echo src/main.c:12:3: error"); ctrl(X0,Y0); ok("a file opens in your editor at its line",k.until(lambda: len(lines("edited"))==1,6) and lines("edited")[0]==f"+call cursor(12,3) {H}/src/main.c"); ok("in a tab that closes with it",k.until(lambda: len(k.shells())==1,6) and k.ready())
show("ls -F"); k.hold(1,"Control_L"); k.at(X0-20,Y0); k.at(X0-18,Y0); time.sleep(.2); k.shot("ls"); k.hold(0,"Control_L"); show("echo shot.png, and more"); ctrl(X0,Y0); ok("the name of a picture opens it in its viewer",lambda: lines("opened")[-1].startswith(H+"/shot.png|"))
n=len(lines("opened")),len(lines("edited")); show("echo tool.bin"); ctrl(X0,Y0); k.shot("refused"); ok("a program is refused",n==(len(lines("opened")),len(lines("edited"))) and len(k.shells())==1)
show("ls -F run.sh"); ctrl(X0,Y0); time.sleep(.6); ok("a script is shown, not run",k.until(lambda: lines("edited")[-1:]==[H+"/run.sh"],6) and not os.path.exists(o+"/ran")); k.until(lambda: len(k.shells())==1,6); k.ready()
show("echo ./nothing.txt:4"); ctrl(X0,Y0); k.shot("missing"); ok("what isn't there is said",len(k.shells())==1); n=len(lines("opened")),len(lines("edited")); show("echo plain words here"); ctrl(X0,Y0); ok("other words are no links",n==(len(lines("opened")),len(lines("edited"))) and len(k.shells())==1)
show("echo ~/src/"); ctrl(X0,Y0); ok("a folder opens in a new tab",k.until(lambda: len(k.shells())==2) and k.ready() and k.ask("pwd")==H+"/src"); k.text("exit"); k.key("Return"); k.until(lambda: len(k.shells())==1); k.ready()
n=len(lines("opened")); show(r"printf '\e[?1000h\e[?1006hhttps://mouse.example/\n'; cat > /dev/null"); ctrl(X0,Y0); ok("a program that uses the mouse gets Ctrl+click",len(lines("opened"))==n); k.shot("mouse"); ctrl(X0,Y0,"Shift_L"); ok("and Ctrl+Shift+click opens the link",lambda: len(lines("opened"))==n+1 and lines("opened")[-1].startswith("https://mouse.example/|")); k.key("c","Control_L"); time.sleep(.2); k.text("printf '\\e[?1000l'"); k.key("Return"); time.sleep(.2); ok("EXON is fine after all that",k.ready()); k.end()
