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


def year_period(L: Lang, months: list[str], docs: dict[str, dict]) -> str:
    """Which part of the year the figures cover: "through November", "from March", "Mar – Oct". Empty for a complete
    year, and for a year with gaps, which no single period describes."""
    have = [i for i, m in enumerate(months) if m in docs]
    if not have or len(have) == len(months) or len(have) != have[-1] - have[0] + 1:
        return ""
    first, last = int(months[have[0]][5:]), int(months[have[-1]][5:])
    if have[0] == 0:
        return L("period_until", m=L.month(last))
    if have[-1] == len(months) - 1:
        return L("period_from", m=L.month(first))
    return L.month(first) if first == last else f"{L.month_short(first)} – {L.month_short(last)}"


def year_cost_label(L: Lang, docs: list[dict]) -> str:
    """The yearly bill includes water as soon as one month has a water cost, like the monthly one."""
    return L("cost_with_water" if any((d.get("energy") or {}).get("water_cost") is not None for d in docs) else "net_cost")


def _defaults(figs: dict) -> list[str]:
    """What is on when the card opens: electricity and solar when there is solar, else gas as the headline."""
    gas_first = "gas" in figs and "own" not in figs
    return [k for k in ("used", "own", "gas", "water", "cost", "sun") if k in figs and not (k == "used" and gas_first)] + ["chart"]


def _texts(L: Lang, year: bool) -> dict:
    keys = ("share_btn", "share_intro", "share_format", "share_square", "share_story", "share_show", "share_style",
            "share_night", "share_light", "share_mono", "share_save", "share_hold", "share_close",
            "share_saved", "share_saved_android", "ch_used", "ch_gas", "ch_water", "ch_own", "ch_cost", "ch_sun", "ch_temp", "ch_chart", "legend_own",
            "legend_grid", "share_done", "share_kind", "share_image", "share_video", "share_recording", "share_video_ready", "share_video_saved")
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
    figs = _common(L, have, used, own, solar, (cost_v, year_cost_label(L, have)) if cost_v is not None else None,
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
    n = len(have)
    period = year_period(L, months, docs) or ("" if n == len(months) else L("year_incomplete", n=n))
    return {"kind": "year", "big": label, "corner": "", "period": period, "lead": L("share_lead_y"), "figs": figs, "bars": bars,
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
.shx .x{position:fixed;top:calc(max(env(safe-area-inset-top),var(--sat,0px)) + 10px);right:12px;z-index:1;width:44px;height:44px;
  border-radius:50%;border:1px solid var(--line);background:var(--paper);color:var(--ink);font:400 22px/1 var(--sans);cursor:pointer}
.shx .pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.shx .pair .seg button{padding:7px 4px}
.shx .status{min-height:42px;font-size:14px}
.shx .main{font-variant-numeric:tabular-nums}
.shx .main.done{background:none;color:var(--ink);box-shadow:inset 0 0 0 1px var(--line);cursor:default}
.shx .sheet{display:flex;gap:36px;flex-wrap:wrap;align-items:center;justify-content:center;max-width:1000px;margin:auto}
.shx .sheet>canvas,.shx .sheet>img{width:min(420px,88vw);max-height:78vh;object-fit:contain;height:auto;border-radius:20px;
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
.shx.rec .row{opacity:.4;pointer-events:none}
.shx .sheet>img{-webkit-touch-callout:default;user-select:auto}
/* Phones: the whole sheet fits on one screen; a smaller preview, no intro, tighter controls. */
@media (max-width:700px){.shx .sheet{gap:14px}.shx .sheet>canvas,.shx .sheet>img{width:auto;max-width:88vw;height:32vh;max-height:none;border-radius:14px}
 .shx{align-items:flex-start;padding-top:calc(max(env(safe-area-inset-top),var(--sat,0px)) + 62px)}.shx .sheet{margin:0 auto}
 .shx .side{gap:12px}.shx h2{font-size:22px}.shx .intro{display:none}.shx .row{gap:6px}.shx .row>span{font-size:12px}
 .shx .seg button{padding:6px 8px}.shx .chips{gap:6px}.shx .chips button{padding:5px 10px}
 .shx .main{padding:10px 18px;flex:1}}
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
const S={kind:'image',format:'square',style:null,on:new Set(D.on)};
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
 const corner=x=>{c.fillStyle=T.mut;font(c,400,28,'Inter');c.textAlign='right';c.fillText(x,W-P,P+33);c.textAlign='left'};if(D.corner)corner(D.corner);
 const year=D.kind==='year';let y=story?330:250;
 c.fillStyle=T.ink2;font(c,400,story?64:52,T.serif,true);show(c,ease(q,.1,.6),()=>c.fillText(D.lead,P-2,y));
 let px=year?(story?260:196):(story?190:150);y+=story?230:(year?180:150);
 c.fillStyle=T.ink;sp(c,-px*.03);px=fit(c,D.big,W-2*P,600,px,T.serif);show(c,ease(q,.3,.7),()=>c.fillText(D.big,P-8,y));const bigW=c.measureText(D.big).width;sp(c,0);
 /* A year that isn't complete says which months it covers: beside the year (on the square card above the
    ring), or in the corner when that is too narrow. */
 if(D.period){const px2=story?46:40,x=P+bigW+24;font(c,400,px2,T.serif,true);
  if(x+c.measureText(D.period).width<=W-P){c.fillStyle=T.ink2;show(c,ease(q,.5,.7),()=>c.fillText(D.period,x,y-(story?0:46)))}else corner(D.period)}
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
   const legend=story&&!gasChart?[[T.grid,t.legend_grid],[T.sun,t.legend_own]]:[];font(c,400,28,'Inter');
   const room=W-2*P-legend.reduce((a,[,l])=>a+c.measureText(l).width+68,0);
   c.fillStyle=T.mut;if(best)fit(c,best,room,400,story?30:24,'Inter');if(best)show(c,ease(q,4,.6),()=>c.fillText(best,P,by));
   if(legend.length)show(c,ease(q,2.5,.6),()=>{let lx=W-P;c.textAlign='right';legend.forEach(([col,l])=>{
    font(c,400,28,'Inter');c.fillStyle=T.mut;c.fillText(l,lx,by);lx-=c.measureText(l).width+14;c.fillStyle=col;rr(c,lx-20,by-20,20,20,5);c.fill();lx-=54});
    c.textAlign='left'})}}}
let box=null;
function el(tag,attrs,kids){const e=document.createElement(tag);Object.assign(e,attrs||{});(kids||[]).forEach(k=>e.append(k));return e}
function seg(key,opts){return el('div',{className:'seg'},opts.map(([v,l])=>{const b=el('button',{type:'button',textContent:l});
 b.classList.toggle('on',S[key]===v);b.onclick=()=>{S[key]=v;render(key!=='style')};return b}))}
let run=0;/* Every render or recording gets a new number, which stops the animation that was still playing. */
function render(play){box.textContent='';box.classList.remove('rec');const id=++run,cv=el('canvas',{width:1080,height:1080});draw(cv);
 const row=(l,x)=>el('div',{className:'row'},[el('span',{textContent:l}),x]);
 const chips=el('div',{className:'chips'},FIGS.map(k=>{const b=el('button',{type:'button',textContent:t['ch_'+k]});
  b.classList.toggle('on',S.on.has(k));b.onclick=()=>{S.on.has(k)?S.on.delete(k):S.on.add(k);render()};return b}));
 const main=el('button',{type:'button',className:'main',textContent:label()}),status=el('p',{className:'status'});status.setAttribute('role','status');
 main.onclick=()=>S.kind==='video'?record(cv,main,status):sendImage(cv,main,status);
 const x=el('button',{type:'button',className:'x',textContent:'\u00d7'});x.setAttribute('aria-label',t.share_close);x.onclick=close;
 const format=row(t.share_format,seg('format',[['square',t.share_square],['story',t.share_story]]));
 box.append(x,el('div',{className:'sheet'},[cv,el('div',{className:'side'},[el('h2',{textContent:t.title}),el('p',{className:'intro',textContent:t.share_intro}),
  videoType()?el('div',{className:'pair'},[row(t.share_kind,seg('kind',[['image',t.share_image],['video',t.share_video]])),format]):format,
  row(t.share_show,chips),
  row(t.share_style,seg('style',[['night',t.share_night],['light',t.share_light],['mono',t.share_mono]])),
  el('div',{className:'acts'},[main]),status])]));sizePreview();
 if(play&&S.kind==='video'){const t0=performance.now(),step=()=>{if(id!==run||!cv.isConnected)return;const q=(performance.now()-t0)/1000;
  if(q<ANIM){draw(cv,q);requestAnimationFrame(step)}else draw(cv)};step()}}
function label(){return canShare(S.kind==='video'?'mp4':'png')?t.share_btn:t.share_save}
/* Phones: the preview takes whatever height the controls leave (up to the screen width), so there is no empty
   band above it on tall screens and the sheet still fits on short ones. */
function sizePreview(){const cv=box&&box.querySelector('.sheet>canvas,.sheet>img'),side=box&&box.querySelector('.side');if(!cv||!side)return;
 if(!matchMedia('(max-width:700px)').matches){cv.style.height='';return}
 const cs=getComputedStyle(box),avail=box.clientHeight-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom)-side.offsetHeight-14;
 const byWidth=box.clientWidth*.88*(S.format==='story'?16/9:1);cv.style.height=Math.round(Math.max(160,Math.min(avail,byWidth)))+'px'}
/* The phone's own share sheet (save to photos, messengers, ...) where the browser or app offers it. Called
   straight from the click: the share sheet needs that user gesture, so the PNG is made synchronously. */
function pngFile(cv){const b=atob(cv.toDataURL('image/png').split(',')[1]),a=new Uint8Array(b.length);
 for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return new File([a],D.file,{type:'image/png'})}
const MIME={png:'image/png',mp4:'video/mp4'};
function canShare(ext){try{return!!(navigator.canShare&&navigator.canShare({files:[new File([new Uint8Array(1)],'x.'+ext,{type:MIME[ext]})]}))}catch(e){return false}}
function sendImage(cv,main,status){run++;if(!canShare('png'))return saveImage(cv,main,status);let f;try{f=pngFile(cv)}catch(e){return saveImage(cv,main,status)}
 navigator.share({files:[f]}).catch(e=>{if(!e||e.name!=='AbortError')saveImage(cv,main,status)})}
function download(url,name){const a=el('a',{href:url,download:name});document.body.append(a);a.click();a.remove()}
/* Without a share menu (the Android companion app) one tap saves. Not every webview downloads data: links, so the
   preview becomes a real image as well: press and hold (or right-click) saves it with the system's own menu. */
function saveImage(cv,main,status){const url=cv.toDataURL('image/png');
 if(cv.isConnected){cv.replaceWith(el('img',{src:url,alt:''}));sizePreview()}
 download(url,D.file);saved(main);status.textContent=ios()?t.share_hold:android()?t.share_saved_android:t.share_saved}
/* The button says so until the card changes (which draws a new one). Not on iOS: there the download opens a menu
   that can be cancelled. */
function saved(main){if(ios())return;main.disabled=true;main.classList.add('done');main.textContent='\u2713 '+t.share_done}
/* iOS shows its own share menu for a download. Android has a notification, but opening the file from it fails in
   the Home Assistant app up to 2026.12 (home-assistant/android#8102): the text points to the folder. */
function ios(){const ua=navigator.userAgent;return/iPhone|iPad|iPod/.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1)}
function android(){return/Android/i.test(navigator.userAgent)}
/* The animated card as a video (issue #10), recorded from the canvas in the page. Only H.264 in MP4, which
   Instagram and WhatsApp take; where the browser can't record that, the button isn't there. A plain 'video/mp4'
   is H.264 in WebKit, but may be another codec in Chromium. */
function videoType(){const M=window.MediaRecorder;if(!M||!M.isTypeSupported||!HTMLCanvasElement.prototype.captureStream)return'';
 const c=['video/mp4;codecs=avc1.640028','video/mp4;codecs=avc1'];
 if(/AppleWebKit/.test(navigator.userAgent)&&!/Chrom/.test(navigator.userAgent))c.push('video/mp4');
 return c.find(m=>M.isTypeSupported(m))||''}
/* The recording runs in real time and is the preview at the same time. Closing the card, changing it or leaving
   the page drops the recording. */
function record(cv,main,status){const chunks=[],id=++run;let rec,dropped=false;status.textContent='';
 const fail=()=>{S.kind='image';render()};
 try{rec=new MediaRecorder(cv.captureStream(30),{mimeType:videoType(),videoBitsPerSecond:4e6})}catch(e){return fail()}
 const done=()=>{document.removeEventListener('visibilitychange',hidden);if(box&&id===run)box.classList.remove('rec')};
 const drop=()=>{if(dropped)return;dropped=true;if(rec.state!=='inactive')rec.stop();done();if(box&&id===run)render()};
 function hidden(){if(document.hidden)drop()}
 const gone=()=>!box||id!==run||!cv.isConnected;
 rec.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};rec.onerror=drop;
 rec.onstop=()=>{rec.stream.getTracks().forEach(x=>x.stop());if(dropped)return;if(gone()||!chunks.length)return drop();
  done();const raw=new Blob(chunks);raw.arrayBuffer().then(plainMp4).catch(()=>raw).then(x=>{if(!gone())
   videoReady(new File([x],D.file.replace(/\.png$/,'.mp4'),{type:MIME.mp4}),main,status)})};
 document.addEventListener('visibilitychange',hidden);box.classList.add('rec');main.disabled=true;
 draw(cv,0);try{rec.start(500)}catch(e){return drop()}
 const t0=performance.now(),step=()=>{if(dropped)return;if(gone())return drop();
  const q=(performance.now()-t0)/1000,text=t.share_recording+' '+Math.min(100,Math.round(q/(ANIM+HOLD)*100))+'%';draw(cv,q);
  if(main.textContent!==text)main.textContent=text;
  if(q<ANIM+HOLD)requestAnimationFrame(step);else if(rec.state!=='inactive')rec.stop()};
 requestAnimationFrame(step)}
/* Browsers record a fragmented MP4: pieces of a few seconds and no total length. Phone galleries and messengers
   may then play the first piece only. This puts the same frames in one ordinary MP4 with its length and a full
   index; nothing is encoded again. Anything unexpected in the file: the recording is used as it is. */
function plainMp4(buf){const b=new Uint8Array(buf),v=new DataView(buf),u32=o=>v.getUint32(o),u64=o=>u32(o)*4294967296+u32(o+4);
 const kids=(o,e)=>{const out=[];while(o+8<=e){let n=u32(o),h=8;if(n===1){n=u64(o+8);h=16}else if(!n)n=e-o;if(n<h||o+n>e)throw 0;
  out.push({t:String.fromCharCode(...b.subarray(o+4,o+8)),o,s:o+h,e:o+n});o+=n}return out};
 const get=(x,...path)=>path.reduce((a,t)=>{const k=kids(a.s,a.e).find(y=>y.t===t);if(!k)throw 0;return k},x);
 const top=kids(0,b.length),moov=top.find(x=>x.t==='moov'),traks=kids(moov.s,moov.e).filter(x=>x.t==='trak');if(traks.length!==1)throw 0;
 const trak=traks[0],mvhd=get(moov,'mvhd'),tkhd=get(trak,'tkhd'),mdia=get(trak,'mdia'),mdhd=get(mdia,'mdhd'),minf=get(mdia,'minf'),stbl=get(minf,'stbl'),trex=get(moov,'mvex','trex');
 const frames=[];
 top.filter(x=>x.t==='moof').forEach(moof=>kids(moof.s,moof.e).filter(x=>x.t==='traf').forEach(traf=>{const tf=get(traf,'tfhd'),f=u32(tf.s)&0xffffff;let o=tf.s+8,base=moof.o;
  if(f&1){base=u64(o);o+=8}if(f&2)o+=4;let dur=u32(trex.s+12),size=u32(trex.s+16),flags=u32(trex.s+20);
  if(f&8){dur=u32(o);o+=4}if(f&16){size=u32(o);o+=4}if(f&32)flags=u32(o);
  const dt=get(traf,'tfdt');let time=b[dt.s]?u64(dt.s+4):u32(dt.s+4),pos=base;
  kids(traf.s,traf.e).filter(x=>x.t==='trun').forEach(tr=>{const g=u32(tr.s)&0xffffff,n=u32(tr.s+4);let q=tr.s+8,first=-1;
   if(g&1){pos=base+v.getInt32(q);q+=4}if(g&4){first=u32(q);q+=4}
   for(let i=0;i<n;i++){let d=dur,z=size,fl=i===0&&first>=0?first:flags,c=0;if(g&256){d=u32(q);q+=4}if(g&512){z=u32(q);q+=4}if(g&1024){fl=u32(q);q+=4}if(g&2048){c=v.getInt32(q);q+=4}
    if(pos+z>b.length)throw 0;frames.push({time,d,z,c,key:!(fl&0x10000),pos});time+=d;pos+=z}})}));
 if(!frames.length||!frames[0].key)throw 0;
 /* A frame lasts until the next one starts, also across pieces. */
 frames.forEach((x,i)=>{if(i+1<frames.length)x.d=Math.max(0,frames[i+1].time-x.time)});
 const scale=x=>u32(x.s+(b[x.s]?20:12)),total=frames.reduce((a,x)=>a+x.d,0),movie=Math.round(total/scale(mdhd)*scale(mvhd));
 const join=parts=>{const out=new Uint8Array(parts.reduce((a,x)=>a+x.length,0));let o=0;parts.forEach(x=>{out.set(x,o);o+=x.length});return out};
 const ints=a=>{const out=new Uint8Array(a.length*4),d=new DataView(out.buffer);a.forEach((x,i)=>x<0?d.setInt32(i*4,x):d.setUint32(i*4,x));return out};
 const box=(t,...parts)=>{const body=join(parts);return join([ints([body.length+8]),Uint8Array.from(t,c=>c.charCodeAt(0)),body])},copy=x=>b.slice(x.o,x.e);
 /* mvhd, tkhd and mdhd with the length filled in; the field is 4 or 8 bytes, depending on the box version. */
 const timed=(x,at0,at1,val)=>{const out=copy(x),d=new DataView(out.buffer),h=x.s-x.o;if(b[x.s]){d.setUint32(h+at1,Math.floor(val/4294967296));d.setUint32(h+at1+4,val>>>0)}else d.setUint32(h+at0,val);return out};
 const runs=k=>{const out=[];frames.forEach(x=>{const l=out[out.length-1];if(l&&l[1]===x[k])l[0]++;else out.push([1,x[k]])});return[out.length,...out.flat()]};
 const cts=frames.some(x=>x.c),keys=frames.map((x,i)=>x.key?i+1:0).filter(Boolean);
 const head=at=>box('moov',timed(mvhd,16,24,movie),box('trak',timed(tkhd,20,28,movie),box('mdia',timed(mdhd,16,24,total),
  ...kids(mdia.s,mdia.e).filter(x=>x.t==='hdlr').map(copy),box('minf',...kids(minf.s,minf.e).filter(x=>x.t!=='stbl').map(copy),
   box('stbl',copy(get(stbl,'stsd')),box('stts',ints([0,...runs('d')])),...(cts?[box('ctts',ints([0x1000000,...runs('c')]))]:[]),
    box('stss',ints([0,keys.length,...keys])),box('stsc',ints([0,1,1,frames.length,1])),box('stsz',ints([0,0,frames.length,...frames.map(x=>x.z)])),box('stco',ints([0,1,at])))))));
 const ftyp=box('ftyp',Uint8Array.from('isom',c=>c.charCodeAt(0)),ints([512]),Uint8Array.from('isomiso2avc1mp41',c=>c.charCodeAt(0)));
 const at=ftyp.length+head(0).length+8;return join([ftyp,head(at),box('mdat',...frames.map(x=>b.subarray(x.pos,x.pos+x.z)))])}
/* By now the click is too long ago for the share menu, which needs a fresh one: the button shares the finished
   video. Without a share menu it is downloaded straight away, as a data: URL like the image. */
function videoReady(file,main,status){main.disabled=false;main.textContent=label();
 if(canShare('mp4')){status.textContent=t.share_video_ready;
  main.onclick=()=>navigator.share({files:[file]}).catch(e=>{if(!e||e.name!=='AbortError')save()});return}
 save();
 function save(){const rd=new FileReader();rd.onload=()=>{if(!box)return;download(rd.result,file.name);saved(main);
   status.textContent=ios()?t.share_video_ready:android()?t.share_saved_android:t.share_video_saved};rd.readAsDataURL(file)}
 main.onclick=save}
function hide(){run++;if(box){box.remove();box=null}document.documentElement.classList.remove('shx-open');
 removeEventListener('resize',sizePreview);removeEventListener('keydown',esc,true);removeEventListener('popstate',hide)}
/* The card is one step in the history, so the phone's back button closes it instead of leaving the report. */
function close(){const step=history.state&&history.state.hirShare;hide();if(step)history.back()}
/* While the card is open, keys must not page through the report behind it. */
function esc(e){if(e.key==='Escape'){e.stopPropagation();close()}else if(['ArrowLeft','ArrowRight','PageUp','PageDown','[',']'].includes(e.key))e.stopPropagation()}
btn.onclick=()=>{if(box)return;if(!S.style)S.style=guessStyle();box=el('div',{className:'shx'});box.setAttribute('role','dialog');
 box.setAttribute('aria-modal','true');document.body.append(box);
 /* The report behind keeps still: its scroll snapping would otherwise take over the swipes in the card sheet. */
 document.documentElement.classList.add('shx-open');addEventListener('resize',sizePreview);addEventListener('keydown',esc,true);
 history.pushState({hirShare:1},'');addEventListener('popstate',hide);
 const fonts=['600 40px Fraunces','italic 400 40px Fraunces','500 40px Fraunces','400 20px Inter','500 20px Inter'];
 Promise.all(fonts.map(f=>document.fonts.load(f))).catch(()=>{}).finally(()=>{if(box)render()})};
})();
"""
