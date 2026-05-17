# -*- coding: utf-8 -*-
"""
数据清洗转换预处理模块
"""

import pymysql
import pandas as pd
import re
import sys
sys.path.append('../crawler')
from config import MYSQL_CONFIG


class DataPreprocessor:
    """数据预处理类"""
    
    def __init__(self):
        self.db_conn = None
        self.raw_data = None
        self.cleaned_data = None
        
    def connect_db(self):
        """连接数据库"""
        try:
            self.db_conn = pymysql.connect(**MYSQL_CONFIG)
            print("✓ 数据库连接成功")
            return True
        except Exception as e:
            print(f"✗ 数据库连接失败: {e}")
            return False
    
    def close_db(self):
        """关闭数据库连接"""
        if self.db_conn:
            self.db_conn.close()
            print("✓ 数据库连接已关闭")
    
    def load_raw_data(self):
        """从数据库加载原始数据"""
        print("\n>>> 加载原始数据...")
        sql = "SELECT * FROM house_raw"
        try:
            self.raw_data = pd.read_sql(sql, self.db_conn)
            print(f"✓ 加载完成,共 {len(self.raw_data)} 条记录")
            return True
        except Exception as e:
            print(f"✗ 加载数据失败: {e}")
            return False
    
    def parse_house_type(self, house_type):
        """解析户型: 3室2厅1卫 -> (3, 2, 1)"""
        if pd.isna(house_type) or not house_type:
            return 0, 0, 0
        
        room_match = re.search(r'(\d+)\s*室', str(house_type))
        hall_match = re.search(r'(\d+)\s*厅', str(house_type))
        bath_match = re.search(r'(\d+)\s*卫', str(house_type))
        
        room_num = int(room_match.group(1)) if room_match else 0
        hall_num = int(hall_match.group(1)) if hall_match else 0
        bath_num = int(bath_match.group(1)) if bath_match else 0
        
        return room_num, hall_num, bath_num
    
    def parse_floor(self, floor_info):
        """解析楼层信息: 中楼层(共18层) -> ('中', 18)"""
        if pd.isna(floor_info) or not floor_info:
            return '', 0
        
        floor_str = str(floor_info)
        
        # 楼层高低
        if '低' in floor_str:
            floor_level = '低'
        elif '中' in floor_str:
            floor_level = '中'
        elif '高' in floor_str:
            floor_level = '高'
        else:
            floor_level = '中'
        
        # 总楼层数
        total_match = re.search(r'共(\d+)层', floor_str)
        total_floor = int(total_match.group(1)) if total_match else 0
        
        return floor_level, total_floor
    
    def parse_district(self, area_str):
        """从area字段解析行政区"""
        district_map = {
            '洛龙': '洛龙区', '新区': '洛龙区', '关林': '洛龙区', '龙门': '洛龙区',
            '西工': '西工区', '王城': '西工区',
            '老城': '老城区', '东关': '老城区', '西关': '老城区',
            '涧西': '涧西区', '南昌路': '涧西区', '牡丹广场': '涧西区',
            '瀍河': '瀍河区', '启明': '瀍河区',
            '吉利': '吉利区'
        }
        
        if pd.isna(area_str):
            return '其他'
        
        for key, district in district_map.items():
            if key in str(area_str):
                return district
        return '其他'
    
    def decoration_to_level(self, decoration):
        """装修情况转换为数值等级"""
        decoration_map = {
            '毛坯': 1, '简装': 2, '简单装修': 2,
            '精装': 3, '精装修': 3, 
            '豪装': 4, '豪华装修': 4
        }
        
        if pd.isna(decoration):
            return 2
        
        for key, level in decoration_map.items():
            if key in str(decoration):
                return level
        return 2
    
    def calculate_building_age(self, year_str):
        """计算房龄"""
        if pd.isna(year_str) or not year_str:
            return 10  # 默认10年
        
        try:
            year = int(re.search(r'(\d{4})', str(year_str)).group(1))
            age = 2024 - year
            return max(1, min(age, 50))  # 限制在1-50年
        except:
            return 10
    
    def clean_data(self):
        """清洗数据"""
        print("\n>>> 开始数据清洗...")
        
        if self.raw_data is None or len(self.raw_data) == 0:
            print("✗ 无原始数据可清洗")
            return False
        
        cleaned_list = []
        
        for idx, row in self.raw_data.iterrows():
            try:
                # 解析户型
                room_num, hall_num, bath_num = self.parse_house_type(row['house_type'])
                
                # 解析楼层
                floor_level, total_floor = self.parse_floor(row['floor'])
                
                # 解析区域
                district = self.parse_district(row['area'])
                
                # 装修等级
                decoration_level = self.decoration_to_level(row['decoration'])
                
                # 房龄
                building_age = self.calculate_building_age(row['building_year'])
                
                # 过滤异常数据
                building_area = float(row['building_area']) if pd.notna(row['building_area']) else 0
                total_price = float(row['total_price']) if pd.notna(row['total_price']) else 0
                unit_price = float(row['unit_price']) if pd.notna(row['unit_price']) else 0
                
                # 数据有效性检查
                if building_area <= 0 or building_area > 1000:
                    continue
                if total_price <= 0 or total_price > 5000:
                    continue
                if unit_price <= 0 or unit_price > 100000:
                    continue
                
                cleaned_list.append({
                    'raw_id': row['id'],
                    'community': row['community'] if pd.notna(row['community']) else '',
                    'district': district,
                    'area': row['area'] if pd.notna(row['area']) else '',
                    'room_num': room_num,
                    'hall_num': hall_num,
                    'bathroom_num': bath_num,
                    'building_area': building_area,
                    'floor_level': floor_level,
                    'total_floor': total_floor,
                    'orientation': row['orientation'] if pd.notna(row['orientation']) else '',
                    'decoration_level': decoration_level,
                    'building_age': building_age,
                    'total_price': total_price,
                    'unit_price': unit_price
                })
                
            except Exception as e:
                print(f"  ✗ 清洗第 {idx} 条数据失败: {e}")
                continue
        
        self.cleaned_data = pd.DataFrame(cleaned_list)
        print(f"✓ 清洗完成,有效数据 {len(self.cleaned_data)} 条")
        return True
    
    def save_cleaned_data(self):
        """保存清洗后的数据到数据库"""
        print("\n>>> 保存清洗后数据...")
        
        if self.cleaned_data is None or len(self.cleaned_data) == 0:
            print("✗ 无数据可保存")
            return False
        
        # 先清空表
        try:
            with self.db_conn.cursor() as cursor:
                cursor.execute("TRUNCATE TABLE house_cleaned")
            self.db_conn.commit()
        except Exception as e:
            print(f"  清空表失败: {e}")
        
        sql = """
        INSERT INTO house_cleaned (raw_id, community, district, area, room_num, 
                                  hall_num, bathroom_num, building_area, floor_level,
                                  total_floor, orientation, decoration_level, 
                                  building_age, total_price, unit_price)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        inserted = 0
        try:
            with self.db_conn.cursor() as cursor:
                for _, row in self.cleaned_data.iterrows():
                    cursor.execute(sql, (
                        row['raw_id'], row['community'], row['district'], 
                        row['area'], row['room_num'], row['hall_num'], 
                        row['bathroom_num'], row['building_area'], row['floor_level'],
                        row['total_floor'], row['orientation'], row['decoration_level'],
                        row['building_age'], row['total_price'], row['unit_price']
                    ))
                    inserted += 1
            
            self.db_conn.commit()
            print(f"✓ 保存完成,共 {inserted} 条记录")
            return True
            
        except Exception as e:
            print(f"✗ 保存数据失败: {e}")
            self.db_conn.rollback()
            return False
    
    def show_statistics(self):
        """显示数据统计信息"""
        if self.cleaned_data is None:
            return
        
        print("\n" + "=" * 60)
        print("数据统计信息")
        print("=" * 60)
        
        print(f"\n总记录数: {len(self.cleaned_data)}")
        
        print("\n--- 数值型字段统计 ---")
        print(self.cleaned_data[['building_area', 'total_price', 'unit_price', 
                                  'room_num', 'building_age']].describe())
        
        print("\n--- 区域分布 ---")
        print(self.cleaned_data['district'].value_counts())
        
        print("\n--- 户型分布 ---")
        print(self.cleaned_data['room_num'].value_counts().sort_index())
        
        print("\n--- 装修等级分布 ---")
        print(self.cleaned_data['decoration_level'].value_counts().sort_index())
    
    def run(self):
        """运行数据预处理"""
        print("=" * 60)
        print("洛阳市二手房数据预处理")
        print("=" * 60)
        
        if not self.connect_db():
            return None
        
        try:
            if not self.load_raw_data():
                return None
            
            if not self.clean_data():
                return None
            
            if not self.save_cleaned_data():
                return None
            
            self.show_statistics()
            
            return self.cleaned_data
            
        finally:
            self.close_db()


if __name__ == '__main__':
    preprocessor = DataPreprocessor()
    data = preprocessor.run()

