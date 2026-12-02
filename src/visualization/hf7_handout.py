"""Build HF7 with reportlab and Poppler (pdftoppm) from the repository root."""
import csv
import subprocess
from pathlib import Path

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
    c = canvas.Canvas(str(stem.with_suffix(".pdf")), pagesize=letter, invariant=True)
    c.setTitle("Bay Area in Motion")
    width, height = letter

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

    text(34, 35, "UC Berkeley  |  CYPLAN 101  |  Fall 2026", 10, "Helvetica-Bold", BLUE)
    text(578, 35, "Group 404: Static Not Found  /  MTC Project #4", 9.5, right=True)
    text(32, 81, "Bay Area in Motion", 43, "Times-Bold")
    text(34, 105, "Mapping Daytime Population Changes in the Bay Area, 2017–2023", 15)
    text(34, 125, "Team: Hanzhen Yu, Jingjing Zhang, Chiahao Ku, Happy Feng", 9.6, color=GRAY)
    line(34, 139, 578, 139, BLUE, 1.5)
    text(34, 157, "RESEARCH QUESTION", 9, "Helvetica-Bold", ORANGE)
    paragraph(34, 176, "How did commuting patterns, job centers and daytime population change across the nine San Francisco Bay Area counties between 2017 and 2023, and how do the findings change with geographic scale (county, city and census tract)?", 543, 12, 15)

    def section(top, topic, title, body, caption):
        line(34, top, 578, top)
        text(34, top+17, topic, 9, "Helvetica-Bold", BLUE)
        text(34, top+39, title, 16, "Times-Bold")
        paragraph(34, top+57, body, 232)
        text(284, top+17, caption, 9.4, "Helvetica-Bold")

    section(218, "H1   /   JOB CENTERS", "Jobs stayed concentrated",
            f"The top tenth of tracts held {shares[2019]:.1f}% of workplace jobs in 2019 and {shares[2023]:.1f}% in 2023. The regional share briefly peaked in 2020.",
            "Share of jobs in the top 10% of tracts")
    def share_y(value):
        return 304 - (value-59)*31
    for value in [59, 60]:
        y = share_y(value)
        text(312, y+3, f"{value}%", 8.6, right=True)
        line(317,y,567,y)
    last = None
    for year in range(2017,2024):
        x,y = 324+(year-2017)*39,share_y(shares[year])
        if last:
            line(*last,x,y,BLUE,1.7)
        dot(x,y,BLUE)
        if year in (2017,2019,2021,2023):
            text(x-10,322,str(year),8.5)
        last=x,y
    text(284,338,"Annual tract rankings across nine counties. Source: Census LODES.",8,color=GRAY)

    gap = float(sf[2023]["daytime_proxy_lodes"]) - float(sf[2023]["daytime_proxy_acs"])
    section(350, "H2   /   DAYTIME POPULATION", "Two estimates diverged",
            f"San Francisco’s estimates nearly matched in 2019. By 2023, ACS placed {gap:,.0f} fewer people there during the day than the employer-based estimate.",
            "San Francisco daytime population (millions)")
    for x,year in [(323,2019),(446,2023)]:
        text(x-10,449,str(year),8.5)
    for key,label,color,dash in [('daytime_proxy_lodes','LODES',BLUE,False),('daytime_proxy_acs','ACS',ORANGE,True)]:
        a,b = [float(sf[y][key])/1e6 for y in (2019,2023)]
        y1,y2 = [384+(1.15-v)*293 for v in (a,b)]
        if dash:
            c.setDash(4,3)
        line(323,y1,446,y2,color,1.8)
        c.setDash()
        dot(446,y2,color)
        text(454,y2+3,f"{label}   {b:.3f}m",9.5,"Helvetica-Bold",color)
    text(326,380,"Both ~1.15m",8.3)
    text(284,466,"Endpoint estimates. Sources: Census ACS 1-year and LODES.",8,color=GRAY)

    section(479, "H3   /   EARNINGS", "The surplus shifted up",
            f"The workplace surplus grew by {changes[2]:,.0f} jobs in the highest earnings band. In both lower bands the surplus narrowed.",
            "Change in mean annual net jobs, pre to post")
    zero=427
    line(zero,506,zero,564,GRAY,.7)
    for i,(label,v) in enumerate(zip(["$1,250 or less","$1,251–$3,333","Over $3,333"],changes)):
        y=516+i*19
        text(284,y+3,label,9.3)
        end=zero+v/1100
        line(zero,y,end,y,BLUE if v<0 else ORANGE,7)
        text(end+5 if v>0 else end-5,y+3,f"{v:+,.0f}",9.3,"Helvetica-Bold",right=v<0)
    text(284,584,"Monthly earnings; nine-county totals. Source: Census LODES.",8,color=GRAY)

    line(34,599,578,599)
    text(34,618,"DATA & METHODS",9,"Helvetica-Bold",BLUE)
    paragraph(34,635,"Census LODES counts primary jobs in 1,765 census tracts. Net jobs equal workplace jobs (WAC) minus jobs held by residents (RAC). The American Community Survey (ACS) reports workers’ locations. Daytime estimates add the workplace–residence balance to resident population.",544,10,13)
    paragraph(34,679,"Periods: pre (2017–19), during (2020–21) and post (2022–23).",540,10)
    text(34,704,"LIMITATIONS",9,"Helvetica-Bold",BLUE)
    paragraph(34,721,"Employer addresses and surveyed work locations can differ with remote work. Neither directly measures attendance. Fixed earnings bands ignore inflation; county totals can hide tract differences.",306,9.6,12.4)
    text(353,702,"Explore the project",15,"Times-Bold")
    text(353,720,"Scan for maps and figures",9.3)
    text(353,740,"jingjingzhang1.github.io/",9.2,color=BLUE)
    text(353,754,"Bay-Area-in-Motion/",9.2,color=BLUE)
    qr=QrCodeWidget(SITE,barWidth=68,barHeight=68)
    renderPDF.draw(Drawing(68,68,qr),c,511,height-759)
    c.linkURL(SITE,(350,height-762,580,height-684),relative=0)
    c.showPage()
    c.save()
    subprocess.run(["pdftoppm","-png","-singlefile","-r","300",str(stem.with_suffix(".pdf")),str(stem)],check=True)


if __name__ == "__main__":
    build()
