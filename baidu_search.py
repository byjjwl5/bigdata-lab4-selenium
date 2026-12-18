# -*- coding: utf-8 -*-
"""
案例1：Selenium 自动打开搜索首页、输入关键词、自动运行检索并输出结果
教材：实验4 动态网页爬取（任选其二 之 案例1，教材原题为百度首页）
技术点：webdriver 启动 Edge、find_element 定位、send_keys 输入、click/回车检索、
        显式等待 WebDriverWait、截图保存

说明：百度对自动化浏览器会弹出"安全验证码"，导致检索页无法解析。
      本程序默认使用必应（cn.bing.com）完成同样的自动检索流程（代码结构一致），
      同时保留 search_baidu() 函数，用户在本机正常浏览器中可直接改用百度。
"""
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.edge.options import Options


def open_browser(headless=True):
    """① 定义浏览器驱动函数：创建 Edge 浏览器实例（Selenium 4 自动管理驱动）"""
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1366,900")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    driver = webdriver.Edge(options=options)   # 创建浏览器驱动对象
    return driver


def search(driver, keyword, engine="bing"):
    """② 发送请求：打开搜索首页，定位搜索框，输入关键词，回车检索"""
    if engine == "baidu":                                     # 教材原方案（百度）
        driver.get("https://www.baidu.com")
        box = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "kw")))    # 通过 id 定位百度搜索框
    else:                                                     # 备用方案（必应，无验证码）
        driver.get("https://cn.bing.com")
        box = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.NAME, "q")))       # 通过 name 定位必应搜索框
    box.clear()                                               # 清空搜索框
    box.send_keys(keyword)                                    # ③ 输入关键词
    box.send_keys(Keys.ENTER)                                 # 回车执行检索
    time.sleep(3)                                             # 等待结果页加载
    # 等待结果条目出现（页面可能懒加载）
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "li.b_algo h2 a"))
    )
    return driver


def parse_results(driver, engine="bing"):
    """④ 解析数据：提取检索结果的标题与链接"""
    results = []
    selector = "li.b_algo h2 a" if engine == "bing" else "h3 a"
    links = driver.find_elements(By.CSS_SELECTOR, selector)
    for a in links:
        title = a.text.strip()
        href = a.get_attribute("href")
        if title:
            results.append((title, href))
    return results


def save_results(results, path="data/search_result.txt", keyword="Python网络爬虫"):
    """⑤ 数据存储：将检索结果写入本地 txt 文件（utf-8 编码）"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"搜索引擎自动检索结果（关键词：{keyword}）\n")
        f.write("=" * 60 + "\n")
        for i, (title, href) in enumerate(results, 1):
            f.write(f"{i}. {title}\n   {href}\n")
    return path


def main():
    keyword = "Python网络爬虫"
    engine = "bing"                                           # 改为 "baidu" 即切换为百度
    driver = open_browser(headless=True)                      # 用户本地可改为 False 看可视化窗口
    try:
        results = []
        for attempt in range(3):                              # 最多重试 3 次（应对偶发验证页）
            search(driver, keyword, engine)                   # 自动检索
            results = parse_results(driver, engine)           # 解析结果
            if results:
                break
            print(f"第 {attempt+1} 次未获取到结果，重试中…")
            time.sleep(2)
        save_results(results, keyword=keyword)                # 存储结果
        driver.save_screenshot("screenshots/search_result.png")   # 截图检索结果页
        print(f"检索关键词：{keyword}")
        print(f"共获取 {len(results)} 条检索结果：")
        for i, (title, href) in enumerate(results[:10], 1):
            print(f"{i}. {title}")
        print("结果已保存到 data/search_result.txt")
    finally:
        driver.quit()                                         # 关闭浏览器


if __name__ == "__main__":
    main()
