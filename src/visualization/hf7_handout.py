"""Build HF7 with reportlab and Poppler (pdftoppm) from the repository root."""
import csv
import json
import subprocess
from pathlib import Path

from reportlab import rl_config
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[2]
SITE = "https://jingjingzhang1.github.io/Bay-Area-in-Motion/"
NAVY, BLUE, ORANGE = "#142f46", "#226887", "#a34b1e"
GRAY, RULE = "#415566", "#c7d4da"


def rows(name):
    with (ROOT / "outputs/tables" / name).open(newline="") as source:
        return list(csv.DictReader(source))


def build():
    concentration = rows("ck2_concentration_trends.csv")
    shares = {int(r["year"]): float(r["top_10_share_pct"]) for r in concentration}
    sf = {int(r["year"]): r for r in rows("hy2a_county_2017_2023.csv")
          if r["county_name"] == "San Francisco"}
    bands = rows("hf2a_county_period_means.csv")
    changes = []
    for band in ("CE01", "CE02", "CE03"):
        totals = {}
        for period in ("pre", "post"):
            group = [r for r in bands if r["earnings_band"] == band and r["period"] == period]
            if len({r["county_fips"] for r in group}) != 9 or len(group) != 9:
                raise ValueError("Expected one observation for each of nine counties")
            totals[period] = sum(float(r["mean_annual_net_jobs"]) for r in group)
        changes.append(totals["post"] - totals["pre"])

    folder = ROOT / "outputs/handout"
    folder.mkdir(exist_ok=True, parents=True)
    stem = folder / "hf7_exhibition_handout"
    rl_config.useA85 = False
    c = canvas.Canvas(str(stem.with_suffix(".pdf")), pagesize=letter, invariant=True)
    c.setTitle("Bay Area in Motion")
    _, height = letter

    def text(x, top, value, size=10, font="Helvetica", color=NAVY, right=False):
        c.setFillColor(HexColor(color))
        c.setFont(font, size)
        draw = c.drawRightString if right else c.drawString
        draw(x, height - top, value)

    def line(x, y, end_x, end_y, color=RULE, weight=.7):
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(weight)
        c.line(x, height-y, end_x, height-end_y)

    def dot(x, y, color):
        c.setFillColor(HexColor(color))
        c.circle(x, height-y, 2.6, stroke=0, fill=1)

    def paragraph(x, top, value, max_width, size=10.3, lead=14):
        words = []
        for word in value.split():
            trial = " ".join(words + [word])
            if words and c.stringWidth(trial, "Helvetica", size) > max_width:
                text(x, top, " ".join(words), size)
                words = []
                top += lead
            words.append(word)
        text(x, top, " ".join(words), size)

    text(30, 32, "UC Berkeley  /  CYPLAN 101  /  Fall 2026", 9.5, "Helvetica-Bold")
    text(582, 32, "Group 404: Static Not Found   /   MTC Project #4", 9, right=True)
    text(27, 91, "Bay Area in Motion", 53, "Helvetica-Bold")
    text(31, 115, "Mapping Daytime Population Changes in the Bay Area, 2017–2023", 15)
    text(31, 133, "Team: Hanzhen Yu, Jingjing Zhang, Chiahao Ku, Happy Feng", 9.3, color=GRAY)
    line(31, 148, 581, 148, NAVY, 1.1)
    text(31, 168, "Research question", 10, "Helvetica-Bold", ORANGE)
    paragraph(153, 168, "How did commuting patterns, job centers and daytime population change across the nine San Francisco Bay Area counties between 2017 and 2023, and how do the findings change with geographic scale (county, city and census tract)?", 427, 10.4, 13)

    # Print the actual CK4b map layer using its embedded GEOIDs and 2023 classes.
    html = (ROOT / "docs/maps/job_center_classification.html").read_text()
    start = html.index("const data = ") + len("const data = ")
    geometry, _ = json.JSONDecoder().raw_decode(html, start)
    palette = {"Job Center": "#aa491d", "Balanced Area": "#b3c0c4",
               "Bedroom Community": "#e0e7e8"}
    def project(lon, lat):
        return 62 + (lon + 123.54)*89, 467 - (lat-36.89)*114
    for feature in geometry["features"]:
        c.setFillColor(HexColor(palette[feature["properties"]["categories"]["2023"]]))
        c.setStrokeColor(HexColor("#82969c"))
        c.setLineWidth(.12)
        path = c.beginPath()
        for polygon in feature["geometry"]["coordinates"]:
            for ring in polygon:
                for idx, (lon, lat) in enumerate(ring):
                    x, y = project(lon, lat)
                    if idx == 0:
                        path.moveTo(x,height-y)
                    else:
                        path.lineTo(x,height-y)
                path.close()
        c.drawPath(path, fill=1, stroke=1, fillMode=0)

    # City reference points use geographic coordinates, with labels outside dense tracts.
    for name, lon, lat, lx, ly in [
        ("San Francisco", -122.4194, 37.7749, 42, 353),
        ("Oakland", -122.2711, 37.8044, 257, 341),
        ("San Jose", -121.8863, 37.3382, 130, 446),
    ]:
        x,y = project(lon,lat)
        end = lx-3 if lx>x else lx+c.stringWidth(name,"Helvetica-Bold",8)+3
        line(x,y,end,ly-2,NAVY,.65)
        c.setFillColor(HexColor(NAVY))
        c.circle(x,height-y,1.6,stroke=0,fill=1)
        text(lx,ly,name,8,"Helvetica-Bold")

    text(31,217,"Employment geography",13,"Helvetica-Bold")
    text(31,231,"2023   /   Nine counties",9,color=GRAY)
    for x,(key,label) in zip([31,114,193],[
            ("Job Center","Job center"),("Balanced Area","Balanced"),("Bedroom Community","Residential")]):
        c.setFillColor(HexColor(palette[key]))
        c.rect(x,height-484,9,8,fill=1,stroke=0)
        text(x+13,484,label,8.5)
    paragraph(31,500,"Map: workplace / residence jobs per tract. Job centers have ratios ≥1.25; residential tracts ≤0.80. Source: Census LODES and MTC Vital Signs.",275,8.2,10)
    text(322,222,"Jobs stayed concentrated",17,"Helvetica-Bold")
    paragraph(322,243,f"The busiest tenth of tracts held {shares[2023]:.1f}% of workplace jobs in 2023, close to {shares[2019]:.1f}% in 2019. The map shows where workplaces outnumbered resident-held jobs.",253,10.3,13.5)
    text(322,291,"Top 10% share of workplace jobs",8.8,"Helvetica-Bold")
    for i in range(7):
        x=328+i*39
        y=321-(shares[2017+i]-59)*15
        if i: line(px,py,x,y,BLUE,1.4)
        dot(x,y,BLUE)
        px,py=x,y
    text(322,338,f"2017   {shares[2017]:.1f}%",8.3)
    text(572,338,f"{shares[2023]:.1f}%   2023  /  Census LODES",8.3,right=True)
    text(322,375,"San Francisco’s daytime gap",16,"Helvetica-Bold")
    gap=float(sf[2023]["daytime_proxy_lodes"])-float(sf[2023]["daytime_proxy_acs"])
    paragraph(322,395,f"The estimates nearly matched in 2019. By 2023, the survey placed {gap:,.0f} fewer people in the city during the day than employer records implied.",250,10.3,13)
    for key,label,color,dashed in [("daytime_proxy_lodes","LODES",BLUE,False),("daytime_proxy_acs","ACS",ORANGE,True)]:
        a,b=[float(sf[year][key])/1e6 for year in (2019,2023)]
        y1,y2=447+(1.15-a)*200,447+(1.15-b)*200
        if dashed: c.setDash(3,2)
        line(328,y1,449,y2,color,1.6)
        c.setDash()
        dot(449,y2,color)
        text(458,y2+3,f"{label}  {b:.3f}m",9,"Helvetica-Bold",color)
    text(325,441,"~1.15m",8.4)
    text(324,495,"2019",8.4)
    text(440,495,"2023",8.4)
    text(322,511,"Daytime estimates. Sources: ACS 1-year and LODES.",8.2,color=GRAY)

    line(31,533,581,533,NAVY,.8)
    text(29,581,f"{changes[2]:+,.0f}",47,"Helvetica-Bold",ORANGE)
    text(31,603,"Growth in high-earnings net jobs",13,"Helvetica-Bold")
    paragraph(31,622,"Growth in the workplace surplus from the pre- to post-pandemic period was concentrated in jobs paying over $3,333 per month.",267,10.2,13)
    text(322,555,"Change in mean annual net jobs",11,"Helvetica-Bold")
    zero=459
    line(zero,567,zero,626,GRAY,.7)
    for i,(label,v) in enumerate(zip(["$1,250 or less","$1,251–$3,333","Over $3,333"],changes)):
        y=579+i*20
        text(322,y+3,label,9.1)
        end=zero+v/1450
        line(zero,y,end,y,BLUE if v<0 else ORANGE,6)
        text(end+5 if v>0 else end-5,y+3,f"{v:+,.0f}",8.8,"Helvetica-Bold",right=v<0)
    text(322,643,"Monthly earnings, nine counties. Source: LODES.",8.2,color=GRAY)
    text(31,676,"Methods & limitations",10.5,"Helvetica-Bold")
    paragraph(31,692,"LODES counts primary jobs across 1,765 tracts. Net jobs equal workplace jobs (WAC) minus resident-held jobs (RAC). Daytime estimates add that balance, or the American Community Survey’s worker balance, to resident population.",331,9.1,11.3)
    paragraph(31,742,"Periods: 2017–19, 2020–21 and 2022–23. Employer and survey locations differ with remote work; neither measures attendance. Fixed earnings cutoffs ignore inflation. County totals mask local differences.",331,9.1,11.3)
    text(380,688,"Explore the project",11,"Helvetica-Bold")
    text(380,708,"Maps, figures and",9.2)
    text(380,721,"research notes",9.2)
    text(380,746,"jingjingzhang1.github.io/",8.6,color=BLUE)
    text(380,759,"Bay-Area-in-Motion/",8.6,color=BLUE)
    qr=QrCodeWidget(SITE,barWidth=75,barHeight=75)
    renderPDF.draw(Drawing(75,75,qr),c,507,height-757)
    c.linkURL(SITE,(378,height-763,583,height-672),relative=0)
    c.showPage()
    c.save()
    subprocess.run(["pdftoppm","-png","-singlefile","-r","300",str(stem.with_suffix(".pdf")),str(stem)],check=True)


if __name__ == "__main__":
    build()
