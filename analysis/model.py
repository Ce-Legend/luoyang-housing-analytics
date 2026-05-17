# -*- coding: utf-8 -*-
"""
机器学习建模与房价预测模块
包含:
1. 数据标准化处理
2. 机器学习模型训练
3. 房价预测
4. 预测结果可视化
5. 模型效果检测
"""

import pymysql
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
import joblib
import os
import sys
sys.path.append('../crawler')
from config import MYSQL_CONFIG

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# 设置中文字体
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False


class HousePricePredictor:
    """房价预测模型类"""
    
    def __init__(self, output_dir='./output'):
        self.db_conn = None
        self.data = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.models = {}
        self.best_model = None
        self.best_model_name = ''
        self.output_dir = output_dir
        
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
    
    def prepare_features(self):
        """准备特征数据并进行标准化"""
        print("\n>>> 准备特征数据...")
        
        # 目标变量
        target_col = 'total_price'
        
        # 复制数据
        df = self.data.copy()
        
        # 填充空值
        df['room_num'] = df['room_num'].fillna(2)
        df['hall_num'] = df['hall_num'].fillna(1)
        df['bathroom_num'] = df['bathroom_num'].fillna(1)
        df['building_area'] = df['building_area'].fillna(df['building_area'].median())
        df['total_floor'] = df['total_floor'].fillna(18)
        df['decoration_level'] = df['decoration_level'].fillna(2)
        df['building_age'] = df['building_age'].fillna(10)
        df['district'] = df['district'].fillna('其他')
        df['floor_level'] = df['floor_level'].fillna('中')
        df['total_price'] = df['total_price'].fillna(df['total_price'].median())
        
        # 删除目标变量为空的行
        df = df.dropna(subset=[target_col])
        
        # 对分类变量进行编码
        le_district = LabelEncoder()
        df['district_encoded'] = le_district.fit_transform(df['district'].astype(str))
        self.label_encoders['district'] = le_district
        
        # 对楼层进行编码
        floor_map = {'低': 1, '中': 2, '高': 3, '': 2, None: 2}
        df['floor_level_encoded'] = df['floor_level'].map(floor_map).fillna(2)
        
        # 最终特征
        final_features = ['room_num', 'hall_num', 'bathroom_num', 'building_area',
                         'total_floor', 'decoration_level', 'building_age',
                         'district_encoded', 'floor_level_encoded']
        
        X = df[final_features].values.astype(float)
        y = df[target_col].values.astype(float)
        
        # 划分训练集和测试集
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # 标准化特征
        self.X_train_scaled = self.scaler.fit_transform(self.X_train)
        self.X_test_scaled = self.scaler.transform(self.X_test)
        
        print(f"✓ 特征准备完成")
        print(f"  训练集大小: {len(self.X_train)}")
        print(f"  测试集大小: {len(self.X_test)}")
        print(f"  特征数量: {len(final_features)}")
        
        return True
    
    def train_models(self):
        """训练多个机器学习模型"""
        print("\n>>> 训练机器学习模型...")
        
        # 定义模型
        models_to_train = {
            '线性回归': LinearRegression(),
            '岭回归': Ridge(alpha=1.0),
            'Lasso回归': Lasso(alpha=0.1),
            '随机森林': RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1),
            '梯度提升': GradientBoostingRegressor(n_estimators=100, random_state=42)
        }
        
        results = []
        
        for name, model in models_to_train.items():
            print(f"\n  训练 {name}...")
            
            # 对于SVR和线性模型使用标准化数据
            if '回归' in name:
                model.fit(self.X_train_scaled, self.y_train)
                y_pred = model.predict(self.X_test_scaled)
            else:
                model.fit(self.X_train, self.y_train)
                y_pred = model.predict(self.X_test)
            
            # 计算评估指标
            mse = mean_squared_error(self.y_test, y_pred)
            rmse = np.sqrt(mse)
            mae = mean_absolute_error(self.y_test, y_pred)
            r2 = r2_score(self.y_test, y_pred)
            
            self.models[name] = {
                'model': model,
                'predictions': y_pred,
                'mse': mse,
                'rmse': rmse,
                'mae': mae,
                'r2': r2
            }
            
            results.append({
                '模型': name,
                'MSE': f'{mse:.4f}',
                'RMSE': f'{rmse:.4f}',
                'MAE': f'{mae:.4f}',
                'R²': f'{r2:.4f}'
            })
            
            print(f"    MSE: {mse:.4f}, RMSE: {rmse:.4f}, MAE: {mae:.4f}, R²: {r2:.4f}")
        
        # 选择最佳模型 (R²最高)
        best_name = max(self.models.keys(), key=lambda k: self.models[k]['r2'])
        self.best_model = self.models[best_name]['model']
        self.best_model_name = best_name
        
        print(f"\n✓ 最佳模型: {best_name} (R² = {self.models[best_name]['r2']:.4f})")
        
        # 显示结果表格
        print("\n--- 模型评估结果 ---")
        results_df = pd.DataFrame(results)
        print(results_df.to_string(index=False))
        
        return True
    
    def evaluate_model(self):
        """模型效果检测 - 详细评估"""
        print("\n>>> 模型效果检测...")
        
        best_info = self.models[self.best_model_name]
        y_pred = best_info['predictions']
        
        print(f"\n=== {self.best_model_name} 详细评估 ===")
        print(f"\n1. 基本指标:")
        print(f"   - MSE (均方误差): {best_info['mse']:.4f}")
        print(f"   - RMSE (均方根误差): {best_info['rmse']:.4f}")
        print(f"   - MAE (平均绝对误差): {best_info['mae']:.4f}")
        print(f"   - R² (决定系数): {best_info['r2']:.4f}")
        
        # 计算更多指标
        mape = np.mean(np.abs((self.y_test - y_pred) / self.y_test)) * 100
        print(f"   - MAPE (平均绝对百分比误差): {mape:.2f}%")
        
        # 误差分布
        errors = self.y_test - y_pred
        print(f"\n2. 误差分布:")
        print(f"   - 误差均值: {np.mean(errors):.4f}")
        print(f"   - 误差标准差: {np.std(errors):.4f}")
        print(f"   - 误差最大值: {np.max(np.abs(errors)):.4f}")
        print(f"   - 误差中位数: {np.median(np.abs(errors)):.4f}")
        
        # 交叉验证
        print(f"\n3. 交叉验证 (5折):")
        if '回归' in self.best_model_name:
            cv_scores = cross_val_score(self.best_model, self.X_train_scaled, 
                                       self.y_train, cv=5, scoring='r2')
        else:
            cv_scores = cross_val_score(self.best_model, self.X_train, 
                                       self.y_train, cv=5, scoring='r2')
        
        print(f"   - 各折R²: {cv_scores}")
        print(f"   - 平均R²: {cv_scores.mean():.4f}")
        print(f"   - 标准差: {cv_scores.std():.4f}")
        
        # 预测准确度统计
        print(f"\n4. 预测准确度:")
        error_pct = np.abs(errors / self.y_test) * 100
        print(f"   - 误差≤10%的比例: {np.sum(error_pct <= 10) / len(error_pct) * 100:.1f}%")
        print(f"   - 误差≤20%的比例: {np.sum(error_pct <= 20) / len(error_pct) * 100:.1f}%")
        print(f"   - 误差≤30%的比例: {np.sum(error_pct <= 30) / len(error_pct) * 100:.1f}%")
        
        return True
    
    def plot_prediction_results(self):
        """绘制预测结果可视化图"""
        print("\n>>> 绘制预测结果图...")
        
        best_info = self.models[self.best_model_name]
        y_pred = best_info['predictions']
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 12))
        
        # 图1: 实际值 vs 预测值散点图
        ax1 = axes[0, 0]
        ax1.scatter(self.y_test, y_pred, alpha=0.5, c='#3498db', s=30)
        
        # 添加对角线
        min_val = min(self.y_test.min(), y_pred.min())
        max_val = max(self.y_test.max(), y_pred.max())
        ax1.plot([min_val, max_val], [min_val, max_val], 'r--', linewidth=2, label='理想预测线')
        
        ax1.set_xlabel('实际价格 (万元)', fontsize=11)
        ax1.set_ylabel('预测价格 (万元)', fontsize=11)
        ax1.set_title('实际值 vs 预测值', fontsize=12, fontweight='bold')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 添加R²标注
        ax1.text(0.05, 0.95, f'R² = {best_info["r2"]:.4f}', 
                transform=ax1.transAxes, fontsize=11,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat'))
        
        # 图2: 残差图
        ax2 = axes[0, 1]
        residuals = self.y_test - y_pred
        ax2.scatter(y_pred, residuals, alpha=0.5, c='#2ecc71', s=30)
        ax2.axhline(y=0, color='r', linestyle='--', linewidth=2)
        ax2.set_xlabel('预测价格 (万元)', fontsize=11)
        ax2.set_ylabel('残差 (万元)', fontsize=11)
        ax2.set_title('残差分布图', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        # 图3: 残差直方图
        ax3 = axes[1, 0]
        ax3.hist(residuals, bins=30, color='#9b59b6', alpha=0.7, edgecolor='black')
        ax3.axvline(x=0, color='r', linestyle='--', linewidth=2)
        ax3.set_xlabel('残差 (万元)', fontsize=11)
        ax3.set_ylabel('频数', fontsize=11)
        ax3.set_title('残差分布直方图', fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        
        # 添加统计信息
        stats_text = f'均值: {np.mean(residuals):.2f}\n标准差: {np.std(residuals):.2f}'
        ax3.text(0.95, 0.95, stats_text, transform=ax3.transAxes, fontsize=10,
                verticalalignment='top', horizontalalignment='right',
                bbox=dict(boxstyle='round', facecolor='wheat'))
        
        # 图4: 模型性能对比
        ax4 = axes[1, 1]
        model_names = list(self.models.keys())
        r2_scores = [self.models[name]['r2'] for name in model_names]
        colors = ['#e74c3c' if name == self.best_model_name else '#3498db' 
                 for name in model_names]
        
        bars = ax4.barh(model_names, r2_scores, color=colors, alpha=0.8)
        ax4.set_xlabel('R² 分数', fontsize=11)
        ax4.set_title('各模型R²分数对比', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3, axis='x')
        
        # 在条形图上显示数值
        for bar, score in zip(bars, r2_scores):
            ax4.text(bar.get_width() + 0.01, bar.get_y() + bar.get_height()/2,
                    f'{score:.4f}', va='center', fontsize=10)
        
        plt.suptitle(f'洛阳市二手房价格预测结果 - {self.best_model_name}', 
                    fontsize=14, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        filepath = os.path.join(self.output_dir, 'prediction_results.png')
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"✓ 预测结果图已保存: {filepath}")
    
    def plot_feature_importance(self):
        """绘制特征重要性图 (仅适用于树模型)"""
        print("\n>>> 绘制特征重要性图...")
        
        # 使用随机森林的特征重要性
        if '随机森林' in self.models:
            rf_model = self.models['随机森林']['model']
            
            feature_names = ['房间数', '客厅数', '卫生间数', '建筑面积',
                           '总楼层', '装修等级', '房龄', '区域', '楼层高低']
            
            importances = rf_model.feature_importances_
            indices = np.argsort(importances)[::-1]
            
            fig, ax = plt.subplots(figsize=(10, 6))
            
            colors = plt.cm.viridis(np.linspace(0.2, 0.8, len(feature_names)))
            
            bars = ax.barh(range(len(indices)), importances[indices], 
                          color=colors[indices], alpha=0.8)
            ax.set_yticks(range(len(indices)))
            ax.set_yticklabels([feature_names[i] for i in indices])
            ax.set_xlabel('重要性', fontsize=12)
            ax.set_title('随机森林模型特征重要性', fontsize=14, fontweight='bold')
            ax.grid(True, alpha=0.3, axis='x')
            
            # 显示数值
            for bar, imp in zip(bars, importances[indices]):
                ax.text(bar.get_width() + 0.005, bar.get_y() + bar.get_height()/2,
                       f'{imp:.3f}', va='center', fontsize=10)
            
            plt.tight_layout()
            filepath = os.path.join(self.output_dir, 'feature_importance.png')
            plt.savefig(filepath, dpi=150, bbox_inches='tight')
            plt.close()
            print(f"✓ 特征重要性图已保存: {filepath}")
    
    def save_model(self):
        """保存最佳模型"""
        print("\n>>> 保存模型...")
        
        model_path = os.path.join(self.output_dir, 'best_model.pkl')
        scaler_path = os.path.join(self.output_dir, 'scaler.pkl')
        encoder_path = os.path.join(self.output_dir, 'label_encoders.pkl')
        
        joblib.dump(self.best_model, model_path)
        joblib.dump(self.scaler, scaler_path)
        joblib.dump(self.label_encoders, encoder_path)
        
        print(f"✓ 模型已保存: {model_path}")
        print(f"✓ 标准化器已保存: {scaler_path}")
        print(f"✓ 编码器已保存: {encoder_path}")
    
    def predict_price(self, room_num, hall_num, bathroom_num, building_area,
                     total_floor, decoration_level, building_age, 
                     district, floor_level='中'):
        """预测单个房源价格"""
        
        # 区域编码
        if district in self.label_encoders['district'].classes_:
            district_encoded = self.label_encoders['district'].transform([district])[0]
        else:
            district_encoded = 0
        
        # 楼层编码
        floor_map = {'低': 1, '中': 2, '高': 3}
        floor_level_encoded = floor_map.get(floor_level, 2)
        
        # 构建特征向量
        features = np.array([[room_num, hall_num, bathroom_num, building_area,
                             total_floor, decoration_level, building_age,
                             district_encoded, floor_level_encoded]])
        
        # 标准化 (如果是线性模型)
        if '回归' in self.best_model_name:
            features = self.scaler.transform(features)
        
        # 预测
        predicted_price = self.best_model.predict(features)[0]
        
        return predicted_price
    
    def run(self):
        """运行完整的建模流程"""
        print("=" * 60)
        print("洛阳市二手房价格预测建模")
        print("=" * 60)
        
        if not self.connect_db():
            return
        
        try:
            if not self.load_data():
                return
            
            if not self.prepare_features():
                return
            
            if not self.train_models():
                return
            
            self.evaluate_model()
            self.plot_prediction_results()
            self.plot_feature_importance()
            self.save_model()
            
            print("\n" + "=" * 60)
            print("✓ 模型训练完成!")
            print(f"  最佳模型: {self.best_model_name}")
            print(f"  输出目录: {self.output_dir}")
            print("=" * 60)
            
            # 示例预测
            print("\n--- 示例预测 ---")
            sample_price = self.predict_price(
                room_num=3, hall_num=2, bathroom_num=1,
                building_area=120, total_floor=18,
                decoration_level=3, building_age=5,
                district='洛龙区', floor_level='中'
            )
            print(f"3室2厅1卫, 120㎡, 精装, 5年房龄, 洛龙区")
            print(f"预测价格: {sample_price:.2f} 万元")
            
        finally:
            self.close_db()


if __name__ == '__main__':
    predictor = HousePricePredictor()
    predictor.run()

