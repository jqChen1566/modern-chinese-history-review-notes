from pathlib import Path
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options

ROOT = Path(r"D:\project\中国近代史复习")
url = (ROOT / "中国近代史纲要复习资料.html").as_uri()
options = Options()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
driver = webdriver.Edge(options=options)
try:
    driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {"width": 1366, "height": 900, "deviceScaleFactor": 1, "mobile": False})
    driver.get(url)
    counts = driver.execute_script(
        "return {details: document.querySelectorAll('details.answer').length, groups: document.querySelectorAll('.toc-group').length, tables: document.querySelectorAll('.table-wrap').length, open: [...document.querySelectorAll('details.answer')].filter(d => d.open).length};"
    )
    print("desktop_counts", counts)
    assert counts == {"details": 37, "groups": 17, "tables": 31, "open": 37}

    driver.execute_script("document.getElementById('collapseAll').click();")
    assert driver.execute_script("return [...document.querySelectorAll('details.answer')].filter(d => d.open).length;") == 0
    driver.execute_script("document.getElementById('expandAll').click();")
    assert driver.execute_script("return [...document.querySelectorAll('details.answer')].filter(d => d.open).length;") == 37
    print("collapse_expand PASS")

    driver.execute_script(
        "const i=document.getElementById('searchInput'); i.value='甲午战争'; i.dispatchEvent(new Event('input',{bubbles:true}));"
    )
    time.sleep(0.4)
    result = driver.execute_script(
        "return {hidden: document.getElementById('searchPanel').hidden, count: document.querySelectorAll('#searchPanel .search-result').length, marks: document.querySelectorAll('#searchPanel mark').length};"
    )
    print("search", result)
    assert not result["hidden"] and result["count"] > 0 and result["marks"] > 0
    driver.execute_script("document.querySelector('#searchPanel .search-result').click();")
    time.sleep(0.2)
    assert driver.execute_script("return document.getElementById('searchPanel').hidden;")
    print("search_click PASS")

    driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {"width": 390, "height": 844, "deviceScaleFactor": 1, "mobile": False})
    driver.get(url)
    mobile = driver.execute_script(
        "return {innerWidth: innerWidth, clientWidth: document.documentElement.clientWidth, scrollWidth: document.documentElement.scrollWidth, contentRight: document.querySelector('.content').getBoundingClientRect().right};"
    )
    print("mobile_layout", mobile)
    assert mobile["scrollWidth"] <= mobile["clientWidth"] + 1
    driver.find_element(By.ID, "menuToggle").click()
    time.sleep(0.3)
    menu = driver.execute_script(
        "return {open: document.getElementById('sidebar').classList.contains('open'), toggleDisplay: getComputedStyle(document.getElementById('menuToggle')).display, closeDisplay: getComputedStyle(document.getElementById('sidebarClose')).display};"
    )
    print("mobile_menu", menu)
    assert menu["open"] and menu["toggleDisplay"] == "none" and menu["closeDisplay"] == "block"
    driver.find_element(By.ID, "sidebarClose").click()
    time.sleep(0.3)
    assert not driver.execute_script("return document.getElementById('sidebar').classList.contains('open');")
    print("mobile_menu_close PASS")
finally:
    driver.quit()
