# -*- coding: utf-8 -*-
"""
案例2：利用 Selenium 模拟鼠标/点击翻页操作，爬取软科中国大学排名网页并存储
教材：实验4 动态网页爬取（任选其二 之 案例2）
目标网址：https://www.shanghairanking.cn/rankings/bcur/2025
技术点：ActionChains 模拟鼠标、显式等待、CSS 选择器解析表格、
        csv 模块存储数据、分页循环抓取
"""
import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options

URL = "https://www.shanghairanking.cn/rankings/bcur/2025"
PAGES = 5          # 爬取页数（每页30条，5页共150条；改大可爬更多）


def open_browser(headless=True):
    """① 定义浏览器驱动函数：创建 Edge 实例（Selenium 4 自动管理 msedgedriver）"""
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,900")
    options.add_argument("--disable-blink-features=AutomationControlled")
    driver = webdriver.Edge(options=options)
    driver.set_page_load_timeout(60)
    return driver


def get_page(driver, url):
    """② 发送请求：打开软科排名页面，等待表格数据渲染完成"""
    driver.get(url)
    WebDriverWait(driver, 30).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "table tr"))
    )
    time.sleep(1.5)
    return driver


def parse_page(driver):
    """③ 解析数据：用 CSS 选择器定位 table>tr，提取每行的 6 列数据"""
    rows_data = []
    trs = driver.find_elements(By.CSS_SELECTOR, "table tr")
    for tr in trs[1:]:                              # 跳过表头行
        tds = tr.find_elements(By.CSS_SELECTOR, "td")
        if len(tds) < 6:
            continue
        rank = tds[0].text.strip()                  # 排名
        name = tds[1].text.strip().replace("\n", " ")  # 学校名称（中英文+标签）
        province = tds[2].text.strip()              # 省份
        category = tds[3].text.strip()              # 类型
        score = tds[4].text.strip()                 # 总分
        rank_score = tds[5].text.strip()            # 排名得分
        rows_data.append([rank, name, province, category, score, rank_score])
    return rows_data


def click_next_page(driver, page_no):
    """④ 模拟鼠标翻页：用 ActionChains 将鼠标移动到页码并点击"""
    wait = WebDriverWait(driver, 20)
    # 通过链接文本定位页码（如 "2"），用 ActionChains 模拟真实鼠标点击
    page_link = wait.until(
        EC.element_to_be_clickable((By.XPATH, f'//li[@title="{page_no}"]//a'))
    )
    action = ActionChains(driver)
    action.move_to_element(page_link).click().perform()   # 模拟鼠标移动+点击
    time.sleep(1.5)                                       # 等待新一页数据渲染
    return driver


def save_csv(all_data, path="data/shanghairanking.csv"):
    """⑤ 数据存储：将全部页的数据一次性写入 CSV（utf-8-sig 便于 Excel 打开）"""
    header = ["排名", "学校名称", "省份", "类型", "总分", "排名得分"]
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(all_data)
    return path


def main():
    driver = open_browser(headless=True)
    all_data = []
    try:
        get_page(driver, URL)                        # 打开第 1 页
        for page in range(1, PAGES + 1):
            data = parse_page(driver)                # 解析当前页
            all_data.extend(data)
            print(f"第 {page} 页：获取 {len(data)} 条，累计 {len(all_data)} 条")
            if page < PAGES:
                click_next_page(driver, page + 1)    # 模拟鼠标翻到下一页
        path = save_csv(all_data)                    # 存储到 CSV
        print(f"爬取完成，共 {len(all_data)} 条，已保存到 {path}")
        print("前 5 条：")
        for row in all_data[:5]:
            print("  ", row[:3])
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
