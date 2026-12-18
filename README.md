# 大数据采集与处理 - 实验4 动态网页爬取（Selenium）

使用 `selenium` 驱动 Edge 浏览器完成的两个动态网页爬取案例：
- 案例1：自动打开搜索首页、输入关键词、自动检索并保存结果（教材原题为百度首页，因百度反爬验证码改用必应）
- 案例2：模拟鼠标点击翻页，爬取软科中国大学排名（2025）并保存 CSV

## 环境依赖

```bash
pip install -r requirements.txt
```

说明：Selenium 4 自带 Selenium Manager，会自动下载与 Edge 版本匹配的 msedgedriver 驱动，无需手动配置驱动路径（教材中 D:/msedgedriver64/msedgedriver.exe 的方式为旧版 Selenium 写法）。

## 文件说明

| 文件 | 说明 |
|------|------|
| `baidu_search.py` | 案例1：Selenium 自动检索（默认必应，可切换百度） |
| `ruanke_ranking.py` | 案例2：软科中国大学排名翻页爬取 |
| `data/search_result.txt` | 案例1输出结果（9条检索结果） |
| `data/shanghairanking.csv` | 案例2输出结果（5页150条排名数据） |
| `screenshots/` | 运行截图（检索结果页、软科排名页） |

## 运行方式

```bash
python baidu_search.py      # 案例1：自动检索
python ruanke_ranking.py    # 案例2：排名翻页爬取
```

## 核心实现思路

1. **启动浏览器**：`webdriver.Edge(options)` 创建驱动对象，Options 配置 headless、窗口大小、反检测参数。
2. **定位与交互**：`find_element(By.ID/NAME/CSS_SELECTOR/XPATH)` 定位元素，`send_keys` 输入，`Keys.ENTER` 回车，`ActionChains.move_to_element().click().perform()` 模拟真实鼠标点击翻页。
3. **显式等待**：`WebDriverWait(driver, timeout).until(EC.presence_of_element_located(...))` 等待动态渲染的数据加载完成，这是爬取动态网页的关键。
4. **数据解析**：`find_elements(By.CSS_SELECTOR, "table tr")` 定位表格行，逐个读取 `td` 单元格文本。
5. **数据存储**：`csv.writer` + `utf-8-sig` 编码写入 CSV，Excel 可直接打开中文不乱码。

## 运行结果

- 案例1：成功检索关键词"Python网络爬虫"，获取 9 条结果（标题+链接）。
- 案例2：模拟鼠标翻页爬取软科排名前 5 页共 150 条数据（排名、学校名称、省份、类型、总分、排名得分）。
