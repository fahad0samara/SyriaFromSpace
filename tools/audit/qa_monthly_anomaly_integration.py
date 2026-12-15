"""Browser QA for the unified monthly anomaly / winter-season linkage."""
from pathlib import Path
import csv,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
with (ROOT/"outputs/reports/governorate_monthly_anomalies.csv").open(encoding="utf-8-sig",newline="") as f: source=list(csv.DictReader(f))
report={"checks":[],"errors":[]}
with sync_playwright() as p:
    browser=p.chromium.launch(channel="msedge",headless=True,args=["--disable-gpu","--no-sandbox"])
    page=browser.new_page(viewport={"width":1440,"height":1000})
    page.on("pageerror",lambda e: report["errors"].append(str(e)))
    page.on("console",lambda m: report["errors"].append("console: "+m.text) if m.type=="error" else None)
    page.goto("http://127.0.0.1:8765/index.html",wait_until="domcontentloaded",timeout=30000)
    page.wait_for_function("document.querySelector('#app') && !document.querySelector('#app').hidden && document.querySelector('#ext-mode')",timeout=30000)
    page.wait_for_timeout(1800)
    page.locator("#ext-mode").select_option("monthly"); page.wait_for_timeout(800)
    months=page.locator("#ext-value option").evaluate_all("xs=>xs.map(x=>x.value)")
    assert len(months)==7 and months[0]=="2024-10" and months[-1]=="2025-04",months
    report["checks"].append({"name":"season_filters_months","count":len(months),"first":months[0],"last":months[-1]})
    page.locator("#ext-value").select_option("2025-01"); page.wait_for_timeout(400)
    assert page.locator("#season").input_value()=="2024-2025"
    report["checks"].append({"name":"month_syncs_season","month":"2025-01","season":"2024-2025"})
    page.locator("#season").select_option("2023-2024"); page.wait_for_timeout(600)
    assert page.locator("#ext-value").input_value()=="2023-10"
    report["checks"].append({"name":"season_resets_month","month":"2023-10"})
    page.locator("#governorate").select_option("SY10"); page.wait_for_timeout(400)
    page.locator("#ext-value").select_option("2024-02"); page.wait_for_timeout(1000)
    summary=page.locator("#ext-summary").inner_text()
    expected=next(x for x in source if x["adm1_pcode"]=="SY10" and x["month"]=="2024-02")
    assert f"{float(expected['precipitation_zscore']):.2f}" in summary and f"{float(expected['ndvi_zscore']):.2f}" in summary,(summary,expected)
    traces=page.locator("#ext-chart").evaluate("el=>el.data.map(t=>({name:t.name,n:t.x.length,first:t.x[0],last:t.x[t.x.length-1]}))")
    assert len(traces)==2 and all("z-score" in t["name"] and t["n"]==168 for t in traces),traces
    report["checks"].append({"name":"governorate_monthly_anomalies","governorate":"Tartous","month":"2024-02","rain_z":expected["precipitation_zscore"],"ndvi_z":expected["ndvi_zscore"],"chart":traces})
    page.locator("#governorate").select_option("ALL"); page.wait_for_timeout(800)
    national=page.locator("#ext-summary").inner_text()
    expected_rows=[x for x in source if x["month"]=="2024-02"]
    exp_r=sum(float(x["precipitation_zscore"]) for x in expected_rows)/len(expected_rows)
    exp_n=sum(float(x["ndvi_zscore"]) for x in expected_rows)/len(expected_rows)
    assert f"{exp_r:.2f}" in national and f"{exp_n:.2f}" in national,(national,exp_r,exp_n)
    report["checks"].append({"name":"national_unweighted_governorate_mean","month":"2024-02","rain_z":round(exp_r,4),"ndvi_z":round(exp_n,4)})
    page.locator("#language-toggle").click(); page.wait_for_timeout(700)
    assert "\u0634\u0630\u0648\u0630 \u0627\u0644\u0645\u0637\u0631 \u0627\u0644\u0645\u0639\u064a\u0627\u0631\u064a" in page.locator("#ext-summary").inner_text()
    report["checks"].append({"name":"arabic_monthly_labels","passed":True})
    page.locator("#ext-mode").select_option("rain-events"); page.wait_for_timeout(900)
    assert page.locator("#ext-value").input_value()==page.locator("#season").input_value()
    report["checks"].append({"name":"seasonal_event_mode_preserved","season":page.locator("#ext-value").input_value()})
    page.screenshot(path=str(ROOT/"outputs/reports/unified_monthly_anomaly_timeline_qa.png"),full_page=True)
    browser.close()
assert not report["errors"],report["errors"]
(ROOT/"outputs/reports/unified_monthly_anomaly_timeline_qa.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=True,indent=2))
