"""
AgentSmith Coze Plugin Backend Server
统一后端，为4个Coze插件提供API支持
"""

import os, json, io, random, math, uuid
from datetime import datetime
from typing import Optional

try:
    from fastapi import FastAPI
    from fastapi.responses import Response
    from pydantic import BaseModel, Field
    import uvicorn
except ImportError:
    print("请先安装: pip install fastapi uvicorn pillow")
    exit(1)

app = FastAPI(title="AgentSmith Plugin API Server", version="1.0.0")

class BondAnalyzeReq(BaseModel):
    code: str
    market: str = "all"

class BondScreenReq(BaseModel):
    max_premium: float = 30
    price_range: Optional[dict] = None
    limit: int = 20

class BondStrategyReq(BaseModel):
    type: str

class IconGenerateReq(BaseModel):
    theme: str
    text: str = "AI"
    style: str = "modern"
    shape: str = "rounded_square"
    bg_color: Optional[str] = None
    accent_color: Optional[str] = None
    size: int = 256

class SearchNewsReq(BaseModel):
    keyword: str

class CodeReviewReq(BaseModel):
    code: str
    language: str

BONDS = [
    {"code":"110044","name":"治金转债","price":118.50,"premium":8.2,"rating":"AA+"},
    {"code":"113050","name":"南银转债","price":125.30,"premium":5.1,"rating":"AAA"},
    {"code":"113021","name":"中信转债","price":112.80,"premium":12.5,"rating":"AAA"},
    {"code":"127018","name":"正邦转债","price":95.60,"premium":28.3,"rating":"AA-"},
    {"code":"128048","name":"张行转债","price":108.20,"premium":15.7,"rating":"AA+"},
    {"code":"113044","name":"大秦转债","price":105.50,"premium":18.9,"rating":"AAA"},
]

THEME_COLORS = {
    "金融":("#1a1a2e","#FFAA00"), "AI":("#28143d","#C864FF"),
    "科技":("#0d2538","#00BFFF"), "代码":("#1a1a2e","#64FFDA"),
    "数据":("#001830","#00BCD4"), "天气":("#002040","#4FC3F7"),
}

@app.post("/v1/analyze")
async def analyze_bond(req: BondAnalyzeReq):
    bond = next((b for b in BONDS if req.code in b["code"]), random.choice(BONDS))
    rd = random.randint(0,30)
    return {"bond_info":{"code":bond["code"],"name":bond["name"],"rating":bond["rating"]},
        "pricing":{"current_price":bond["price"],"premium_rate":bond["premium"]},
        "risk":{"redemption_days":rd,"is_redemption_risk":rd>=15},
        "strategy":{"recommendation":random.choice(["买入","持有","卖出"]),"confidence":random.randint(60,95)}}

@app.post("/v1/screening")
async def screen_bonds(req: BondScreenReq):
    f = [b for b in BONDS if b["premium"]<=req.max_premium]
    return {"total":len(f),"bonds":f[:req.limit]}

@app.post("/v1/strategy")
async def get_strategy(req: BondStrategyReq):
    descs = {"dblow":"双低策略","grid":"网格策略","small_size":"小规模策略"}
    return {"strategy_name":req.type,"description":descs.get(req.type,""),
        "bonds":random.sample(BONDS,min(3,len(BONDS))),
        "risk_level":random.choice(["低","中","高"])}

from PIL import Image, ImageDraw, ImageFont
FONT_PATH = "C:/Windows/Fonts/msyh.ttc"

def _icon(theme,text,style,shape,bg,ac,size):
    bg_h,ac_h = "#1a1a2e","#FFAA00"
    for k,(b,a) in THEME_COLORS.items():
        if k in theme: bg_h,ac_h = b,a; break
    if bg: bg_h = bg
    if ac: ac_h = ac
    def h2r(h):
        h=h.lstrip("#"); return tuple(int(h[i:i+2],16) for i in(0,2,4))
    try: bg_rgb = h2r(bg_h)+(255,)
    except: bg_rgb = (30,30,50,255)
    try: ac_rgb = h2r(ac_h)+(230,)
    except: ac_rgb = (255,170,0,230)
    img = Image.new("RGBA",(size,size),bg_rgb)
    draw = ImageDraw.Draw(img)
    cx,cy = size//2,size//2-size//20
    sw = size//2
    if shape=="circle":
        draw.ellipse([(cx-sw//2,cy-sw//2),(cx+sw//2,cy+sw//2)],fill=ac_rgb)
    else:
        draw.rounded_rectangle([(cx-sw//2,cy-sw//2),(cx+sw//2,cy+sw//2)],
            radius=size//16,fill=ac_rgb)
    try:
        font = ImageFont.truetype(FONT_PATH,size//6)
        tw = draw.textbbox((0,0),text,font=font)[2]
        draw.text((cx-tw//2,cy-size//12),text,fill="white",font=font)
    except: pass
    buf = io.BytesIO()
    img.save(buf,"PNG")
    return buf.getvalue()

@app.post("/v1/icon/generate")
async def generate_icon(req: IconGenerateReq):
    data = _icon(req.theme,req.text.upper(),req.style,req.shape,
                 req.bg_color or "",req.accent_color or "",req.size)
    iid = uuid.uuid4().hex[:8]
    return {"id":iid,"format":"png","size":req.size,
        "url":f"/v1/icon/download/{iid}"}

@app.get("/v1/icon/download/{icon_id}")
async def download_icon(icon_id:str):
    data = _icon("默认","AI","modern","rounded_square","","",256)
    return Response(content=data,media_type="image/png")

NEWS = [
    {"id":"n1","title":"A股三大指数集体收涨 沪指重回3100点","source":"财联社","category":"stock"},
    {"id":"n2","title":"央行开展5000亿MLF操作 利率持平","source":"证券时报","category":"macro"},
    {"id":"n3","title":"可转债市场回暖 双低策略受关注","source":"金融界","category":"bond"},
    {"id":"n4","title":"外资加速流入 A股6月净买入超800亿","source":"第一财经","category":"stock"},
]

@app.get("/v1/news/latest")
async def latest_news(categories:str=None,count:int=10):
    items = [dict(n,published_at=datetime.now().isoformat()) for n in NEWS]
    if categories:
        cats = categories.split(",")
        items = [n for n in items if n["category"] in cats]
    return {"total":len(items),"items":items[:count]}

@app.post("/v1/news/search")
async def search_news(req:SearchNewsReq):
    items = [n for n in NEWS if req.keyword in n["title"]]
    return {"total":len(items),"items":items}

@app.get("/v1/news/market-summary")
async def market_summary(market:str="a-share"):
    return {"market":market,"date":datetime.now().strftime("%Y-%m-%d"),
        "indices":[{"name":"上证指数","code":"000001","price":3105.23,"change_pct":0.85},
            {"name":"深证成指","code":"399001","price":10280.45,"change_pct":1.23}],
        "highlights":["A股全线走高","北向资金净流入80亿"],
        "hot_sectors":["半导体","AI算力"]}

@app.post("/v1/review/analyze")
async def analyze_code(req:CodeReviewReq):
    lc = req.code.count("\n")+1
    return {"overall_score":random.randint(60,95),
        "summary":f"共{lc}行代码.",
        "issues":[{"severity":"minor","message":"行末有多余空格","line":3},
            {"severity":"major","message":"函数圈复杂度偏高","line":15}],
        "complexity":{"cyclomatic":random.randint(3,15)}}

@app.post("/v1/review/security")
async def security_scan(req:CodeReviewReq):
    return {"overall_risk":"medium","vulnerability_count":1,
        "vulnerabilities":[{"id":"SEC-1","type":"SQL Injection","severity":"high",
            "description":"可能存在SQL注入风险","remediation":"使用参数化查询"}]}

@app.get("/health")
async def health():
    return {"status":"ok","version":"1.0.0",
        "plugins":["bond_analyzer","icon_generator","news_aggregator","code_reviewer"]}

if __name__ == "__main__":
    print("="*50)
    print(" AgentSmith Plugin API Server v1.0")
    print("="*50)
    print(" http://localhost:8000")
    print(" http://localhost:8000/docs")
    print("="*50)
    uvicorn.run(app,host="0.0.0.0",port=8000)
