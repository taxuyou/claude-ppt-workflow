// example/web.py 화면을 Playwright로 실제로 눌러 가며 프레임을 찍는다.
// usage: node record.cjs <url> <frames_dir>   (NODE_PATH에 playwright 1.65가 있어야 함)
// 결과: frames_dir/000.png ... 와 각 프레임의 표시 시간(ms) durations.json
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

const [url, out] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
for (const f of fs.readdirSync(out)) if (/\.(png|json)$/.test(f)) fs.unlinkSync(path.join(out, f));

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1000, height: 625 }, deviceScaleFactor: 1 });
  const durations = [];
  let pos = { x: 640, y: 300 };

  const shot = async (ms) => {
    await page.screenshot({ path: path.join(out, String(durations.length).padStart(3, "0") + ".png") });
    durations.push(ms);
  };
  // 화면 녹화에는 마우스 포인터가 찍히지 않으므로, 실제 마우스 위치에 화살표를 그려 둔다.
  const drawCursor = (p) => page.evaluate(({ x, y }) => {
    let c = document.getElementById("demo-cursor");
    if (!c) {
      c = document.createElement("div");
      c.id = "demo-cursor";
      c.style.cssText = "position:fixed;left:0;top:0;width:18px;height:26px;pointer-events:none;z-index:99999";
      c.innerHTML = '<svg width="18" height="26" viewBox="0 0 18 26"><path d="M1 1 L1 20 L6 15.5 L9.5 24 L13 22.5 L9.5 14.5 L16 14.5 Z" fill="#1f2328" stroke="#ffffff" stroke-width="1.5" stroke-linejoin="round"/></svg>';
      document.body.append(c);
    }
    c.style.transform = `translate(${x - 1}px, ${y - 1}px)`;
  }, p);
  // fx, fy: 요소 안에서 누를 위치(0~1). 포인터가 글자를 가리지 않도록 오른쪽 아래를 누른다.
  const moveTo = async (selector, { fx = 0.85, fy = 0.75, steps = 5, ms = 60 } = {}) => {
    const box = await page.locator(selector).first().boundingBox();
    const to = { x: box.x + box.width * fx, y: box.y + box.height * fy };
    for (let i = 1; i <= steps; i++) {
      const t = i / steps, e = 1 - (1 - t) * (1 - t);
      const p = { x: pos.x + (to.x - pos.x) * e, y: pos.y + (to.y - pos.y) * e };
      await page.mouse.move(p.x, p.y);
      await drawCursor(p);
      if (i < steps) await shot(ms);
    }
    pos = to;
  };
  const click = async () => { await page.mouse.down(); await page.mouse.up(); };
  const imagesLoaded = (sel) => page.waitForFunction(
    (s) => [...document.querySelectorAll(s)].every((i) => i.complete && i.naturalWidth > 0), sel);

  await page.goto(url, { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  await imagesLoaded("#ref");
  await drawCursor(pos);
  await shot(800);                                   // 시작 화면

  await moveTo("#rules-btn");
  await click();
  await page.waitForSelector("#rules:not([hidden])");
  await shot(1400);                                  // 기준이 나옴

  await moveTo("#build-btn");
  await click();
  await page.waitForFunction(() => document.body.dataset.phase !== "start");
  await shot(450);                                   // build_example.py 실행 중
  await page.waitForFunction(() => document.body.dataset.phase !== "building", null, { timeout: 120000 });
  if (await page.evaluate(() => document.body.dataset.phase === "rendering")) await shot(550);
  await page.waitForFunction(() => document.body.dataset.phase === "done", null, { timeout: 300000 });
  await imagesLoaded(".thumb img, #ref");
  await shot(1500);                                  // 3장 + 규칙 검사 결과

  await moveTo(".thumb.ready", { fx: 0.5, fy: 0.85 }); // 크게 볼 때 포인터가 슬라이드 빈 곳에 오도록
  await shot(250);                                   // 썸네일에 올림
  await click();
  await imagesLoaded("#zoom-img");
  await shot(2300);                                  // 크게 보기

  await click();                                     // 닫기
  await moveTo("#pptx", { fx: 0.93, fy: 0.8, steps: 4 });
  await shot(3000);                                  // PPTX 받기와 개수

  fs.writeFileSync(path.join(out, "durations.json"), JSON.stringify(durations));
  console.log(`${durations.length} frames, ${durations.reduce((a, b) => a + b, 0) / 1000} s`);
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
