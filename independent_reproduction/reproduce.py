import ast
import csv
import re
import statistics
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
BASE = 'https://dataplus.macaotourism.gov.mo/Indicator/'
URLS = {
    'arrivals': BASE + 'VisitorsSummary/SummaryBar?periodtype=M&start=241&end=333&lang=E',
    'occupancy': BASE + 'HotelOccupancyRate/HotelOccupancyBar?periodtype=M&start=241&end=333&hotelclass=80&lang=E',
}

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; education research)'})
    with urllib.request.urlopen(req, timeout=45) as res:
        html = res.read().decode('utf-8')
    categories = re.search(r'scategories:\s*(\[[^\]]+\])', html)
    values = re.search(r"id:\s*'Total_Value'[\s\S]{0,2500}?data:\s*(\[[^\]]+\])", html)
    if not categories or not values:
        raise ValueError('Could not find the expected data series; the website format may have changed.')
    return ast.literal_eval(categories.group(1)), ast.literal_eval(values.group(1).replace('null', 'None'))

def refresh():
    dates, arrivals = fetch(URLS['arrivals'])
    dates2, occupancy = fetch(URLS['occupancy'])
    if dates != dates2 or len(dates) != 93 or any(x is None for x in arrivals + occupancy):
        raise ValueError('Missing or mismatched observations; data not overwritten.')
    with (ROOT / 'monthly_snapshot.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['month', 'visitor_arrivals', 'hotel_occupancy_percent'])
        w.writerows(zip(dates, arrivals, occupancy))

def chart(rows, key, filename, title, y_label, divisor, colors):
    image = Image.new('RGB', (1500, 750), 'white'); d = ImageDraw.Draw(image)
    font_path = 'C:/Windows/Fonts/arial.ttf'; bold_path = 'C:/Windows/Fonts/arialbd.ttf'
    def font(n,bold=False):
        try: return ImageFont.truetype(bold_path if bold else font_path,n)
        except OSError: return ImageFont.load_default()
    data = [float(row[key]) / divisor for row in rows]; ymax = max(data) * 1.1
    left, top, right, bottom = 150, 115, 1410, 610
    d.text((left, 30),title,fill='black',font=font(32,True)); d.text((left,75),y_label,fill='#333333',font=font(20))
    for i in range(6):
        v=ymax*i/5; y=bottom-(bottom-top)*i/5
        d.line((left,y,right,y), fill='#dddddd',width=2); d.text((15,y-11),f'{v:,.1f}',fill='#333333',font=font(20))
    pts=[(left+i*(right-left)/92,bottom-v/ymax*(bottom-top)) for i,v in enumerate(data)]
    d.line(pts,fill=colors,width=4)
    for i in range(0,93,12):
        x=left+i*(right-left)/92; d.text((x-14,bottom+14),str(2019+i//12),fill='#333333',font=font(20))
    d.text((left,690),'Source: Macao Government Tourism Office, Data+; DSEC statistics. Jan 2019–Sep 2026.',fill='#333333',font=font(18))
    image.save(ROOT / filename)

def analyze():
    with (ROOT/'monthly_snapshot.csv').open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
    if len(rows)!=93 or rows[0]['month']!='2019 Jan' or rows[-1]['month']!='2026 Sep': raise ValueError('Unexpected coverage')
    groups=[('2019',rows[:12]),('2020-2022',rows[12:48]),('2023-2026-09',rows[48:])]
    with (ROOT/'period_summary.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f); w.writerow(['period','months','mean_monthly_arrivals','mean_hotel_occupancy_percent'])
        for name,part in groups:
            a=statistics.mean(float(r['visitor_arrivals']) for r in part); o=statistics.mean(float(r['hotel_occupancy_percent']) for r in part)
            w.writerow([name,len(part),round(a,2),round(o,4)]); print(f'{name}: n={len(part)}, arrivals={a:,.0f}, occupancy={o:.4f}%')
    chart(rows,'visitor_arrivals','arrivals.png','Macao visitor arrivals by month, 2019–Sep 2026','Visitor arrivals (millions)',1000000,'#2157a0')
    chart(rows,'hotel_occupancy_percent','occupancy.png','Macao hotel occupancy by month, 2019–Sep 2026','Occupancy rate (%)',1,'#a84b15')
    print('Wrote period_summary.csv and two charts from the snapshot.')

if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('--refresh', action='store_true',help='Retrieve latest published values before analysis; source may revise historical data.')
    if parser.parse_args().refresh: refresh()
    analyze()
