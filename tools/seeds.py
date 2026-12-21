import json, re, unicodedata
from cos import search, track
def norm(s): return re.sub(r"[^a-z0-9 ]+"," ",unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower()).split()
POS = [("Vincent Casanova","Unlimited Access","ref"),("Kontrabanda.dj","It's Just Beginning","ref"),("Juravlove","Brothers Back","ref"),("Juravlove","Sassy","ref"),("Morgan Page","Outside the City Voltique","ref"),
 ("Miroloja","Stella",2),("Huerta","Steve's Limo Track",2),("DJ Pipe","Mini Abstract",2),("DJ Pipe","Whirl Dee",2),("Garrett David","Play2win",2),("Morose","Holy Ghost",2),("Reflex Blue","Camel Ride",2),("Mike Shannon","Burbuja Azul",2),("Random Factor","Convergence John Tejada",2),("Eden Burns","House Non Stop",2),("Rekorder","Rekorder 9.2",2)]
NEG = [("Akufen","Deck The House",0),("Shay dT","Macumba",0)]
IND = """Sweely|Around;Demuir|Werq Feel Gruv Vogue;The Trip|Don't Panic;DJOKO|Hooked On You;DJ Sneak|You Can't Hide From Your Bud;Mood II Swing|Do It Your Way;DJ Deeon|Freak Like Me;Cajmere|Percolator;DJ Steaw|Sky Hunt;Traumer|Nectar;Alexandre Vazquez|Blue Bird;Liquid Earth|Lick Of Life;Vincent Casanova|Northern Lights;Dav|100 Up;Janeret|Xpress;Vincent Casanova|Euphoria;DJ Pipe|Gallery Showcase;Huerta|Freak Emotion;Miroloja|Escape;Gene On Earth|BHDD;Sugar Free|Hazme Sonar;Voodoos & Taboos|Golden Age;Gene On Earth|Piranha Club;DJ Tjizza|Micro Twerker;Brennan|History;Pipe Taslo|Realtime Bounce;Toman|De Bongo Man;Pipe Taslo|Shake It;T. Jacques|Rub Down;Peace Division|Beatz In Peacez;Housey Doingz|Lonely Tribe;Two Right Wrongans|System Error;Dave DK|Volar;Garrett David|Grow Up;Nectar|Mercurial Drums;Voltique|Whoop;Juravlove|Warm Gate;Ron Obvious|More Than This;Tino|Give That;Deep System|Radarscope;Alex Neri|The Wizard;Jimpster|Dangly Panther;LVCA|Zamora;Vince Void|Explorer;Barac|I Close My Eyes In Order To See;Stefan Tretau|Kawaii Literon;Burnski|Monkey Hanging;Gabriel Ananda|Schnee;Lisene|Undercurrents;Tanner Ross|Kruger Fingers;Kirik|Shape Les Iuly.B;Tim Green|Rhythm Acupuncture;Polder|11th Floor;Phonique|Rich Man;Demi Riquisimo|Anxious Elephants Asa Tate;Marc Antona|Sweet Peppers;LoSoul|West Side Horn"""
INDL = [(a,t,1) for a,t in (x.split("|") for x in IND.split(";"))]
def resolve(a,t):
    want = set(norm(a)) | set(norm(t))
    for q in (f"{a} {t}", t):
        res = search(q)
        best=None;bs=0
        for cid,slug,txt in res:
            w=set(norm(txt)); sc=len(want & w)/len(want)
            if sc>bs: best,bs=(cid,slug,txt),sc
        if best and bs>=0.75: return best, bs
    return None, 0
out=[]
for a,t,kind in POS+NEG+INDL:
    b,sc=resolve(a,t)
    out.append({"artist":a,"title":t,"kind":kind,"cid":(b[0]+"-"+b[1]) if b else None,"match":b[2] if b else None,"score":round(sc,2)})
    print(kind, a,"-",t,"=>", b[2] if b else "NOT FOUND", round(sc,2), flush=True)
json.dump(out,open("seeds.json","w"),ensure_ascii=False,indent=1)
