"""Share card (issue #5): a small image with a few headline figures of a month or year report.

The figures come from the report documents that are already there; nothing new is collected. Python prepares the
numbers as display text in the report language, the page draws the card on a <canvas> (Canvas 2D, no server
round trip) and shows it as a data: image the viewer can save. Only aggregate figures are offered: no home name,
location, room or device names.
"""
from __future__ import annotations

import html
import json
from collections.abc import Callable

from .i18n import Lang

# Figures a viewer can switch on or off, in the order of the chips.
FIGS = ("used", "gas", "water", "own", "cost", "sun", "temp", "chart")


def _water(L: Lang, docs: list[dict]) -> dict | None:
    """Water as an amount per day: a yearly total in m³ means little to most people."""
    amount = days = 0.0
    unit = None
    for d in docs:
        w = d.get("water")
        if not w or not w.get("amount") or not w.get("per_day"):
            continue
        unit = w["unit"]
        amount += w["amount"]
        days += w["amount"] / w["per_day"]
    if not unit or not days:
        return None
    per_day = amount / days
    if unit in ("L", "m³"):
        return {"v": L.num(per_day * (1000 if unit == "m³" else 1)), "l": L("c_water_l")}
    if unit in ("gal", "ft³"):
        return {"v": L.num(per_day * (7.48052 if unit == "ft³" else 1)), "l": L("c_water_gal")}
    return None


def _gas(L: Lang, docs: list[dict]) -> dict | None:
    vals = [d["gas"] for d in docs if d.get("gas") and d["gas"].get("amount") is not None]
    if not vals:
        return None
    u = vals[0]["unit"]
    total = sum(v["amount"] for v in vals if v["unit"] == u)
    return {"v": L.num(total), "l": L("c_gas", u=u), "hl": L("c_gas_hero", u=u), "u": u}


def _best(values: list[float | None], label: Callable[[int], str], fmt: Callable[[float], str], key: str,
          L: Lang) -> str:
    pts = [(i, v) for i, v in enumerate(values) if v]
    if not pts:
        return ""
    i, v = max(pts, key=lambda p: p[1])
    return L(key, m=label(i), d=label(i), v=fmt(v))


def _common(L: Lang, docs: list[dict], used: float | None, own: float | None, solar: float | None,
            cost: tuple[float, str] | None, temp: float | None, tu: str) -> dict:
    figs: dict[str, dict] = {}
    if used:
        figs["used"] = {"v": L.num(used), "l": L("c_used")}
        if own is not None and solar:
            f = max(0.0, min(1.0, own / used))
            figs["own"] = {"v": f"{L.num(f * 100)}%", "f": f, "l": L("c_own")}
    if solar:
        figs["sun"] = {"v": L.num(solar), "l": L("c_sun")}
    if cost is not None:
        figs["cost"] = {"v": L.money(cost[0]), "l": cost[1]}
    if temp is not None:
        figs["temp"] = {"v": f"{L.num(temp, 1)} {tu}", "l": L("outside")}
    gas = _gas(L, docs)
    if gas:
        figs["gas"] = gas
    water = _water(L, docs)
    if water:
        figs["water"] = water
    return figs


def _defaults(figs: dict) -> list[str]:
    """What is on when the card opens: electricity and solar when there is solar, else gas as the headline."""
    gas_first = "gas" in figs and "own" not in figs
    return [k for k in ("used", "own", "gas", "water", "cost", "sun") if k in figs and not (k == "used" and gas_first)] + ["chart"]


def _texts(L: Lang, year: bool) -> dict:
    keys = ("share_btn", "share_intro", "share_format", "share_square", "share_story", "share_show", "share_style",
            "share_night", "share_light", "share_mono", "share_save", "share_hold", "share_download", "share_close",
            "share_send", "share_saved", "share_saved_android", "ch_used", "ch_gas", "ch_water", "ch_own", "ch_cost", "ch_sun", "ch_temp", "ch_chart", "legend_own",
            "legend_grid", "share_video", "share_recording", "share_video_ready", "share_video_saved")
    t = {k: L(k) for k in keys}
    t["title"] = L("share_title_y" if year else "share_title_m")
    t["brand"] = L("title")
    t["for_ha"] = L("share_for_ha")
    return t


def month_payload(L: Lang, d: dict) -> dict | None:
    """Share card data for a month report."""
    e = d.get("energy") or {}
    y, m = d["period"]["year"], d["period"]["month"]
    tu = d["units"].get("temperature", "°C")
    daily = e.get("daily") or []
    used = e.get("consumption")
    ss = e.get("self_sufficiency")
    own = used * min(1.0, max(0.0, ss)) if used and ss is not None else None
    cost = None
    if e.get("total_cost") is not None:
        cost = (e.get("bill_total", e["total_cost"]),
                L("cost_with_water") if e.get("water_cost") is not None else L("net_cost"))
    figs = _common(L, [d], used, own, e.get("solar"), cost, (d.get("weather") or {}).get("temp"), tu)
    if not figs:
        return None
    mname = L.month(m)
    day = lambda i: f"{i + 1} {mname}"  # noqa: E731
    bars = {"labels": None}
    if daily and used:
        bars["elec"] = [[x.get("load", 0.0), max(0.0, x.get("load", 0.0) - x["import"]) if x.get("solar") or
                         x.get("bat_out") else 0.0] for x in daily]
        bars["best_sun"] = _best([x.get("solar") for x in daily], day, lambda v: f"{L.num(v, 1)} kWh", "best_sun_d", L)
    gas_daily = ((d.get("gas") or {}).get("daily")) or []
    if gas_daily and "gas" in figs:
        bars["gas"] = [x["v"] or 0.0 for x in gas_daily]
        gas_day = lambda i: f"{int(gas_daily[i]['d'][8:])} {mname}"  # noqa: E731
        bars["best_gas"] = _best(bars["gas"], gas_day, lambda v: f"{L.num(v, 1)} {figs['gas']['u']}", "best_gas_d", L)
    return {"kind": "month", "big": mname, "corner": str(y), "lead": L("share_lead_m"), "figs": figs,
            "bars": bars, "on": _defaults(figs), "t": _texts(L, False), "file": f"home-in-review-{y}-{m:02d}.png"}


def year_payload(L: Lang, label: str, months: list[str], docs: dict[str, dict], tu: str) -> dict | None:
    """Share card data for a year review over ``months`` (12 months, some may be missing)."""
    have = [docs[m] for m in months if m in docs]
    E = [(docs[m].get("energy") or {}) if m in docs else {} for m in months]

    def tot(vals):
        v = [x for x in vals if x is not None]
        return sum(v) if v else None

    used = tot(e.get("consumption") for e in E)
    own = tot(e["consumption"] * min(1.0, max(0.0, e["self_sufficiency"])) for e in E
              if e.get("consumption") is not None and e.get("self_sufficiency") is not None)
    solar = tot(e.get("solar") for e in E)
    cost_v = tot(e.get("bill_total", e.get("total_cost")) for e in E)
    temps = [d["weather"]["temp"] for d in have if (d.get("weather") or {}).get("temp") is not None]
    figs = _common(L, have, used, own, solar, (cost_v, L("net_cost")) if cost_v is not None else None,
                   sum(temps) / len(temps) if temps else None, tu)
    if not figs:
        return None
    month_of = lambda i: L.month(int(months[i][5:]))  # noqa: E731
    bars = {"labels": [L.month_short(int(m[5:])) for m in months]}
    if used:
        bars["elec"] = [[e.get("consumption") or 0.0,
                         (e.get("consumption") or 0.0) * min(1.0, max(0.0, e.get("self_sufficiency") or 0.0))]
                        for e in E]
        bars["best_sun"] = _best([e.get("solar") for e in E], month_of, lambda v: f"{L.num(v)} kWh", "best_sun_m", L)
    if "gas" in figs:
        u = figs["gas"]["u"]
        bars["gas"] = [((docs[m].get("gas") or {}).get("amount") or 0.0) if m in docs and
                       (docs[m].get("gas") or {}).get("unit") == u else 0.0 for m in months]
        bars["best_gas"] = _best(bars["gas"], month_of, lambda v: f"{L.num(v)} {u}", "best_gas_m", L)
    start = months[0]
    return {"kind": "year", "big": label, "corner": "", "lead": L("share_lead_y"), "figs": figs, "bars": bars,
            "on": _defaults(figs), "t": _texts(L, True), "file": f"home-in-review-{start[:4]}.png"}


def share_block(payload: dict | None) -> str:
    """The data for the card, as JSON in the page (not executed), plus the drawing script."""
    if not payload:
        return ""
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/json" id="hir-share">{data}</script><script>{JS}</script>'


def share_button(L: Lang, payload: dict | None, icon_svg: str) -> str:
    if not payload:
        return ""
    label = html.escape(L("share_btn"))
    return f'<button class="share" type="button" aria-label="{label}">{icon_svg}<span>{label}</span></button>'


CSS = r"""
.topbar .share{display:inline-flex;align-items:center;gap:6px;font:600 11.5px var(--sans);letter-spacing:.08em;
  text-transform:uppercase;color:var(--ink2);background:color-mix(in srgb,var(--paper) 85%,transparent);
  border:1px solid var(--line);border-radius:999px;padding:5px 12px;backdrop-filter:blur(6px);
  -webkit-backdrop-filter:blur(6px);cursor:pointer}
.topbar .share:hover{color:var(--hi);border-color:var(--hi)}
:root[data-theme="ha"] .topbar .share{font:400 14px var(--sans);letter-spacing:0;text-transform:none;color:inherit;
  background:none;border:0;border-radius:8px;padding:8px 10px;backdrop-filter:none;-webkit-backdrop-filter:none}
:root[data-theme="ha"] .topbar .share:hover{background:color-mix(in srgb,currentColor 10%,transparent)}
.topbar .share .ic{width:14px;height:14px}
@media (max-width:480px){.topbar .share span{display:none}}
html.shx-open{overflow:hidden;scroll-snap-type:none}
.shx{position:fixed;inset:0;z-index:30;background:color-mix(in srgb,var(--bg) 96%,transparent);overflow:auto;
  overscroll-behavior:contain;-webkit-overflow-scrolling:touch;display:flex;align-items:center;justify-content:center;
  padding:max(24px,env(safe-area-inset-top),calc(var(--sat,0px) + 12px)) 20px
  max(24px,env(safe-area-inset-bottom),calc(var(--sab,0px) + 12px));
  backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px)}
.shx .sheet{display:flex;gap:36px;flex-wrap:wrap;align-items:center;justify-content:center;max-width:1000px;margin:auto}
.shx canvas{width:min(420px,88vw);max-height:78vh;object-fit:contain;height:auto;border-radius:20px;
  box-shadow:0 24px 60px rgba(0,0,0,.35);display:block}
.shx .side{width:min(320px,88vw);display:flex;flex-direction:column;gap:18px}
.shx h2{font:500 28px/1.15 var(--serif);margin:0}
.shx p{color:var(--ink2);margin:0;font-size:15px}
.shx .row{display:flex;flex-direction:column;gap:8px}
.shx .row>span{color:var(--mut);font-size:13px}
.shx .seg{display:flex;background:var(--paper);border:1px solid var(--line);border-radius:999px;padding:3px;gap:2px}
.shx .seg button{flex:1;font:500 13px var(--sans);color:var(--ink2);background:none;border:0;border-radius:999px;
  padding:7px 10px;cursor:pointer}
.shx .seg button.on{background:var(--ink);color:var(--bg)}
.shx .chips{display:flex;flex-wrap:wrap;gap:7px}
.shx .chips button{font:500 13px var(--sans);color:var(--ink2);background:none;border:1px solid var(--line);
  border-radius:999px;padding:6px 12px;cursor:pointer}
.shx .chips button.on{border-color:var(--hi);color:var(--ink);background:color-mix(in srgb,var(--hi) 12%,transparent)}
.shx .acts{display:flex;gap:10px;flex-wrap:wrap}
.shx .main{font:600 15px var(--sans);color:#fff;background:var(--hi);border:0;border-radius:999px;padding:12px 22px;
  cursor:pointer;text-decoration:none}
.shx .sec{font:500 14px var(--sans);color:var(--ink);background:var(--paper);border:1px solid var(--line);
  border-radius:999px;padding:11px 18px;cursor:pointer;text-decoration:none}
.shx.rec .row,.shx.rec .main{opacity:.4;pointer-events:none}
.shx .full{display:flex;flex-direction:column;align-items:center;gap:16px;margin:auto}
.shx .full img{max-width:min(92vw,480px);max-height:76vh;border-radius:18px;-webkit-touch-callout:default;user-select:auto}
.shx .full p{text-align:center}
/* Phones: the whole sheet fits on one screen; a smaller preview, no intro, tighter controls. */
@media (max-width:700px){.shx .sheet{gap:14px}.shx canvas{width:auto;max-width:88vw;height:32vh;max-height:none;border-radius:14px}
 .shx{align-items:flex-start}.shx .sheet{margin:0 auto}
 .shx .side{gap:12px}.shx h2{font-size:22px}.shx .intro{display:none}.shx .row{gap:6px}.shx .row>span{font-size:12px}
 .shx .seg button{padding:6px 8px}.shx .chips{gap:6px}.shx .chips button{padding:5px 10px}
 .shx .main{padding:10px 18px}.shx .sec{padding:9px 16px}}
"""

JS = r"""
(()=>{const btn=document.querySelector('.topbar .share'),src=document.getElementById('hir-share');if(!btn||!src)return;
const D=JSON.parse(src.textContent),t=D.t;
const PAL={
 night:{bg:'#0a1020',glow:'rgba(232,116,63,.20)',glow2:'rgba(63,134,224,.16)',ink:'#eef2fa',ink2:'#b9c3d6',mut:'#7c88a0',
  track:'rgba(255,255,255,.08)',grid:'rgba(150,170,205,.28)',sun:'#e9b73c',hi:'#e8743f',serif:'Fraunces',brand:'#e8743f'},
 light:{bg:'#f3efe6',glow:'rgba(232,116,63,.16)',glow2:'rgba(217,148,0,.10)',ink:'#16181d',ink2:'#4a4d55',mut:'#7d8088',
  track:'rgba(0,0,0,.07)',grid:'rgba(22,24,29,.16)',sun:'#d99400',hi:'#d9602b',serif:'Fraunces',brand:'#e8743f'},
 mono:{bg:'#f6f6f4',glow:'rgba(0,0,0,0)',glow2:'rgba(0,0,0,0)',ink:'#0b0b0b',ink2:'#4a4a48',mut:'#85857f',
  track:'rgba(0,0,0,.07)',grid:'rgba(0,0,0,.13)',sun:'#2f5bea',hi:'#2f5bea',serif:'Inter',brand:'#0b0b0b'}};
const FIGS=['used','gas','water','own','cost','sun','temp','chart'].filter(k=>k==='chart'?(D.bars.elec||D.bars.gas):D.figs[k]);
const S={format:'square',style:null,on:new Set(D.on)};
const has=k=>S.on.has(k)&&(k==='chart'||D.figs[k]);
function guessStyle(){const r=document.documentElement;if(r.dataset.theme==='mono')return'mono';
 const m=/(\d+)[^\d]+(\d+)[^\d]+(\d+)/.exec(getComputedStyle(document.body).backgroundColor);
 return m&&(+m[1]*.299+ +m[2]*.587+ +m[3]*.114)>140?'light':'night'}
const BRAND=['M112 244 256 128 400 244','M146 220v168a22 22 0 0 0 22 22h176a22 22 0 0 0 22-22V220','M190 360 236 314 270 340 322 278'];
function rr(c,x,y,w,h,r){r=Math.max(0,Math.min(r,w/2,h/2));c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);
 c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
function font(c,w,px,fam,it){c.font=(it?'italic ':'')+w+' '+px+'px '+fam+', Georgia, sans-serif'}
function sp(c,v){if('letterSpacing' in c)c.letterSpacing=v+'px'}
function fit(c,text,max,w,px,fam){font(c,w,px,fam);while(px>20&&c.measureText(text).width>max){px-=4;font(c,w,px,fam)}return px}
function brand(c,x,y,s,T){c.save();c.translate(x,y);c.scale(s/512,s/512);c.fillStyle=T.brand;rr(c,16,16,480,480,112);c.fill();
 c.strokeStyle='#fff';c.lineCap='round';c.lineJoin='round';BRAND.forEach((p,i)=>{c.lineWidth=i===2?28:32;c.stroke(new Path2D(p))});
 c.fillStyle='#fff';c.beginPath();c.arc(322,278,20,0,Math.PI*2);c.fill();c.restore()}
/* Animation (issue #10): the card at time q in seconds; without q the finished card. Every element has its own
   window on the time line, and at the end each frame equals the still card. */
/* HOLD: messengers loop the video, so the finished card stays long enough to read before it starts again. */
const ANIM=4.6,HOLD=4.5;
function ease(q,from,len){const x=Math.max(0,Math.min(1,(q-from)/len));return 1-Math.pow(1-x,3)}
/* Fade in while moving up a little. */
function show(c,p,fn){if(p<=0)return;if(p>=1)return fn();c.save();c.globalAlpha=p;c.translate(0,(1-p)*26);fn();c.restore()}
/* Count up inside an already formatted figure ("1.234,56", "42%"): scale its digits as one whole number and put
   them back in the same pattern from the right, so separators and units stay as the language writes them. */
function count(v,p){if(p>=1)return v;const m=/\d(?:[\d.,'\u2019\s\u00a0\u202f]*\d)?/.exec(v);if(!m)return v;
 const pat=m[0],dec=/[.,](\d{1,2})$/.exec(pat),min=dec?dec[1].length+1:1;
 const digits=String(Math.round(+pat.replace(/\D/g,'')*p)).padStart(min,'0').split('');let out='';
 for(let i=pat.length-1;i>=0&&digits.length;i--)out=(/\d/.test(pat[i])?digits.pop():pat[i])+out;
 return v.slice(0,m.index)+out+v.slice(m.index+pat.length)}
function ring(c,cx,cy,r,w,f,T,big,small){c.lineCap='round';c.lineWidth=w;c.strokeStyle=T.track;c.beginPath();c.arc(cx,cy,r,0,Math.PI*2);c.stroke();
 if(f>0){c.strokeStyle=T.sun;c.beginPath();c.arc(cx,cy,r,-Math.PI/2,-Math.PI/2+Math.PI*2*f);c.stroke()}
 c.fillStyle=T.ink;c.textAlign='center';font(c,500,r*.62,T.serif);c.fillText(big,cx+r*.04,cy+r*.12);
 c.fillStyle=T.mut;fit(c,small,r*1.5,500,r*.2,'Inter');c.fillText(small,cx,cy+r*.42);c.textAlign='left'}
function bars(c,x,y,w,h,data,labels,T,col,own,grow){const n=data.length,gap=n>15?6:14,bw=(w-gap*(n-1))/n;
 const max=Math.max(1e-9,...data.map(d=>d[0]));data.forEach(([u,o],i)=>{const bx=x+i*(bw+gap),k=grow(i/n),bh=k*h*u/max,oh=own?k*h*Math.min(o,u)/max:0;
  if(bh>0){c.fillStyle=col;rr(c,bx,y+h-bh,bw,bh,Math.min(8,bw/2));c.fill()}
  if(oh>1){c.save();rr(c,bx,y+h-bh,bw,bh,Math.min(8,bw/2));c.clip();c.fillStyle=T.sun;c.fillRect(bx,y+h-oh,bw,oh);c.restore()}
  if(labels){c.fillStyle=T.mut;font(c,500,22,'Inter');c.textAlign='center';show(c,k,()=>c.fillText(labels[i],bx+bw/2,y+h+36));c.textAlign='left'}})}
function inline(c,x,y,items,T,k){let cx=x;items.forEach(([v,l],i)=>{if(i){c.fillStyle=T.mut;font(c,400,28*k,'Inter');c.fillText('·',cx+14*k,y);cx+=44*k}
 c.fillStyle=T.ink;font(c,500,40*k,T.serif);c.fillText(v,cx,y);cx+=c.measureText(v).width+12*k;
 c.fillStyle=T.ink2;font(c,400,28*k,'Inter');c.fillText(l,cx,y);cx+=c.measureText(l).width})}
function lineWidth(c,items,T,k){let w=0;items.forEach(([v,l],i)=>{if(i)w+=44*k;font(c,500,40*k,T.serif);w+=c.measureText(v).width+12*k;font(c,400,28*k,'Inter');w+=c.measureText(l).width});return w}
/* Secondary figures on as few lines as fit; shrink the type a little rather than leave figures out. */
function wrap(c,items,T,max,lines){let k=1,rows;for(;;){rows=[];let cur=[];items.forEach(it=>{if(cur.length&&lineWidth(c,[...cur,it],T,k)>max){rows.push(cur);cur=[]}cur.push(it)});
 if(cur.length)rows.push(cur);if(rows.length<=lines||k<=.6)return[rows.slice(0,lines),k];k-=.05}}
function draw(cv,q=1e9){const c=cv.getContext('2d'),story=S.format==='story',ch0=story?1920:1080;
 /* Setting the size, even to the same value, resets the canvas: not on every frame of a recording. */
 if(cv.width!==1080||cv.height!==ch0){cv.width=1080;cv.height=ch0}
 const W=cv.width,H=cv.height,T=PAL[S.style],F=D.figs,P=84;
 c.fillStyle=T.bg;c.fillRect(0,0,W,H);
 let g=c.createRadialGradient(W*.92,H*.02,0,W*.92,H*.02,W*.95);g.addColorStop(0,T.glow);g.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=g;c.fillRect(0,0,W,H);
 g=c.createRadialGradient(0,H,0,0,H,W*.9);g.addColorStop(0,T.glow2);g.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=g;c.fillRect(0,0,W,H);
 sp(c,0);c.textBaseline='alphabetic';
 brand(c,P,P-6,58,T);c.fillStyle=T.ink2;font(c,500,28,'Inter');c.fillText(t.brand,P+76,P+33);
 const bw=c.measureText(t.brand).width;c.fillStyle=T.mut;font(c,400,28,'Inter');c.fillText(' · '+t.for_ha,P+76+bw,P+33);
 if(D.corner){c.fillStyle=T.mut;c.textAlign='right';c.fillText(D.corner,W-P,P+33);c.textAlign='left'}
 const year=D.kind==='year';let y=story?330:250;
 c.fillStyle=T.ink2;font(c,400,story?64:52,T.serif,true);show(c,ease(q,.1,.6),()=>c.fillText(D.lead,P-2,y));
 let px=year?(story?260:196):(story?190:150);y+=story?230:(year?180:150);
 c.fillStyle=T.ink;sp(c,-px*.03);px=fit(c,D.big,W-2*P,600,px,T.serif);show(c,ease(q,.3,.7),()=>c.fillText(D.big,P-8,y));sp(c,0);
 const hero=has('used')?'used':has('gas')?'gas':null,showRing=has('own'),R=story?150:118,ringX=W-P-R-6;
 y+=story?260:150;const hy=y,heroMax=showRing?ringX-R-P-30:W-2*P;
 if(hero){c.fillStyle=T.hi;sp(c,-3);fit(c,F[hero].v,heroMax,600,story?150:112,T.serif);show(c,ease(q,.9,.4),()=>c.fillText(count(F[hero].v,ease(q,.9,1.6)),P-4,hy));sp(c,0);
  c.fillStyle=T.ink2;font(c,400,story?38:31,'Inter');show(c,ease(q,1,.6),()=>c.fillText(hero==='gas'?F.gas.hl:F.used.l,P,hy+(story?64:52)))}
 if(showRing){const p=ease(q,1.1,1.6);show(c,ease(q,.9,.5),()=>ring(c,ringX,hy-(story?40:30),R,story?30:22,F.own.f*p,T,count(F.own.v,p),F.own.l))}
 const sec=['gas','water','cost','sun','temp'].filter(k=>has(k)&&k!==hero).map(k=>[F[k].v,F[k].l]);
 const chartOn=has('chart')&&((hero==='gas'&&D.bars.gas)||D.bars.elec);
 if(story&&sec.length){const top=hy+300,bottom=chartOn?H-420-90:H-160,step=sec.length>1?Math.min(130,(bottom-top)/(sec.length-1)):130,k=step/130;
  sec.forEach(([v,l],i)=>{show(c,ease(q,2+i*.15,.6),()=>{const sy=top+i*step;c.fillStyle=T.track;c.fillRect(P,sy-70*k,W-2*P,2);
   c.fillStyle=T.ink;font(c,500,64*k,T.serif);c.fillText(v,P,sy+10*k);const vw=c.measureText(v).width;
   c.fillStyle=T.ink2;c.textAlign='right';fit(c,l,W-2*P-vw-40,400,32*Math.max(k,.8),'Inter');c.fillText(l,W-P,sy+4*k);c.textAlign='left'})})}
 else if(sec.length){const[rows,k]=wrap(c,sec,T,W-2*P,chartOn?2:4);rows.forEach((r,i)=>show(c,ease(q,2+i*.2,.6),()=>inline(c,P,hy+128+i*60*Math.max(k,.85),r,T,k)))}
 if(has('chart')){const gasChart=hero==='gas'&&D.bars.gas,data=gasChart?D.bars.gas.map(v=>[v,0]):D.bars.elec;
  if(data&&data.length){const ch=story?220:120,cy=story?H-420:H-250;
   bars(c,P,cy,W-2*P,ch,data,D.bars.labels,T,gasChart?T.hi:T.grid,!gasChart,x=>ease(q,2.5+x*.9,.7));
   const by=cy+ch+(D.bars.labels?(story?96:82):(story?70:52)),best=gasChart?D.bars.best_gas:D.bars.best_sun;
   c.fillStyle=T.mut;font(c,400,story?30:24,'Inter');if(best)show(c,ease(q,4,.6),()=>c.fillText(best,P,by));
   if(story&&!gasChart)show(c,ease(q,2.5,.6),()=>{let lx=W-P;c.textAlign='right';[[T.grid,t.legend_grid],[T.sun,t.legend_own]].forEach(([col,l])=>{
    font(c,400,28,'Inter');c.fillStyle=T.mut;c.fillText(l,lx,by);lx-=c.measureText(l).width+14;c.fillStyle=col;rr(c,lx-20,by-20,20,20,5);c.fill();lx-=54});
    c.textAlign='left'})}}}
let box=null;
function el(tag,attrs,kids){const e=document.createElement(tag);Object.assign(e,attrs||{});(kids||[]).forEach(k=>e.append(k));return e}
function seg(key,opts){return el('div',{className:'seg'},opts.map(([v,l])=>{const b=el('button',{type:'button',textContent:l});
 b.classList.toggle('on',S[key]===v);b.onclick=()=>{S[key]=v;render()};return b}))}
function render(){box.textContent='';const cv=el('canvas',{width:1080,height:1080});draw(cv);
 const chips=el('div',{className:'chips'},FIGS.map(k=>{const b=el('button',{type:'button',textContent:t['ch_'+k]});
  b.classList.toggle('on',S.on.has(k));b.onclick=()=>{S.on.has(k)?S.on.delete(k):S.on.add(k);render()};return b}));
 const save=el('button',{type:'button',className:'main',textContent:canShare()?t.share_send:t.share_save});save.onclick=()=>send(cv);
 const close=el('button',{type:'button',className:'sec',textContent:t.share_close});close.onclick=hide;
 const video=videoType()?[el('button',{type:'button',className:'sec',textContent:t.share_video})]:[];
 if(video[0])video[0].onclick=()=>record(cv,video[0]);
 box.append(el('div',{className:'sheet'},[cv,el('div',{className:'side'},[el('h2',{textContent:t.title}),el('p',{className:'intro',textContent:t.share_intro}),
  el('div',{className:'row'},[el('span',{textContent:t.share_format}),seg('format',[['square',t.share_square],['story',t.share_story]])]),
  el('div',{className:'row'},[el('span',{textContent:t.share_show}),chips]),
  el('div',{className:'row'},[el('span',{textContent:t.share_style}),seg('style',[['night',t.share_night],['light',t.share_light],['mono',t.share_mono]])]),
  el('div',{className:'acts'},[save,...video,close])])]));sizePreview()}
/* Phones: the preview takes whatever height the controls leave (up to the screen width), so there is no empty
   band above it on tall screens and the sheet still fits on short ones. */
function sizePreview(){const cv=box&&box.querySelector('.sheet canvas'),side=box&&box.querySelector('.side');if(!cv||!side)return;
 if(!matchMedia('(max-width:700px)').matches){cv.style.height='';return}
 const cs=getComputedStyle(box),avail=box.clientHeight-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom)-side.offsetHeight-14;
 const byWidth=box.clientWidth*.88*cv.height/cv.width;cv.style.height=Math.round(Math.max(160,Math.min(avail,byWidth)))+'px'}
/* The phone's own share sheet (save to photos, messengers, ...) where the browser or app offers it. Called
   straight from the click: the share sheet needs that user gesture, so the PNG is made synchronously. */
function pngFile(cv){const b=atob(cv.toDataURL('image/png').split(',')[1]),a=new Uint8Array(b.length);
 for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return new File([a],D.file,{type:'image/png'})}
function canShare(){try{return!!(navigator.canShare&&navigator.canShare({files:[new File([new Uint8Array(1)],'x.png',{type:'image/png'})]}))}catch(e){return false}}
function send(cv){if(!canShare())return full(cv,true);let f;try{f=pngFile(cv)}catch(e){return full(cv,true)}
 navigator.share({files:[f]}).catch(e=>{if(!e||e.name!=='AbortError')full(cv,false)})}
/* The animated card as a video (issue #10), recorded from the canvas in the page. Only H.264 in MP4, which
   Instagram and WhatsApp take; where the browser can't record that, the button isn't there. A plain 'video/mp4'
   is H.264 in WebKit, but may be another codec in Chromium. */
function videoType(){const M=window.MediaRecorder;if(!M||!M.isTypeSupported||!HTMLCanvasElement.prototype.captureStream)return'';
 const c=['video/mp4;codecs=avc1.640028','video/mp4;codecs=avc1'];
 if(/AppleWebKit/.test(navigator.userAgent)&&!/Chrom/.test(navigator.userAgent))c.push('video/mp4');
 return c.find(m=>M.isTypeSupported(m))||''}
/* The recording runs in real time and is the preview at the same time. Closing the card, changing it or leaving
   the page drops the recording. */
function record(cv,btn){const chunks=[];let rec,failed=false;
 try{rec=new MediaRecorder(cv.captureStream(30),{mimeType:videoType(),videoBitsPerSecond:4e6})}catch(e){btn.remove();return}
 const drop=()=>{if(failed)return;failed=true;if(rec.state!=='inactive')rec.stop();done();if(box&&cv.isConnected)render()};
 const hidden=()=>{if(document.hidden)drop()},done=()=>{document.removeEventListener('visibilitychange',hidden);if(box)box.classList.remove('rec')};
 rec.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};rec.onerror=drop;
 rec.onstop=()=>{rec.stream.getTracks().forEach(x=>x.stop());if(failed)return;if(!box||!cv.isConnected||!chunks.length)return drop();
  done();videoReady(cv,new File(chunks,D.file.replace(/\.png$/,'.mp4'),{type:'video/mp4'}))};
 document.addEventListener('visibilitychange',hidden);box.classList.add('rec');btn.disabled=true;btn.textContent=t.share_recording;
 draw(cv,0);try{rec.start(500)}catch(e){return drop()}
 const t0=performance.now(),step=()=>{if(failed)return;if(!box||!cv.isConnected)return drop();
  const q=(performance.now()-t0)/1000;draw(cv,q);if(q<ANIM+HOLD)requestAnimationFrame(step);else if(rec.state!=='inactive')rec.stop()};
 requestAnimationFrame(step)}
/* By now the click is too long ago for the share menu, which needs a fresh one: offer it as a button. Without a
   share menu the video is downloaded straight away, as a data: URL like the image. */
function videoReady(cv,file){let share=false;try{share=!!(navigator.canShare&&navigator.canShare({files:[file]}))}catch(e){}
 const rd=new FileReader();rd.onerror=()=>{if(box)render()};
 rd.onload=()=>{if(!box)return;box.textContent='';
  const dl=el('a',{className:share?'sec':'main',href:rd.result,download:file.name,textContent:t.share_download});
  const back=el('button',{type:'button',className:'sec',textContent:t.share_close});back.onclick=render;
  const send=el('button',{type:'button',className:'main',textContent:t.share_send});send.onclick=()=>navigator.share({files:[file]}).catch(()=>{});
  box.append(el('div',{className:'full'},[el('img',{src:cv.toDataURL('image/png'),alt:''}),
   el('p',{textContent:share||savedText()===t.share_hold?t.share_video_ready:t.share_video_saved}),
   el('div',{className:'acts'},share?[send,dl,back]:[dl,back])]));if(!share)dl.click()};
 rd.readAsDataURL(file)}
/* The companion apps' webviews don't reliably download data:/blob: links, so the image is shown on its own:
   long-press (or right-click) saves it with the system's own "save image". A download link is offered as well. */
/* Without a share menu (the Android companion app) one tap saves: the download starts from the same click. */
/* What happened to the download: Android puts it in Downloads; iOS shows its own share menu instead, after which
   press and hold (Save to Photos) is the way to save it again. */
function savedText(){const ua=navigator.userAgent;
 if(/iPhone|iPad|iPod/.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1))return t.share_hold;
 return/Android/i.test(ua)?t.share_saved_android:t.share_saved}
function full(cv,save){const url=cv.toDataURL('image/png');box.textContent='';
 const back=el('button',{type:'button',className:'sec',textContent:t.share_close});back.onclick=render;
 const dl=el('a',{className:save?'sec':'main',href:url,download:D.file,textContent:t.share_download});
 box.append(el('div',{className:'full'},[el('img',{src:url,alt:''}),el('p',{textContent:save?savedText():t.share_hold}),
  el('div',{className:'acts'},[dl,back])]));if(save)dl.click()}
function hide(){if(box){box.remove();box=null}document.documentElement.classList.remove('shx-open');removeEventListener('resize',sizePreview);removeEventListener('keydown',esc,true)}
/* While the card is open, keys must not page through the report behind it. */
function esc(e){if(e.key==='Escape'){e.stopPropagation();hide()}else if(['ArrowLeft','ArrowRight','PageUp','PageDown','[',']'].includes(e.key))e.stopPropagation()}
btn.onclick=()=>{if(box)return;if(!S.style)S.style=guessStyle();box=el('div',{className:'shx'});box.setAttribute('role','dialog');
 box.setAttribute('aria-modal','true');document.body.append(box);
 /* The report behind keeps still: its scroll snapping would otherwise take over the swipes in the card sheet. */
 document.documentElement.classList.add('shx-open');addEventListener('resize',sizePreview);addEventListener('keydown',esc,true);
 const fonts=['600 40px Fraunces','italic 400 40px Fraunces','500 40px Fraunces','400 20px Inter','500 20px Inter'];
 Promise.all(fonts.map(f=>document.fonts.load(f))).catch(()=>{}).finally(()=>{if(box)render()})};
})();
"""
