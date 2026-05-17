# -*- coding: utf-8 -*-
"""
数据可视化模块 - 绘制三种类型图表
"""

import pymysql
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns
import numpy as np
import os
import sys
sys.path.append('../crawler')
from config import MYSQL_CONFIG

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False

# 设置图表风格
plt.style.use('seaborn-v0_8-whitegrid')


class DataVisualizer:
    """数据可视化类"""
    
    def __init__(self, output_dir='./output'):
        self.db_conn = None
        self.data = None
        self.output_dir = output_dir
        
        # 创建输出目录
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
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
    
    def load_data(self):
        """加载清洗后的数据"""
        print("\n>>> 加载数据...")
        sql = "SELECT * FROM house_cleaned"
        try:
            self.data = pd.read_sql(sql, self.db_conn)
            print(f"✓ 加载完成,共 {len(self.data)} 条记录")
            return True
        except Exception as e:
            print(f"✗ 加载数据失败: {e}")
            return False
    
    def plot_bar_chart(self):
        """
        图表1: 柱状图 - 各区域房源数量和平均房价
        """
        print("\n>>> 生成柱状图...")
        
        # 过滤掉空值
        data_filtered = self.data.dropna(subset=['district', 'unit_price', 'total_price'])
        
        # 统计各区域数据
        district_stats = data_filtered.groupby('district').agg({
            'id': 'count',
            'unit_price': 'mean',
            'total_price': 'mean'
        }).reset_index()
        district_stats.columns = ['区域', '房源数量', '平均单价', '平均总价']
        district_stats = district_stats.sort_values('房源数量', ascending=False)
        # 只取前10个区域
        district_stats = district_stats.head(10)
        
        # 创建双Y轴图表
        fig, ax1 = plt.subplots(figsize=(12, 6))
        
        x = np.arange(len(district_stats))
        width = 0.35
        
        # 柱状图 - 房源数量
        bars1 = ax1.bar(x - width/2, district_stats['房源数量'], width, 
                       label='房源数量', color='#3498db', alpha=0.8)
        ax1.set_xlabel('区域', fontsize=12)
        ax1.set_ylabel('房源数量 (套)', fontsize=12, color='#3498db')
        ax1.tick_params(axis='y', labelcolor='#3498db')
        ax1.set_xticks(x)
        ax1.set_xticklabels(district_stats['区域'], fontsize=10)
        
        # 在柱状图上显示数值
        for bar, val in zip(bars1, district_stats['房源数量']):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5, 
                    f'{int(val)}', ha='center', va='bottom', fontsize=9)
        
        # 第二个Y轴 - 平均单价
        ax2 = ax1.twinx()
        bars2 = ax2.bar(x + width/2, district_stats['平均单价'], width, 
                       label='平均单价', color='#e74c3c', alpha=0.8)
        ax2.set_ylabel('平均单价 (元/㎡)', fontsize=12, color='#e74c3c')
        ax2.tick_params(axis='y', labelcolor='#e74c3c')
        
        # 在柱状图上显示数值
        for bar, val in zip(bars2, district_stats['平均单价']):
            if pd.notna(val):
                ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 100, 
                        f'{int(val)}', ha='center', va='bottom', fontsize=9, color='#e74c3c')
        
        plt.title('洛阳市各区域二手房数量与平均价格对比', fontsize=14, fontweight='bold')
        
        # 合并图例
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right')
        
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'bar_chart.png')
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ 柱状图已保存: {filepath}")
    
    def plot_pie_chart(self):
        """
        图表2: 饼图 - 户型分布
        """
        print("\n>>> 生成饼图...")
        
        # 统计户型分布
        room_counts = self.data['room_num'].value_counts().sort_index()
        
        # 创建标签
        labels = [f'{r}室' for r in room_counts.index]
        sizes = room_counts.values
        
        # 颜色方案
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8']
        
        # 突出显示最多的户型
        max_idx = np.argmax(sizes)
        explode = [0.05 if i == max_idx else 0 for i in range(len(sizes))]
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        wedges, texts, autotexts = ax.pie(sizes, explode=explode, labels=labels, 
                                          colors=colors[:len(sizes)],
                                          autopct='%1.1f%%', startangle=90,
                                          pctdistance=0.75,
                                          wedgeprops=dict(width=0.5, edgecolor='white'))
        
        # 设置字体大小
        for text in texts:
            text.set_fontsize(11)
        for autotext in autotexts:
            autotext.set_fontsize(10)
            autotext.set_fontweight('bold')
        
        # 添加中心文字
        centre_circle = plt.Circle((0, 0), 0.35, fc='white')
        ax.add_patch(centre_circle)
        ax.text(0, 0, f'总计\n{len(self.data)}套', ha='center', va='center', 
               fontsize=14, fontweight='bold')
        
        ax.set_title('洛阳市二手房户型分布', fontsize=14, fontweight='bold', pad=20)
        
        # 添加图例
        ax.legend(wedges, [f'{l}: {s}套' for l, s in zip(labels, sizes)],
                 title="户型", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1))
        
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'pie_chart.png')
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ 饼图已保存: {filepath}")
    
    def plot_scatter_chart(self):
        """
        图表3: 散点图 - 面积与价格关系
        """
        print("\n>>> 生成散点图...")
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # 图3a: 面积 vs 总价
        ax1 = axes[0]
        districts = self.data['district'].unique()
        colors = plt.cm.Set2(np.linspace(0, 1, len(districts)))
        
        for district, color in zip(districts, colors):
            subset = self.data[self.data['district'] == district]
            ax1.scatter(subset['building_area'], subset['total_price'], 
                       c=[color], label=district, alpha=0.6, s=40)
        
        ax1.set_xlabel('建筑面积 (㎡)', fontsize=12)
        ax1.set_ylabel('总价 (万元)', fontsize=12)
        ax1.set_title('建筑面积与总价关系', fontsize=12, fontweight='bold')
        ax1.legend(loc='upper left', fontsize=9)
        ax1.grid(True, alpha=0.3)
        
        # 添加趋势线
        z = np.polyfit(self.data['building_area'], self.data['total_price'], 1)
        p = np.poly1d(z)
        x_line = np.linspace(self.data['building_area'].min(), 
                            self.data['building_area'].max(), 100)
        ax1.plot(x_line, p(x_line), 'r--', linewidth=2, label='趋势线')
        
        # 图3b: 房龄 vs 单价
        ax2 = axes[1]
        
        # 按装修等级区分颜色
        decoration_names = {1: '毛坯', 2: '简装', 3: '精装', 4: '豪装'}
        decoration_colors = {1: '#95a5a6', 2: '#3498db', 3: '#2ecc71', 4: '#e74c3c'}
        
        for level in sorted(self.data['decoration_level'].unique()):
            subset = self.data[self.data['decoration_level'] == level]
            ax2.scatter(subset['building_age'], subset['unit_price'],
                       c=decoration_colors.get(level, '#95a5a6'),
                       label=decoration_names.get(level, f'等级{level}'),
                       alpha=0.6, s=40)
        
        ax2.set_xlabel('房龄 (年)', fontsize=12)
        ax2.set_ylabel('单价 (元/㎡)', fontsize=12)
        ax2.set_title('房龄与单价关系', fontsize=12, fontweight='bold')
        ax2.legend(loc='upper right', fontsize=9)
        ax2.grid(True, alpha=0.3)
        
        plt.suptitle('洛阳市二手房价格影响因素分析', fontsize=14, fontweight='bold', y=1.02)
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'scatter_chart.png')
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ 散点图已保存: {filepath}")
    
    def plot_heatmap(self):
        """
        额外: 热力图 - 相关性分析
        """
        print("\n>>> 生成热力图...")
        
        # 选择数值型列
        numeric_cols = ['room_num', 'hall_num', 'bathroom_num', 'building_area',
                       'total_floor', 'decoration_level', 'building_age',
                       'total_price', 'unit_price']
        
        # 计算相关系数
        corr_matrix = self.data[numeric_cols].corr()
        
        # 创建热力图
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 中文列名
        col_names = ['房间数', '客厅数', '卫生间数', '建筑面积', 
                    '总楼层', '装修等级', '房龄', '总价', '单价']
        
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='RdYlBu_r',
                   xticklabels=col_names, yticklabels=col_names,
                   center=0, square=True, linewidths=0.5,
                   cbar_kws={'shrink': 0.8})
        
        plt.title('洛阳市二手房特征相关性热力图', fontsize=14, fontweight='bold', pad=20)
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'heatmap.png')
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ 热力图已保存: {filepath}")
    
    def plot_boxplot(self):
        """
        额外: 箱线图 - 各区域价格分布
        """
        print("\n>>> 生成箱线图...")
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # 单价箱线图
        ax1 = axes[0]
        self.data.boxplot(column='unit_price', by='district', ax=ax1,
                         grid=False, patch_artist=True)
        ax1.set_xlabel('区域', fontsize=12)
        ax1.set_ylabel('单价 (元/㎡)', fontsize=12)
        ax1.set_title('各区域单价分布', fontsize=12, fontweight='bold')
        plt.sca(ax1)
        plt.xticks(rotation=45, ha='right')
        
        # 总价箱线图  
        ax2 = axes[1]
        self.data.boxplot(column='total_price', by='district', ax=ax2,
                         grid=False, patch_artist=True)
        ax2.set_xlabel('区域', fontsize=12)
        ax2.set_ylabel('总价 (万元)', fontsize=12)
        ax2.set_title('各区域总价分布', fontsize=12, fontweight='bold')
        plt.sca(ax2)
        plt.xticks(rotation=45, ha='right')
        
        plt.suptitle('洛阳市各区域二手房价格分布', fontsize=14, fontweight='bold', y=1.02)
        plt.tight_layout()
        filepath = os.path.join(self.output_dir, 'boxplot.png')
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ 箱线图已保存: {filepath}")
    
    def run(self):
        """运行可视化"""
        print("=" * 60)
        print("洛阳市二手房数据可视化")
        print("=" * 60)
        
        if not self.connect_db():
            return
        
        try:
            if not self.load_data():
                return
            
            # 生成三种必须的图表
            self.plot_bar_chart()    # 1. 柱状图
            self.plot_pie_chart()    # 2. 饼图
            self.plot_scatter_chart() # 3. 散点图
            
            # 额外的图表
            self.plot_heatmap()      # 热力图
            self.plot_boxplot()      # 箱线图
            
            print("\n" + "=" * 60)
            print("✓ 所有可视化图表生成完成!")
            print(f"输出目录: {self.output_dir}")
            print("=" * 60)
            
        finally:
            self.close_db()


if __name__ == '__main__':
    visualizer = DataVisualizer()
    visualizer.run()

