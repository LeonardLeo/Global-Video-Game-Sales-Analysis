from pathlib import Path
import base64
from playwright.sync_api import sync_playwright, expect
from interactive_report import build
path=build()
out=Path("results/browser")
out.mkdir(parents=True,exist_ok=True)
def capture(page,name):
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
    data=page.screenshot(path=str(out/(name+".jpg")),type="jpeg",quality=80,full_page=True)
    enc=base64.b64encode(data).decode()
    for i in range(0,len(enc),6000):print(f"CAPTURE {name} {i} {enc[i:i+6000]}")
with sync_playwright() as pw:
    b=pw.chromium.launch()
    page=b.new_page(viewport={"width":1440,"height":900})
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.route("http**/*",lambda route:route.abort())
    page.goto(path.resolve().as_uri())
    expect(page.locator("#n")).to_have_text("16,327")
    expect(page.locator("#lead")).to_have_text("PS2")
    capture(page,"desktop")
    page.locator("#region").select_option("8")
    page.locator("#platform").select_option("DS")
    assert int(page.locator("#n").inner_text().replace(",","")) < 16327
    capture(page,"filtered")
    page.locator("#search").fill("zzzzzzzzzzzzz")
    expect(page.locator("#status")).to_have_text("0 matching releases")
    page.locator("#reset").click()
    expect(page.locator("#n")).to_have_text("16,327")
    page.set_viewport_size({"width":390,"height":844})
    capture(page,"mobile")
    assert not errors,errors
    b.close()
print("Browser companion validation passed")
