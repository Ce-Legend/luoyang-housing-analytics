# -*- coding: utf-8 -*-
"""
百姓网洛阳二手房爬虫
URL: https://luoyang.baixing.com/ershoufang/
注意：价格字段使用字体加密，暂时跳过
"""

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import csv
import os
import re

# 已有数据集，用于去重
existing_keys = set()

def load_existing_data():
    """加载已有数据的key用于去重"""
    global existing_keys
    csv_files = ['luoyang_ershoufang.csv', 'luoyang_chengjiao.csv', 
                 'luoyang_anjuke.csv', 'luoyang_fang.csv']
    
    for csv_file in csv_files:
        if os.path.exists(csv_file):
            try:
                with open(csv_file, 'r', encoding='utf-8-sig') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        xiaoqu = row.get('小区', '')
                        huxing = row.get('户型', '')
                        mianji = row.get('面积', '')
                        zongjia = row.get('总价', row.get('成交价', ''))
                        if xiaoqu and huxing:
                            key = (xiaoqu, huxing, mianji, zongjia)
                            existing_keys.add(key)
            except:
                pass
    
    print(f"已加载 {len(existing_keys)} 条已有数据用于去重")

def parse_detail(detail_text):
    """解析详情文本"""
    result = {
        '户型': '',
        '面积': '',
        '朝向': '',
        '楼层': '',
        '建成年份': ''
    }
    
    if not detail_text:
        return result
    
    # 户型: 3室2厅1卫
    huxing_match = re.search(r'(\d+室\d*厅?\d*卫?)', detail_text)
    if huxing_match:
        result['户型'] = huxing_match.group(1)
    
    # 面积: 120平米 或 120.5平米
    mianji_match = re.search(r'([\d.]+)\s*平米?', detail_text)
    if mianji_match:
        result['面积'] = mianji_match.group(1) + '平米'
    
    # 朝向: 南北 南 东南等
    chaoxiang_match = re.search(r'[/\s](东南|东北|西南|西北|南北|东西|南|北|东|西)[/\s]', detail_text)
    if chaoxiang_match:
        result['朝向'] = chaoxiang_match.group(1)
    
    # 楼层: 低层 中层 高层
    louceng_match = re.search(r'(低层|中层|高层)(?:\[共(\d+)层\])?', detail_text)
    if louceng_match:
        result['楼层'] = louceng_match.group(0)
    
    # 建成年份
    year_match = re.search(r'(\d{4})年建', detail_text)
    if year_match:
        result['建成年份'] = year_match.group(1)
    
    return result

def parse_location(detail_text):
    """解析位置信息"""
    result = {
        '小区': '',
        '区域': '',
        '地址': ''
    }
    
    if not detail_text:
        return result
    
    # 区域: [老城] [涧西-xxx]
    area_match = re.search(r'\[([^\]]+)\]', detail_text)
    if area_match:
        area_full = area_match.group(1)
        if '-' in area_full:
            parts = area_full.split('-', 1)
            result['区域'] = parts[0]
            result['地址'] = parts[1] if len(parts) > 1 else ''
        else:
            result['区域'] = area_full
    
    # 小区名在区域前面
    if area_match:
        before_area = detail_text[:area_match.start()].strip()
        if before_area:
            result['小区'] = before_area.strip()
    
    return result

def crawl(max_pages=20):
    """爬取百姓网洛阳二手房"""
    
    load_existing_data()
    
    options = uc.ChromeOptions()
    options.add_argument('--lang=zh-CN')
    options.add_argument('--ignore-certificate-errors')
    driver = uc.Chrome(options=options, version_main=142)
    
    csv_file = 'luoyang_baixing.csv'
    fieldnames = ['标题', '小区', '区域', '地址', '户型', '面积', '朝向', '楼层', 
                  '建成年份', '总价', '单价', '来源', '链接']
    
    # 检查文件是否存在，决定是否写入header
    file_exists = os.path.exists(csv_file)
    
    total_saved = 0
    page_keys = set()  # 当前页的key
    high_dup_count = 0  # 连续高重复率页数
    
    try:
        with open(csv_file, 'a', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()
            
            for page in range(1, max_pages + 1):
                if page == 1:
                    url = 'https://luoyang.baixing.com/ershoufang/'
                else:
                    url = f'https://luoyang.baixing.com/ershoufang/?page={page}'
                
                print(f"\n>>> 第 {page} 页: {url}")
                driver.get(url)
                time.sleep(3)
                
                # 等待列表加载
                try:
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, 'li.listing-ad'))
                    )
                except:
                    print("  列表加载超时，跳过")
                    continue
                
                # 获取房源列表
                items = driver.find_elements(By.CSS_SELECTOR, 'li.listing-ad')
                print(f"  找到 {len(items)} 条房源")
                
                if not items:
                    print("  无房源，结束")
                    break
                
                page_saved = 0
                page_dup = 0
                
                for item in items:
                    try:
                        # 标题和链接
                        title_elem = item.find_element(By.CSS_SELECTOR, 'a.ad-title')
                        title = title_elem.text.strip()
                        link = title_elem.get_attribute('href')
                        
                        # 详情
                        details = item.find_elements(By.CSS_SELECTOR, 'div.ad-item-detail')
                        detail1 = details[0].text if len(details) > 0 else ''
                        detail2 = details[1].text if len(details) > 1 else ''
                        
                        # 解析
                        info = parse_detail(detail1)
                        loc = parse_location(detail2)
                        
                        # 如果第一行没有小区，尝试从标题提取
                        if not loc['小区'] and title:
                            loc['小区'] = title[:20]  # 取标题前20字符作为小区
                        
                        # 去重key
                        key = (loc['小区'], info['户型'], info['面积'], '')
                        
                        if key in existing_keys or key in page_keys:
                            page_dup += 1
                            continue
                        
                        page_keys.add(key)
                        existing_keys.add(key)
                        
                        row = {
                            '标题': title,
                            '小区': loc['小区'],
                            '区域': loc['区域'],
                            '地址': loc['地址'],
                            '户型': info['户型'],
                            '面积': info['面积'],
                            '朝向': info['朝向'],
                            '楼层': info['楼层'],
                            '建成年份': info['建成年份'],
                            '总价': '',  # 价格被加密，暂时留空
                            '单价': '',
                            '来源': '百姓网',
                            '链接': link
                        }
                        
                        writer.writerow(row)
                        page_saved += 1
                        total_saved += 1
                        
                    except Exception as e:
                        continue
                
                f.flush()
                
                # 计算重复率
                total_page = page_saved + page_dup
                dup_rate = page_dup / total_page if total_page > 0 else 0
                print(f"  本页保存: {page_saved}, 重复: {page_dup}, 重复率: {dup_rate:.1%}")
                print(f"  累计保存: {total_saved}")
                
                # 连续3页高重复率则停止
                if dup_rate >= 0.8:
                    high_dup_count += 1
                    if high_dup_count >= 3:
                        print(f"\n连续 {high_dup_count} 页重复率超过80%，停止爬取")
                        break
                else:
                    high_dup_count = 0
                
                time.sleep(2)
        
        print(f"\n===== 爬取完成 =====")
        print(f"共保存 {total_saved} 条新数据到 {csv_file}")
        
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        driver.quit()

if __name__ == '__main__':
    crawl(max_pages=20)

