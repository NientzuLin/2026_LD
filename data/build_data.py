"""Build annotated trees and gold labels. Paired keys index r and r2.

H&L uses manuscript numbering. C&P uses journal numbering.
"""
import json, os
def P(f, per=3, num='sg', anim=True, deic=False, **kw):
    d = {"form": f, "person": per, "number": num, "animate": anim, "deictic": deic}; d.update(kw); return d
R = lambda f: {"form": f, "reflexive": True}
X = []; G = {}
def add(id_, src, ex, page, lang, sent, tree, nom, gold, scenario=None, context=None, tests=None,
        pov=None, persp=None, note=''):
    e = {"id": id_, "source": src, "example": ex, "page": page, "language": lang, "sentence": sent,
         "tree": tree, "nominals": nom, "scenario": scenario or {"de_se": {}}, "context": context or {},
         "tests": tests or {}, "note": note}
    if pov is not None: e["pov"] = pov
    if persp is not None: e["persp"] = persp
    X.append(e); G[id_] = gold

HL, CP, NI, SU = "Huang & Liu 2001", "Chou & Phan 2026", "Nishigauchi 2014", "Sundaresan 2018"
EMB = lambda subj, rest: "[CP [IP %s %s]]" % (subj, rest)

# Huang & Liu (2001), ziji
add("HL2001_3a", HL, "(3a)", "ms. 2-3", "zh", "Zhangsan renwei Lisi hen ziji",
    "[IP [DP:i Zhangsan] [VP [V renwei] [CP [IP [DP:j Lisi] [VP [V hen] [DP:r ziji]]]]]]",
    {"i": P("Zhangsan"), "j": P("Lisi"), "r": R("ziji")}, {"i": "ok", "j": "ok"})
add("HL2001_3b", HL, "(3b)", "ms. 2-3", "zh", "Zhangsan song (gei) Lisi yi-zhang ziji-de xiangpian",
    "[IP [DP:i Zhangsan] [VP [V song] [PP [P gei] [DP:j Lisi]] [DP yi-zhang [DP:r ziji] de xiangpian]]]",
    {"i": P("Zhangsan"), "j": P("Lisi"), "r": R("ziji")}, {"i": "ok", "j": "*"})
add("HL2001_3c", HL, "(3c)", "ms. 2-3", "zh", "Zhangsan-de jiaoao hai-le ziji",
    "[IP [DP:m [DP:i Zhangsan] de jiaoao] [VP [V hai-le] [DP:r ziji]]]",
    {"i": P("Zhangsan"), "m": P("jiaoao", anim=False), "r": R("ziji")}, {"i": "ok"})
add("HL2001_3d", HL, "(3d)", "ms. 2-3", "zh", "Zhangsan renwei ni hen ziji",
    "[IP [DP:i Zhangsan] [VP [V renwei] [CP [IP [DP:j ni] [VP [V hen] [DP:r ziji]]]]]]",
    {"i": P("Zhangsan"), "j": P("ni", 2), "r": R("ziji")}, {"i": "*", "j": "ok"})
add("HL2001_8a", HL, "(8a)", "ms. 6", "zh", "Zhangsan gaosu wo Lisi hen ziji",
    "[IP [DP:i Zhangsan] [VP [V gaosu] [DP:j wo] [CP [IP [DP:k Lisi] [VP [V hen] [DP:r ziji]]]]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "k": P("Lisi"), "r": R("ziji")}, {"i": "*", "j": "*", "k": "ok"})
add("HL2001_8b", HL, "(8b)", "ms. 6", "zh", "Zhangsan dui wo shuo Lisi chang piping ziji",
    "[IP [DP:i Zhangsan] [VP [PP [P dui] [DP:j wo]] [V shuo] [CP [IP [DP:k Lisi] [VP chang [V piping] [DP:r ziji]]]]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "k": P("Lisi"), "r": R("ziji")}, {"i": "*", "j": "*", "k": "ok"})
add("HL2001_9", HL, "(9)", "ms. 6", "zh", "Lisi zhidao tamen chang piping ziji",
    "[IP [DP:i Lisi] [VP [V zhidao] [CP [IP [DP:j tamen] [VP chang [V piping] [DP:r ziji]]]]]]",
    {"i": P("Lisi"), "j": P("tamen", num="pl"), "r": R("ziji")}, {"i": "ok", "j": "ok"})
add("HL2001_10", HL, "(10)", "ms. 6", "zh", "tamen zhidao Lisi chang piping ziji",
    "[IP [DP:j tamen] [VP [V zhidao] [CP [IP [DP:i Lisi] [VP chang [V piping] [DP:r ziji]]]]]]",
    {"j": P("tamen", num="pl"), "i": P("Lisi"), "r": R("ziji")}, {"i": "ok", "j": "*"})
add("HL2001_11a", HL, "(11a)", "ms. 7", "zh", "Zhangsan danxin wo hui piping ziji",
    "[IP [DP:i Zhangsan] [VP [V danxin] [CP [IP [DP:j wo] [VP hui [V piping] [DP:r ziji]]]]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "r": R("ziji")}, {"i": "*", "j": "ok"}, note="wo/ni: wo version")
add("HL2001_11b", HL, "(11b)", "ms. 7", "zh", "wo danxin Zhangsan hui piping ziji",
    "[IP [DP:i wo] [VP [V danxin] [CP [IP [DP:j Zhangsan] [VP hui [V piping] [DP:r ziji]]]]]]",
    {"i": P("wo", 1), "j": P("Zhangsan"), "r": R("ziji")}, {"i": "?", "j": "ok"})
add("HL2001_11c", HL, "(11c)", "ms. 7", "zh", "ni danxin Zhangsan hui piping ziji ma?",
    "[IP [DP:i ni] [VP [V danxin] [CP [IP [DP:j Zhangsan] [VP hui [V piping] [DP:r ziji]]]]] ma]",
    {"i": P("ni", 2), "j": P("Zhangsan"), "r": R("ziji")}, {"i": "?", "j": "ok"})
add("HL2001_13", HL, "(13), (55)-(56)", "ms. 8, 26", "zh", "ZS renwei LS zhidao WW ba ziji-de shu song-gei-le ziji-de pengyou",
    "[IP [DP:i ZS] [VP [V renwei] [CP [IP [DP:j LS] [VP [V zhidao] [CP [IP [DP:k WW] [VP [PP [P ba] [DP [DP:r ziji] de shu]] [V song-gei-le] [DP [DP:r2 ziji] de pengyou]]]]]]]]]",
    {"i": P("ZS"), "j": P("LS"), "k": P("WW"), "r": R("ziji"), "r2": R("ziji")},
    {"k,k": "ok", "j,j": "ok", "i,i": "ok", "k,j": "ok", "k,i": "ok", "j,k": "ok", "i,k": "ok", "i,j": "*", "j,i": "*"},
    note="gold from H&L (56a-i): readings a-g available, h-i (two different LD antecedents) out")
add("HL2001_26", HL, "(26)", "ms. 12", "zh", "Zhangsan shuo Lisi piping-le ziji",
    "[IP [DP:i Zhangsan] [VP [V shuo] [CP [IP [DP:j Lisi] [VP [V piping-le] [DP:r ziji]]]]]]",
    {"i": P("Zhangsan"), "j": P("Lisi"), "r": R("ziji")}, {"i": "ok"})
add("HL2001_27", HL, "(27)", "ms. 12", "zh", "Zhangsan bu xihuan nage piping ziji de ren",
    "[IP [DP:i Zhangsan] [VP bu [V xihuan] [DP nage [CP [IP [DP:j e] [VP [V piping] [DP:r ziji]]] de] ren]]]",
    {"i": P("Zhangsan"), "j": P("e (= ren)"), "r": R("ziji")}, {"i": "ok", "j": "ok"})
add("HL2001_29", HL, "(29)", "ms. 12", "zh", "yinwei Lisi piping-le ziji, Zhangsan gandao hen shangxin",
    "[IP [CP [C yinwei] [IP [DP:j Lisi] [VP [V piping-le] [DP:r ziji]]]] [DP:i Zhangsan] [VP [V gandao] hen shangxin]]",
    {"i": P("Zhangsan"), "j": P("Lisi"), "r": R("ziji")}, {"i": "ok"})
add("HL2001_35b", HL, "(35b)", "ms. 16", "zh", "ziji-de xiaohai mei de jiang de xiaoxi shi Lisi hen shangxin",
    "[IP [DP:n [CP [IP [DP:c [DP:r ziji] de xiaohai] [VP mei [V de] jiang]]] de xiaoxi] [VP [V shǐ] [DP:i Lisi] hen shangxin]]",
    {"i": P("Lisi"), "c": P("xiaohai"), "n": P("xiaoxi", anim=False), "r": R("ziji")}, {"i": "ok"})
add("HL2001_35c", HL, "(35c)", "ms. 16", "zh", "Zhangsan lai kan ziji de shihou, Lisi zheng zai kan shu",
    "[IP [CP [IP [DP:j Zhangsan] [VP lai [V kan] [DP:r ziji]]] de [C shihou]] [DP:i Lisi] [VP zheng zai [V kan] shu]]",
    {"i": P("Lisi"), "j": P("Zhangsan"), "r": R("ziji")}, {"i": "?"})
add("HL2001_40", HL, "(40)", "ms. 19-20", "zh", "Zhangsan shuo pashou tou-le ziji-de pibao [non-de se scenario]",
    "[IP [DP:i Zhangsan] [VP [V shuo] [CP [IP [DP:j pashou] [VP [V tou-le] [DP [DP:r ziji] de pibao]]]]]]",
    {"i": P("Zhangsan"), "j": P("pashou"), "r": R("ziji")}, {"i": "*"},
    scenario={"de_se": {"i": False}}, note="scenario (H&L p. 19): Zhangsan reports a stolen purse without knowing it is his")
add("HL2001_40_dese", HL, "(40)", "ms. 19-20", "zh", "Zhangsan shuo pashou tou-le ziji-de pibao [de se]",
    "[IP [DP:i Zhangsan] [VP [V shuo] [CP [IP [DP:j pashou] [VP [V tou-le] [DP [DP:r ziji] de pibao]]]]]]",
    {"i": P("Zhangsan"), "j": P("pashou"), "r": R("ziji")}, {"i": "ok"},
    scenario={"de_se": {"i": True}}, note="H&L p. 19: (40) is well formed only under the de se interpretation")
add("HL2001_41a", HL, "(41a)", "ms. 20", "zh", "Zhangsan kuajiang ziji xia-le Lisi yi tiao",
    "[IP [IP [DP:j Zhangsan] [VP [V kuajiang] [DP:r ziji]]] [VP [V xia-le] [DP:i Lisi] yi tiao]]",
    {"i": P("Lisi"), "j": P("Zhangsan"), "r": R("ziji")}, {"i": "ok"})
add("HL2001_41b", HL, "(41b)", "ms. 20", "zh", "Zhangsan kuajiang Lisi xia-le ziji yi tiao",
    "[IP [IP [DP:j Zhangsan] [VP [V kuajiang] [DP:i Lisi]]] [VP [V xia-le] [DP:r ziji] yi tiao]]",
    {"i": P("Lisi"), "j": P("Zhangsan"), "r": R("ziji")}, {"i": "*"})
add("HL2001_43a", HL, "(43a)", "ms. 21", "zh", "Zhangsan kuajiang-le changchang piping ziji de naxie ren",
    "[IP [DP:i Zhangsan] [VP [V kuajiang-le] [DP [CP [IP [DP:j e] [VP changchang [V piping] [DP:r ziji]]] de] naxie ren]]]",
    {"i": P("Zhangsan"), "j": P("e (= ren)"), "r": R("ziji")}, {"i": "ok"})
add("HL2001_43b", HL, "(43b)", "ms. 21", "zh", "Zhangsan kuajiang-le houlai sha si ziji de naxie ren",
    "[IP [DP:i Zhangsan] [VP [V kuajiang-le] [DP [CP [IP [DP:j e] [VP houlai [V sha-si] [DP:r ziji]]] de] naxie ren]]]",
    {"i": P("Zhangsan"), "j": P("e (= ren)"), "r": R("ziji")}, {"i": "??"},
    scenario={"de_se": {}, "aware": {"i": False}}, note="aware=False: H&L p. 21, Zhangsan cannot know about the later killing")
add("HL2001_46", HL, "(46)", "ms. 22", "zh", "(dang) Lisi piping ziji de shihou, Zhangsan zheng zai kan shu",
    "[IP [CP [IP [DP:j Lisi] [VP [V piping] [DP:r ziji]]] de [C shihou]] [DP:i Zhangsan] [VP zheng zai [V kan] shu]]",
    {"i": P("Zhangsan"), "j": P("Lisi"), "r": R("ziji")}, {"i": "??"})
for n, (s_i, s_j, num_i, num_j, dist, g) in {
        "57": ("Lisi", "tamen", "sg", "pl", False, {"i": "ok", "j": "ok"}),
        "58": ("tamen", "Lisi", "pl", "sg", False, {"i": "*", "j": "ok"}),
        "59": ("tamen", "tamen", "pl", "pl", False, {"i": "*", "j": "ok"}),
        "60": ("tamen dou", "Lisi", "pl", "sg", True, {"i": "ok", "j": "ok"}),
        "61": ("tamen dou", "tamen", "pl", "pl", True, {"i": "ok", "j": "ok"})}.items():
    add("HL2001_" + n, HL, "(%s)" % n, "ms. 27", "zh", "%s shuo %s chang piping ziji" % (s_i, s_j),
        "[IP [DP:i %s] [VP [V shuo] [CP [IP [DP:j %s] [VP chang [V piping] [DP:r ziji]]]]]]" % (s_i.replace(' ', '_'), s_j),
        {"i": P(s_i, num=num_i, distributive=dist), "j": P(s_j, num=num_j), "r": R("ziji")}, g)
add("HL2001_66", HL, "(66)", "ms. 30", "zh", "Zhangsan gaosu wo ziji de fenshu",
    "[IP [DP:i Zhangsan] [VP [V gaosu] [DP:j wo] [DP [DP:r ziji] de fenshu]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "r": R("ziji")}, {"i": "ok"})
add("HL2001_73a", HL, "(73a)", "ms. 31", "zh", "Zhangsan gaosu wo ziji de erzi zui congming",
    "[IP [DP:i Zhangsan] [VP [V gaosu] [DP:j wo] [CP [IP [DP [DP:r ziji] de erzi] [VP zui [V congming]]]]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "r": R("ziji")}, {"i": "ok"})
add("HL2001_73b", HL, "(73b)", "ms. 31", "zh", "Zhangsan gaosu wo Lisi zui xihuan ziji de erzi",
    "[IP [DP:i Zhangsan] [VP [V gaosu] [DP:j wo] [CP [IP [DP:k Lisi] [VP zui [V xihuan] [DP [DP:r ziji] de erzi]]]]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "k": P("Lisi"), "r": R("ziji")}, {"i": "??"})
add("HL2001_73c", HL, "(73c)", "ms. 31", "zh", "Zhangsan yiwei wo zui xihuan ziji de erzi",
    "[IP [DP:i Zhangsan] [VP [V yiwei] [CP [IP [DP:j wo] [VP zui [V xihuan] [DP [DP:r ziji] de erzi]]]]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "r": R("ziji")}, {"i": "*"})
add("HL2001_74a", HL, "(74a)", "ms. 31", "zh", "Zhangsan dui wo shuo ziji piping-le Lisi",
    "[IP [DP:i Zhangsan] [VP [PP [P dui] [DP:j wo]] [V shuo] [CP [IP [DP:r ziji] [VP [V piping-le] [DP:k Lisi]]]]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "k": P("Lisi"), "r": R("ziji")}, {"i": "ok"})
add("HL2001_74b", HL, "(74b)", "ms. 31", "zh", "Zhangsan dui wo shuo Lisi piping-le ziji",
    "[IP [DP:i Zhangsan] [VP [PP [P dui] [DP:j wo]] [V shuo] [CP [IP [DP:k Lisi] [VP [V piping-le] [DP:r ziji]]]]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "k": P("Lisi"), "r": R("ziji")}, {"i": "??"})
add("HL2001_74c", HL, "(74c)", "ms. 31", "zh", "Zhangsan shuo wo piping-le ziji",
    "[IP [DP:i Zhangsan] [VP [V shuo] [CP [IP [DP:j wo] [VP [V piping-le] [DP:r ziji]]]]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "r": R("ziji")}, {"i": "*"})
add("HL2001_75a", HL, "(75a)", "ms. 32", "zh", "Zhangsan xiang wo tuijian ziji piping-le Lisi de nei-ben shu",
    "[IP [DP:i Zhangsan] [VP [PP [P xiang] [DP:j wo]] [V tuijian] [DP [CP [IP [DP:r ziji] [VP [V piping-le] [DP:k Lisi]]] de] nei-ben shu]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "k": P("Lisi"), "r": R("ziji")}, {"i": "ok"})
add("HL2001_75b", HL, "(75b)", "ms. 32", "zh", "Zhangsan xiang wo tuijian Lisi piping-le ziji de nei-ben shu",
    "[IP [DP:i Zhangsan] [VP [PP [P xiang] [DP:j wo]] [V tuijian] [DP [CP [IP [DP:k Lisi] [VP [V piping-le] [DP:r ziji]]] de] nei-ben shu]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "k": P("Lisi"), "r": R("ziji")}, {"i": "??"})
add("HL2001_75c", HL, "(75c)", "ms. 32", "zh", "Zhangsan zui xihuan wo piping-le ziji de nei-ben shu",
    "[IP [DP:i Zhangsan] [VP zui [V xihuan] [DP [CP [IP [DP:j wo] [VP [V piping-le] [DP:r ziji]]] de] nei-ben shu]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "r": R("ziji")}, {"i": "*"})
add("HL2001_77", HL, "(77)", "ms. 33", "zh", "Zhangsan de biaoqing gaosu wo ziji shi wugude",
    "[IP [DP:m [DP:i Zhangsan] de biaoqing] [VP [V gaosu] [DP:j wo] [CP [IP [DP:r ziji] [VP [V shi] wugude]]]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "m": P("biaoqing", anim=False), "r": R("ziji")}, {"i": "ok", "j": "*"})
add("HL2001_78", HL, "(78)", "ms. 33", "zh", "Zhangsan de xin gen wo tandao-le ziji",
    "[IP [DP:m [DP:i Zhangsan] de xin] [VP [PP [P gen] [DP:j wo]] [V tandao-le] [DP:r ziji]]]",
    {"i": P("Zhangsan"), "j": P("wo", 1), "m": P("xin", anim=False), "r": R("ziji")}, {"i": "ok"})
add("HL2001_79", HL, "(79)", "ms. 33", "zh", "Zhangsan de shibai biaoshi tamen dui ziji mei xinxin",
    "[IP [DP:m [DP:i Zhangsan] de shibai] [VP [V biaoshi] [CP [IP [DP:j tamen] [VP [PP [P dui] [DP:r ziji]] mei [V xinxin]]]]]]",
    {"i": P("Zhangsan"), "j": P("tamen", num="pl"), "m": P("shibai", anim=False), "r": R("ziji")}, {"i": "*"})
add("HL2001_fn18", HL, "fn. 18 (i)", "ms. 51 and 52", "zh", "Zhangsan de baogao biaoshi tamen dui ziji mei xinxin",
    "[IP [DP:m [DP:i Zhangsan] de baogao] [VP [V biaoshi] [CP [IP [DP:j tamen] [VP [PP [P dui] [DP:r ziji]] mei [V xinxin]]]]]]",
    {"i": P("Zhangsan"), "j": P("tamen", num="pl"), "m": P("baogao", anim=False), "r": R("ziji")}, {"i": "ok"})

# Chou & Phan (2025), mình (+ ziji)
V_EMB = lambda s, v, extra='': "[CP [IP %s [VP %s [V %s] [PP [P cho] [DP:r mình]]]]]" % (s, extra, v)
add("CP2026_1", CP, "(1)", 2, "vi", "Tân bầu cho mình",
    "[IP [DP:i Tân] [VP [V bầu] [PP [P cho] [DP:r mình]]]]", {"i": P("Tân"), "r": R("mình")}, {"i": "ok"})
add("CP2026_2", CP, "(2)", 2, "vi", "Nguyên nghĩ là Tân không nên bầu cho mình",
    "[IP [DP:i Nguyên] [VP [V nghĩ] [CP là [IP [DP:j Tân] [VP không nên [V bầu] [PP [P cho] [DP:r mình]]]]]]]",
    {"i": P("Nguyên"), "j": P("Tân"), "r": R("mình")}, {"i": "ok", "j": "ok"})
add("CP2026_3", CP, "(3)", 2, "vi", "Ginny nói với Luna về mình",
    "[IP [DP:i Ginny] [VP [V nói] [PP [P với] [DP:j Luna]] [PP [P về] [DP:r mình]]]]",
    {"i": P("Ginny"), "j": P("Luna"), "r": R("mình")}, {"i": "ok", "j": "*"})
add("CP2026_4a", CP, "(4a)", 3, "vi", "Ginny bảo Luna là Mai bầu cho mình",
    "[IP [DP:i Ginny] [VP [V bảo] [DP:j Luna] [CP là [IP [DP:k Mai] [VP [V bầu] [PP [P cho] [DP:r mình]]]]]]]",
    {"i": P("Ginny"), "j": P("Luna"), "k": P("Mai"), "r": R("mình")}, {"i": "ok", "j": "*", "k": "ok"})
add("CP2026_4b", CP, "(4b)", 3, "vi", "Ginny nghe từ Luna là Mai bầu cho mình",
    "[IP [DP:i Ginny] [VP [V nghe] [PP [P từ] [DP:j Luna]] [CP là [IP [DP:k Mai] [VP [V bầu] [PP [P cho] [DP:r mình]]]]]]]",
    {"i": P("Ginny"), "j": P("Luna"), "k": P("Mai"), "r": R("mình")}, {"i": "ok", "j": "*", "k": "ok"})
add("CP2026_5", CP, "(5)", 3, "vi", "Mẹ của Ginny nói với Luna về mình",
    "[IP [DP:i [N Mẹ] [P của] [DP:j Ginny]] [VP [V nói] [PP [P với] [DP:k Luna]] [PP [P về] [DP:r mình]]]]",
    {"i": P("mẹ của Ginny"), "j": P("Ginny"), "k": P("Luna"), "r": R("mình")}, {"i": "ok", "j": "*", "k": "*"})
add("CP2026_6a", CP, "(6a)", 3, "vi", "Việc Nguyên không hài lòng với mình làm Nam buồn",
    "[IP [CP [IP [DP:x Nguyên] [VP không [V hài_lòng] [PP [P với] [DP:r mình]]]]] [VP [V làm] [DP:i Nam] buồn]]",
    {"x": P("Nguyên"), "i": P("Nam"), "r": R("mình")}, {"i": "ok"},
    tests={"empathy_locus": ["i"]}, note="empathy test: C&P (39) thân mến test; epithet test (29b)")
add("CP2026_6b", CP, "(6b)", 3, "vi", "Khi Mai đến thăm mình, Nam đang lau nhà",
    "[IP [CP [C khi] [IP [DP:j Mai] [VP đến [V thăm] [DP:r mình]]]] [DP:i Nam] [VP đang [V lau] nhà]]",
    {"i": P("Nam"), "j": P("Mai"), "r": R("mình")}, {"i": "ok"},
    tests={"empathy_locus": ["i"]}, note="empathy test: C&P (35)")
add("CP2026_7a", CP, "(7a)", 4, "zh", "Ginny de baogao hai-le ziji",
    "[IP [DP:m [DP:i Ginny] de baogao] [VP [V hai-le] [DP:r ziji]]]",
    {"i": P("Ginny"), "m": P("baogao", anim=False), "r": R("ziji")}, {"i": "ok"})
add("CP2026_7b", CP, "(7b)", 4, "zh", "Ginny de baogao biaoshi ziji shi wugude",
    "[IP [DP:m [DP:i Ginny] de baogao] [VP [V biaoshi] [CP [IP [DP:r ziji] [VP [V shi] wugude]]]]]",
    {"i": P("Ginny"), "m": P("baogao", anim=False), "r": R("ziji")}, {"i": "ok"})
add("CP2026_7c", CP, "(7c)", 4, "zh", "Ginny de baogao biaoshi Lisi hai-le ziji",
    "[IP [DP:m [DP:i Ginny] de baogao] [VP [V biaoshi] [CP [IP [DP:j Lisi] [VP [V hai-le] [DP:r ziji]]]]]]",
    {"i": P("Ginny"), "j": P("Lisi"), "m": P("baogao", anim=False), "r": R("ziji")}, {"i": "ok"})
add("CP2026_8a", CP, "(8a)", 4, "vi", "Bức thư của Ginny đã hại mình",
    "[IP [DP:m [N Bức_thư] [P của] [DP:i Ginny]] [VP đã [V hại] [DP:r mình]]]",
    {"i": P("Ginny"), "m": P("bức thư", anim=False), "r": R("mình")}, {"i": "*"})
add("CP2026_8b", CP, "(8b)", 4, "vi", "Bức thư của Ginny chứng tỏ là mình vô tội",
    "[IP [DP:m [N Bức_thư] [P của] [DP:i Ginny]] [VP [V chứng_tỏ] [CP là [IP [DP:r mình] [VP vô_tội]]]]]",
    {"i": P("Ginny"), "m": P("bức thư", anim=False), "r": R("mình")}, {"i": "*"})
add("CP2026_8c", CP, "(8c)", 4, "vi", "Bức thư của Ginny chứng tỏ Luna là người đã hại mình",
    "[IP [DP:m [N Bức_thư] [P của] [DP:i Ginny]] [VP [V chứng_tỏ] [CP [IP [DP:j Luna] [VP là người đã [V hại] [DP:r mình]]]]]]",
    {"i": P("Ginny"), "j": P("Luna"), "m": P("bức thư", anim=False), "r": R("mình")}, {"i": "*"})
for n, pr, per in (("9a", "tao", 1), ("9b", "mày", 2)):
    add("CP2026_" + n, CP, "(%s)" % n, 6, "vi", "Nguyên nghĩ %s không nên bầu cho mình" % pr,
        "[IP [DP:i Nguyên] [VP [V nghĩ] [CP [IP [DP:j %s] [VP không nên [V bầu] [PP [P cho] [DP:r mình]]]]]]]" % pr,
        {"i": P("Nguyên"), "j": P(pr, per), "r": R("mình")}, {"i": "*", "j": "ok"})
add("CP2026_10a", CP, "(10a)", 7, "zh", "Akiu zhidao Lisi bu xihuan ziji",
    "[IP [DP:i Akiu] [VP [V zhidao] [CP [IP [DP:j Lisi] [VP bu [V xihuan] [DP:r ziji]]]]]]",
    {"i": P("Akiu"), "j": P("Lisi"), "r": R("ziji")}, {"i": "ok", "j": "ok"})
add("CP2026_10b", CP, "(10b)", 7, "zh", "Akiu zhidao wo bu xihuan ziji",
    "[IP [DP:i Akiu] [VP [V zhidao] [CP [IP [DP:j wo] [VP bu [V xihuan] [DP:r ziji]]]]]]",
    {"i": P("Akiu"), "j": P("wo", 1), "r": R("ziji")}, {"i": "*", "j": "ok"})
for n, ob, per, v in (("11a", "Tân", 3, "nói"), ("11b", "tao", 1, "nói"), ("55a", "tao", 1, "thuyết_phục")):
    vv = "[V nói] [PP [P với] [DP:j %s]]" % ob if v == "nói" else "[V thuyết_phục] [DP:j %s]" % ob
    add("CP2026_" + n, CP, "(%s)" % n, 7 if n != "55a" else 21, "vi", "Nguyên %s %s Bình đã bầu cho mình" % (v.replace('_', ' ') + (' với' if v == 'nói' else ''), ob),
        "[IP [DP:i Nguyên] [VP %s [CP [IP [DP:k Bình] [VP đã [V bầu] [PP [P cho] [DP:r mình]]]]]]]" % vv,
        {"i": P("Nguyên"), "j": P(ob, per), "k": P("Bình"), "r": R("mình")}, {"i": "ok", "j": "*", "k": "ok"})
for n, ob, per in (("12a", "Lisi", 3), ("12b", "wo", 1)):
    add("CP2026_" + n, CP, "(%s)" % n, 7, "zh", "Akiu gaosu %s Bier chang piping ziji" % ob,
        "[IP [DP:i Akiu] [VP [V gaosu] [DP:j %s] [CP [IP [DP:k Bier] [VP chang [V piping] [DP:r ziji]]]]]]" % ob,
        {"i": P("Akiu"), "j": P(ob, per), "k": P("Bier"), "r": R("ziji")},
        {"i": "ok" if per == 3 else "*", "j": "*", "k": "ok"})
add("CP2026_14", CP, "(14)", 8, "vi", "John nghĩ tao tin Nguyên đã bầu cho mình",
    "[IP [DP:i John] [VP [V nghĩ] [CP [IP [DP:j tao] [VP [V tin] [CP [IP [DP:k Nguyên] [VP đã [V bầu] [PP [P cho] [DP:r mình]]]]]]]]]]",
    {"i": P("John"), "j": P("tao", 1), "k": P("Nguyên"), "r": R("mình")}, {"i": "*", "j": "ok", "k": "ok"})
for n, ps, per in (("15a", "Lisi", 3), ("15b", "wo", 1)):
    add("CP2026_" + n, CP, "(%s)" % n, 9, "zh", "Akiu renwei %s de mama hai-le ziji" % ps,
        "[IP [DP:i Akiu] [VP [V renwei] [CP [IP [DP:j [DP:k %s] de mama] [VP [V hai-le] [DP:r ziji]]]]]]" % ps,
        {"i": P("Akiu"), "j": P(ps + " de mama"), "k": P(ps, per), "r": R("ziji")},
        {"i": "ok" if per == 3 else "*", "j": "ok", "k": "*"})
for n, ps, per in (("16a", "Nam", 3), ("16b", "tao", 1)):
    add("CP2026_" + n, CP, "(%s)" % n, 9, "vi", "Nguyên nghĩ là mẹ của %s sẽ bầu cho mình" % ps,
        "[IP [DP:i Nguyên] [VP [V nghĩ] [CP là [IP [DP:j [N mẹ] [P của] [DP:k %s]] [VP sẽ [V bầu] [PP [P cho] [DP:r mình]]]]]]]" % ps,
        {"i": P("Nguyên"), "j": P("mẹ của " + ps), "k": P(ps, per), "r": R("mình")},
        {"i": "ok" if per == 3 else "%", "j": "ok", "k": "*"})
for suf, ds, g in (("dese", True, "ok"), ("nondese", False, "*")):
    add("CP2026_19_" + suf, CP, "(19)", 11, "vi", "Nguyên nói kẻ móc túi đã trộm ví của mình [%s]" % ("de se" if ds else "non-de se scenario"),
        "[IP [DP:i Nguyên] [VP [V nói] [CP [IP [DP:j kẻ_móc_túi] [VP đã [V trộm] [DP ví [P của] [DP:r mình]]]]]]]",
        {"i": P("Nguyên"), "j": P("kẻ móc túi"), "r": R("mình")}, {"i": g},
        scenario={"de_se": {"i": ds}}, note="C&P p. 11: (19) is de se only" + ("" if ds else "; scenario: Nguyên does not recognise his own wallet"))
add("CP2026_fn8", CP, "fn. 8 (i)", 11, "vi", "Trái Đất tự quay quanh mình",
    "[IP [DP:i Trái_Đất] [VP tự [V quay] [PP [P quanh] [DP:r mình]]]]",
    {"i": P("Trái Đất", anim=False), "r": R("mình")}, {"i": "ok"})
add("CP2026_21b", CP, "(21b)", 12, "vi", "Máy ATM không cho phép người dùng rút tiền từ mình",
    "[IP [DP:i máy_ATM] [VP không [V cho_phép] [DP:j người_dùng] [IP [DP:p PRO] [VP [V rút] tiền [PP [P từ] [DP:r mình]]]]]]",
    {"i": P("máy ATM", anim=False), "j": P("người dùng"), "p": P("PRO", coref="j"), "r": R("mình")}, {"i": "*"})
add("CP2026_fn22", CP, "fn. 22 (ii)", 36, "vi", "Ginny kể với Luna là mình đã giành được huy chương vàng năm 1990 [non-de se]",
    "[IP [DP:i Ginny] [VP [V kể] [PP [P với] [DP:j Luna]] [CP là [IP [DP:r mình] [VP đã [V giành_được] huy_chương_vàng năm_1990]]]]]",
    {"i": P("Ginny"), "j": P("Luna"), "r": R("mình")}, {"i": "#"},
    scenario={"de_se": {"i": False}}, note="scenario fn. 22 (i): Ginny forgot she was the 1990 champion")
add("CP2026_31", CP, "(31)", 14, "vi", "Zhangsan không thích những người phê bình mình",
    "[IP [DP:i Zhangsan] [VP không [V thích] [DP những người [CP [IP [DP:j e] [VP [V phê_bình] [DP:r mình]]]]]]]",
    {"i": P("Zhangsan"), "j": P("e (= người)"), "r": R("mình")}, {"i": "ok"},
    scenario={"de_se": {"i": False}}, tests={"empathy_locus": ["i"]},
    note="diving scenario (non-de se); empathy test: C&P (36)")
add("CP2026_32", CP, "(32)", 15, "vi", "Zhangsan đã không gặp lại người đã cứu mạng mình",
    "[IP [DP:i Zhangsan] [VP đã không [V gặp] lại [DP người [CP [IP [DP:j e] [VP đã [V cứu] [DP mạng [DP:r mình]]]]]]]]",
    {"i": P("Zhangsan"), "j": P("e (= người)"), "r": R("mình")}, {"i": "ok"},
    scenario={"de_se": {"i": False}}, tests={"empathy_locus": ["i"]},
    note="fire scenario (non-de se); empathy test: C&P (37)")
add("CP2026_42a", CP, "(42a)", 17, "vi", "Từ nơi của Tân, Nguyên nghe nói Bình không bầu cho mình",
    "[IP [PP [P từ_nơi_của] [DP:j Tân]] [DP:i Nguyên] [VP [V nghe_nói] [CP [IP [DP:k Bình] [VP không [V bầu] [PP [P cho] [DP:r mình]]]]]]]",
    {"i": P("Nguyên"), "j": P("Tân"), "k": P("Bình"), "r": R("mình")}, {"i": "ok", "j": "*", "k": "ok"},
    tests={"empathy_locus": ["i", "j", "k"]}, note="empathy test: C&P (42b) — all three can be empathy loci")
add("CP2026_44", CP, "(44)", 18, "vi", "Nguyên nói với Tân là Bình muốn gặp mình",
    "[IP [DP:i Nguyên] [VP [V nói] [PP [P với] [DP:j Tân]] [CP là [IP [DP:k Bình] [VP muốn [V gặp] [DP:r mình]]]]]]",
    {"i": P("Nguyên"), "j": P("Tân"), "k": P("Bình"), "r": R("mình")}, {"i": "ok", "j": "*", "k": "ok"},
    tests={"empathy_locus": ["i", "j", "k"]}, note="empathy test: C&P (43)")
add("CP2026_59", CP, "(58)-(59)", 23, "vi", "[Nguyên nghĩ gì?] Nguyên nghĩ tao không nên bầu cho mình",
    "[IP [DP:i Nguyên] [VP [V nghĩ] [CP [IP [DP:j tao] [VP không nên [V bầu] [PP [P cho] [DP:r mình]]]]]]]",
    {"i": P("Nguyên"), "j": P("tao", 1), "r": R("mình")}, {"i": "ok", "j": "ok"},
    context={"preceding": "Nguyên nghĩ gì? 'What does Nguyên think?'", "topic": "i"})
add("CP2026_61", CP, "(61)", 24, "vi", "Nguyên phản đối vì nó nghĩ tao không nên bầu cho mình",
    "[IP [DP:m Nguyên] [VP [V phản_đối] [CP [C vì] [IP [DP:i nó] [VP [V nghĩ] [CP [IP [DP:j tao] [VP không nên [V bầu] [PP [P cho] [DP:r mình]]]]]]]]]]",
    {"m": P("Nguyên", coref="i"), "i": P("nó (= Nguyên)"), "j": P("tao", 1), "r": R("mình")}, {"i": "ok"})
add("CP2026_64", CP, "(64)", 25, "vi", "[Nguyên nghĩ bả sẽ bầu cho ai?] Nguyên nghĩ mẹ của tao sẽ bầu cho mình",
    "[IP [DP:i Nguyên] [VP [V nghĩ] [CP [IP [DP:j [N mẹ] [P của] [DP:k tao]] [VP sẽ [V bầu] [PP [P cho] [DP:r mình]]]]]]]",
    {"i": P("Nguyên"), "j": P("mẹ của tao"), "k": P("tao", 1), "r": R("mình")}, {"i": "ok", "j": "ok", "k": "*"},
    context={"preceding": "Nguyên nghĩ bả sẽ bầu cho ai?", "topic": "i"}, note="topic: C&P (65b) T-EH favours Nguyên")
add("CP2026_67", CP, "(66)-(67)", 26, "zh", "[Lisi zenme xiang?] Lisi renwei wo bu gai piping ziji",
    "[IP [DP:i Lisi] [VP [V renwei] [CP [IP [DP:j wo] [VP bu gai [V piping] [DP:r ziji]]]]]]",
    {"i": P("Lisi"), "j": P("wo", 1), "r": R("ziji")}, {"i": "*", "j": "ok"},
    context={"preceding": "Lisi zenme xiang? 'What does Lisi think?'", "topic": "i"})
add("CP2026_68", CP, "(68)", 26, "zh", "Lisi bu kaixin yinwei ta renwei wo bu gai piping ziji",
    "[IP [DP:m Lisi] [VP bu [V kaixin] [CP [C yinwei] [IP [DP:i ta] [VP [V renwei] [CP [IP [DP:j wo] [VP bu gai [V piping] [DP:r ziji]]]]]]]]]",
    {"m": P("Lisi", coref="i"), "i": P("ta (= Lisi)"), "j": P("wo", 1), "r": R("ziji")}, {"i": "*", "j": "ok"})
add("CP2026_69a", CP, "(69a)", 27, "zh", "Akiu renwei ☞ta bu xihuan ziji",
    "[IP [DP:i Akiu] [VP [V renwei] [CP [IP [DP:j ta] [VP bu [V xihuan] [DP:r ziji]]]]]]",
    {"i": P("Akiu"), "j": P("ta", deic=True), "r": R("ziji")}, {"i": "*", "j": "ok"})
add("CP2026_69b", CP, "(69b)", 27, "vi", "Tân nghĩ ☞anh ấy đã trách mình",
    "[IP [DP:i Tân] [VP [V nghĩ] [CP [IP [DP:j anh_ấy] [VP đã [V trách] [DP:r mình]]]]]]",
    {"i": P("Tân"), "j": P("anh ấy", deic=True), "r": R("mình")}, {"i": "ok", "j": "ok"})
add("CP2026_76", CP, "(76)", 31, "vi", "Tân tưởng Nguyên biết Nam bầu cho mình",
    "[IP [DP:i Tân] [VP [V tưởng] [CP [IP [DP:j Nguyên] [VP [V biết] [CP [IP [DP:k Nam] [VP [V bầu] [PP [P cho] [DP:r mình]]]]]]]]]]",
    {"i": P("Tân"), "j": P("Nguyên"), "k": P("Nam"), "r": R("mình")}, {"i": "ok", "j": "ok", "k": "ok"})
add("CP2026_78b", CP, "(78b)", 32, "vi", "Mai thấy Nam đặt một bông hồng bên cạnh mình",
    "[IP [DP:i Mai] [VP [V thấy] [IP [DP:j Nam] [VP [V đặt] một bông hồng [PP [P bên_cạnh] [DP:r mình]]]]]]",
    {"i": P("Mai"), "j": P("Nam"), "r": R("mình")}, {"i": "ok", "j": "ok", "i+j": "*"})
add("CP2026_78c", CP, "(78c)", 32, "vi", "Mai bảo Nam rằng Hằng yêu mình",
    "[IP [DP:i Mai] [VP [V bảo] [DP:j Nam] [CP rằng [IP [DP:k Hằng] [VP [V yêu] [DP:r mình]]]]]]",
    {"i": P("Mai"), "j": P("Nam"), "k": P("Hằng"), "r": R("mình")}, {"i": "ok", "j": "*", "i+j": "*"})
add("CP2026_81", CP, "(81)", 34, "vi", "Nguyên nghĩ Tân không nên bầu cho mình",
    "[IP [DP:i Nguyên] [VP [V nghĩ] [CP [IP [DP:j Tân] [VP không nên [V bầu] [PP [P cho] [DP:r mình]]]]]]]",
    {"i": P("Nguyên"), "j": P("Tân"), "r": R("mình")}, {"i": "ok", "j": "ok", "sp": "ok"})
add("CP2026_86", CP, "(86)", 37, "vi", "Nguyên nghĩ là mình không nên bầu cho mình",
    "[IP [DP:i Nguyên] [VP [V nghĩ] [CP là [IP [DP:r mình] [VP không nên [V bầu] [PP [P cho] [DP:r2 mình]]]]]]]",
    {"i": P("Nguyên"), "r": R("mình"), "r2": R("mình")}, {"sp,sp": "ok", "i,i": "ok", "sp,i": "*", "i,sp": "*"})
add("CP2026_88", CP, "(88)", 38, "vi", "Nguyên thuyết phục mình là Bình không nên bầu cho mình",
    "[IP [DP:i Nguyên] [VP [V thuyết_phục] [DP:r mình] [CP là [IP [DP:k Bình] [VP không nên [V bầu] [PP [P cho] [DP:r2 mình]]]]]]]",
    {"i": P("Nguyên"), "k": P("Bình"), "r": R("mình"), "r2": R("mình")}, {"i,i": "ok", "sp,sp": "ok", "i,sp": "ok", "sp,i": "ok"})
add("CP2026_89", CP, "(89)", 38, "vi", "Nguyên thuyết phục mình là mình không nên bầu cho Bình",
    "[IP [DP:i Nguyên] [VP [V thuyết_phục] [DP:r mình] [CP là [IP [DP:r2 mình] [VP không nên [V bầu] [PP [P cho] [DP:k Bình]]]]]]]",
    {"i": P("Nguyên"), "k": P("Bình"), "r": R("mình"), "r2": R("mình")}, {"i,i": "ok", "sp,sp": "ok", "i,sp": "ok", "sp,i": "ok"})

# Nishigauchi (2014), zibun
def JA(id_, ex, page, sent, tree, nom, gold, head, aware=None, note=''):
    add(id_, NI, ex, page, "ja", sent, tree, nom, gold, pov={"head": head},
        scenario={"de_se": {}, "aware": aware or {}}, note=note)
JA("N2014_3", "(3)", 159, "Taro-ga zibun-o home-ta",
   "[IP [DP:i Taro] [VP [DP:r zibun] [V home] -ta]]", {"i": P("Taro"), "r": R("zibun")}, {"i": "ok"}, None)
for n, c, g in (("12a", "toki", "*"), ("12b", "node", "ok")):
    JA("N2014_" + n, "(%s)" % n, 162, "Mari-ga zibun-ni mizu-o kake-ta %s, Takasi-wa zubu-nure-ni nat-ta" % c,
       "[IP [CP [IP [DP:j Mari] [VP [DP:r zibun] mizu [V kake] -ta]] [C %s]] [DP:i Takasi] [VP [V zubu-nure-ni_nat] -ta]]" % c,
       {"i": P("Takasi"), "j": P("Mari"), "r": R("zibun")}, {"i": g}, None)
for n, head, pred, aw, g in (("24", "Evid", "huan-ni_nat", True, "ok"), ("25", "Evid", "gussuri_nemut", False, "*"),
                             ("26", "Benef", "gussuri_nemut", False, "ok")):
    v = "erab-i_soo-ni_nat" if head == "Evid" else "eran-de_kure"
    JA("N2014_" + n, "(%s)" % n, 166, "Iinkai-ga zibun-o %s-ta toki, Takasi-wa %s" % (v, pred),
       "[IP [CP [IP [DP:c Iinkai] [VP [DP:r zibun] [V %s] -ta]] [C toki]] [DP:i Takasi] [VP [V %s] -ta]]" % (v, pred),
       {"i": P("Takasi"), "c": P("iinkai", anim=False), "r": R("zibun")}, {"i": g}, head, {"i": aw},
       note="aware: from the matrix predicate (worried = aware; fast asleep = unaware), N (24)-(26)")
for n, pred, aw, g in (("71a", "gussuri_nemut", False, "*"), ("71b", "hidoku_odoroi", True, "ok")):
    JA("N2014_" + n, "(%s)" % n, 188, "Minna-ga zibun-o home-te simaw-ta toki, Takasi-wa %s" % pred,
       "[IP [CP [IP [DP:c Minna] [VP [DP:r zibun] [V home-te_simaw] -ta]] [C toki]] [DP:i Takasi] [VP [V %s] -ta]]" % pred,
       {"i": P("Takasi"), "c": P("minna", num="pl"), "r": R("zibun")}, {"i": g}, "Eval", {"i": aw},
       note="aware: from the matrix predicate (surprised = aware; asleep = unaware)")
for n, v, pred, head, g in (("79", "in'yoo-sita", "utyooten-ni_si-ta", None, "ok"),
                            ("80", "in'yoo-sita", "yuumei-ni_si-ta", None, "*"),
                            ("81", "in'yoo-site_kure-ta", "yuumei-ni_si-ta", "Benef", "ok")):
    JA("N2014_" + n, "(%s)" % n, 190, "C Kyoozyu-ga zibun-o %s koto-ga Takasi-o %s" % (v, pred),
       "[IP [CP [IP [DP:c C_Kyoozyu] [VP [DP:r zibun] [V %s]]] koto] [VP [DP:i Takasi] [V %s]]]" % (v, pred),
       {"i": P("Takasi"), "c": P("C Kyoozyu"), "r": R("zibun")}, {"i": g}, head)
for n, v, head, g in (("87a", "mukae-ni_ki-te_kure-ru", "Benef", {"i": "ok", "j": "ok"}),
                      ("87b", "suisen-si_soo-na", "Evid", {"i": "ok", "j": "*"})):
    JA("N2014_" + n, "(%s)" % n, 193, "Sensei-ga Mari-ni kootyoo-ga zibun-o %s koto-o tutae-ta" % v,
       "[IP [DP:i Sensei] [VP [DP:j Mari] [DP [CP [IP [DP:k kootyoo] [VP [DP:r zibun] [V %s]]] koto]] [V tutae] -ta]]" % v,
       {"i": P("Sensei"), "j": P("Mari"), "k": P("kootyoo"), "r": R("zibun")}, g, head)
for n, s, sp, giver, gp, v, head, g in (
        ("99", "Taroo", 3, "Mari", 3, "kasi-ta", None, "*"),
        ("100", "Taroo", 3, "Mari", 3, "kasi-te_kure-ta", "Benef", "ok"),
        ("101", "Taroo", 3, "boku", 1, "kasi-te_kure-ta", "Benef", "*"),
        ("101'", "Boku", 1, "Taro", 3, "kasi-te_kure-ta", "Benef", "ok")):
    JA("N2014_" + n.replace("'", "p"), "(%s)" % n, 198, "%s-wa %s-ga zibun-ni %s o-kane-o nakusi-ta rasii" % (s, giver, v),
       "[IP [DP:i %s] [VP [DP [CP [IP [DP:j %s] [VP [DP:r zibun] [V %s]]]] o-kane] [V nakusi] -ta] rasii]" % (s, giver, v),
       {"i": P(s, sp), "j": P(giver, gp), "r": R("zibun")}, {"i": g}, head)

# Sundaresan (2018), taan
def TA(id_, ex, page, sent, tree, nom, gold, persp=None, note=''):
    add(id_, SU, ex, page, "ta", sent, tree, nom, gold, persp=persp or {}, note=note)
TA("S2018_34", "(34)", 11, "Raman tann-æ paar-tt-aan",
   "[IP [DP:i Raman] [VP [DP:r tann-æ] [V paar] -tt-aan]]", {"i": P("Raman", gender="m"), "r": R("taan")}, {"i": "*"})
TA("S2018_14a", "(14a)", 7, "Naan Seetha tann-æ paar-tt-aaɭ-ŭnnŭ so-nn-een",
   "[IP [DP:a Naan] [VP [CP [IP [DP:i Seetha] [VP [DP:r tann-æ] [V paar] -tt-aaɭ]] ŭnnŭ] [V so-nn] -een]]",
   {"a": P("naan", 1), "i": P("Seetha", gender="f"), "r": R("taan")}, {"a": "*"})
TA("S2018_54", "(54)", 20, "Naan taan school-ŭkkŭ poo-r-een-nnŭ so-nn-een",
   "[IP [DP:i Naan] [VP [CP [IP [DP:r taan] [VP school-ŭkkŭ [V poo] -r-een]] nnŭ] [V so-nn] -een]]",
   {"i": P("naan", 1), "r": R("taan")}, {"i": "*"}, persp={"agr": "1sg"})
TA("S2018_28", "(28)", 10, "Raman-ŭkkŭ taan ʤejčč-æ višijam-ee teri-jaadŭ",
   "[IP [DP:i Raman-ŭkkŭ] [VP [DP [GerP [DP:r taan] [VP [V ʤej] -čč-æ]] višijam-ee] [V teri] -jaadŭ]]",
   {"i": P("Raman", gender="m"), "r": R("taan")}, {"i": "ok"})
for n, agr, g in (("38", "3fsg", {"i": "ok", "j": "*", "k": "*"}), ("39", "3msg", {"i": "*", "j": "ok", "k": "*"})):
    TA("S2018_" + n, "(%s)" % n, 12, "Avaɭ avan taan paris-æ tookkapoo-gir-%s-nnŭ namb-in-aan-ŭnnŭ pasaŋ-gaɭ-kiʈʈæ kaaʈʈ-in-aaɭ" % ("aaɭ" if agr == "3fsg" else "aan"),
       "[IP [DP:i Avaɭ] [VP [CP [IP [DP:j avan] [VP [CP [IP [DP:r taan] [VP paris-æ [V tookkapoo] -gir]] nnŭ] [V namb] -in-aan]] ŭnnŭ] [DP:k pasaŋ-gaɭ-kiʈʈæ] [V kaaʈʈ] -in-aaɭ]]",
       {"i": P("avaɭ", gender="f"), "j": P("avan", gender="m"), "k": P("pasaŋ-gaɭ", num="pl", gender="m"), "r": R("taan")}, g,
       persp={"agr": agr, "holders": ["i"]}, note="holders: scenario (37), Maya (= she) shows her sons; agr = verb agreement on lose.go")
TA("S2018_42", "(42)", 13, "Raman taan viiʈʈ-ŭkkŭ tanijaa poo-r-een-nnŭ so-nn-aan",
   "[IP [DP:i Raman] [VP [CP [IP [DP:r taan] [VP viiʈʈ-ŭkkŭ tanijaa [V poo] -r-een]] nnŭ] [V so-nn] -aan]]",
   {"i": P("Raman", gender="m"), "r": R("taan")}, {"i": "ok"}, persp={"agr": "1sg"})

here = os.path.dirname(os.path.abspath(__file__))
json.dump(X, open(os.path.join(here, 'inputs.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
json.dump(G, open(os.path.join(here, 'gold.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print(len(X), 'examples,', sum(len(g) for g in G.values()), 'judged readings')
