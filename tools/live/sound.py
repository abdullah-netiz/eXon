# The startup sound, with a stand-in for the player: nothing is heard while this runs.
import sys,os,time,shutil,subprocess as S; from xlib import Desk
B=sys.argv[1]; k=Desk(87,sys.argv[2]); ok=k.ok; o=k.out; os.makedirs(o+"/bin"); os.makedirs(o+"/config/exon"); T=o+"/config/exon/settings.toml"
def script(n,t): open(o+"/bin/"+n,"w").write(t); os.chmod(o+"/bin/"+n,0o755)
script("pw-play",f'#!/bin/sh\ncp "$1" {o}/heard.wav\necho start $$ $(date +%s%N) >> {o}/plays\ntrap "echo stopped >> {o}/plays; exit" TERM\nsleep 3 & wait\necho end >> {o}/plays\n'); k.env["PATH"]=o+"/bin:"+k.env["PATH"]
plays=lambda: open(o+"/plays").read().split("\n")[:-1] if os.path.exists(o+"/plays") else []
def run(*a,wait=2.4):
    if os.path.exists(o+"/plays"): os.remove(o+"/plays")
    k.start(B,*a,ready=False); time.sleep(wait)
def stop(): k.ex.kill(); k.ex.wait(); time.sleep(.2)
t=time.time_ns(); run(); p=plays(); ok("starting EXON plays the glitch once",[x.split()[0] for x in p] in (["start"],["start","end"])); print(f"     heard {(int(p[0].split()[2])-t)/1e6:.0f} ms after the program was started"); shutil.copy(o+"/heard.wav",o+"/usual.wav"); stop()
run(wait=0); time.sleep(.3); k.key("a"); ok("a key that skips the animation stops the sound",lambda: "stopped" in plays()); stop()
run("--boot","off"); ok("no animation, no sound",plays()==[]); stop()
run("--boot","still"); ok("nor with the still logo",plays()==[]); stop()
open(T,"w").write("[effects]\nsound = 0\n"); run(); ok("volume 0 is silent",plays()==[]); stop(); open(T,"w").write("[effects]\nsound = 0.5\n")
run("--boot","off"); k.ready(); k.cs("p"); time.sleep(.15); k.text("startup sound"); time.sleep(.2); k.key("Left"); time.sleep(.3); k.key("Left"); time.sleep(.4); p=plays(); ok("the slider plays each step, one at a time",len([x for x in p if x.startswith("start")])==2 and p.count("stopped")==1); k.shot("slider"); k.key("Return"); time.sleep(.3); ok("and keeps the choice",lambda: "sound = 0.4\n" in open(T).read()+"\n"); k.end()
