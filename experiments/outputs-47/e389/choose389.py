"""E389, step 2: choose369.py with the plain completions of other settings. Env OWN=SETTING: this setting takes the place of the present own form (temperature 0.8, eight examples) in the mean of all forms; without OWN the named settings are further members of the mean.
Usage: [OWN=t10] MEAN=1 DROP="143 159 452 857 838" choose389.py _s8 _s8 _s8 page header recite middle cpp [SETTING ...]. Written with Claude."""
import os
O_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); src = open(f"{O_}/e369/choose369.py").read(); NEW = ("t04", "t06", "t10", "t12", "k4", "k16", "k32")
def put(a, b):
    global src; assert src.count(a) == 1, a; src = src.replace(a, b)
put('"cpp": "_wcpp"}', '"cpp": "_wcpp", **{n: f"_w{n}" for n in ' + repr(NEW) + '}}')
put('H = os.path.dirname(os.path.abspath(__file__))', f'H = "{O_}/e369"')
put('FORMS = [("P",)] +', 'MORE = [f for f in MORE if f != os.environ.get("OWN")]\nFORMS = [("P",)] +')
put('signal(c, "P") if f == "P" else', '(signal(c, "P") if not os.environ.get("OWN") else c.get("m_" + os.environ["OWN"])) if f == "P" else')
exec(compile(src, "choose369 with the settings of E389", "exec"))
