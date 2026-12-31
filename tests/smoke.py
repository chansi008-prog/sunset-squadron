"""자동 점검: 오류 없이 공중전과 세 코스가 진행되는지 확인한다. 지도마다 한 번씩 돈다.
지도 하나만: python3 tests/smoke.py 0 (노을 바위산) / 1 (푸른 산악)
준비: pip install playwright && playwright install chromium   (인터넷 연결 필요)"""
import pathlib, sys
from playwright.sync_api import sync_playwright

page_url = (pathlib.Path(__file__).resolve().parent.parent / "index.html").as_uri()
BOT = """([ci])=>{const j=__jet;j.ci=ci;j.di=1;document.getElementById('go').click();let k=0,res=null;
while(j.race&&k++<30000){const r=j.race,G=j.G;if(r.t>0&&!r.fin){const g=r.C.gates[r.gi%r.C.gates.length],d=g.p.clone().sub(G.p).normalize().applyQuaternion(G.q.clone().invert()),c=v=>Math.max(-1,Math.min(1,v));
j.inp.x=c(d.x*2.2);j.inp.y=c(d.y*2.2);j.inp.b=G.bst>.3?1:0;j.inp.g=1}if(r.fin)res=[r.C.name,r.pos,r.total,r.sc];j.step(.02)}return res}"""
# 맥은 실제 그래픽, 그 밖에는 소프트웨어 그래픽으로 돌린다
GPU = ["--use-angle=metal"] if sys.platform == "darwin" else ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
GPU.append("--ignore-gpu-blocklist")
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(args=GPU)
    for m in sys.argv[1:] or ["0", "1"]:
        pg = b.new_page(viewport={"width": 390, "height": 760})
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" and "ERR_" not in m.text else None)
        pg.add_init_script("window.requestAnimationFrame=()=>0")  # 그리기는 멈추고 진행만 시험
        pg.add_init_script(f"localStorage.setItem('jet-map','{m}')")
        pg.goto(page_url)
        pg.wait_for_function("window.__jet", timeout=60000, polling=200)
        pg.click("#mF"); pg.click("#go")
        print("지도", m, "공중전:", pg.evaluate("()=>{const j=__jet;for(let i=0;i<900;i++)j.step(.02);j.frameRender(0,0);return{편대:j.G.wave,체력:Math.round(j.G.hp)}}"))
        pg.click("#exit"); pg.click("#quit"); pg.click("#mR")
        for ci in range(3):
            r = pg.evaluate(BOT, [ci])
            print("레이스:", r)
            if not r: errors.append(f"지도 {m} 코스 {ci} 완주 실패")
    b.close()
print("오류:", errors or "없음")
sys.exit(1 if errors else 0)
