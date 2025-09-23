from skmultiflow.data import RandomRBFGenerator, RandomRBFGeneratorDrift
import numpy as np
import pandas as pd
import os


if __name__ == "__main__":
    # 设置数据集参数
    total_samples = 100000
    drift_start_ratio = 0.5  # 从50%位置开始漂移
    drift_start_idx = int(total_samples * drift_start_ratio)
    n_classes = 4
    n_features = 6
    change_speed = 0.05
    
    # 生成正常数据（前半部分）
    normal_generator = RandomRBFGenerator(
        model_random_state=42, 
        sample_random_state=42, 
        n_classes=n_classes, 
        n_features=n_features, 
        n_centroids=50
    )
    X_normal, y_normal = normal_generator.next_sample(drift_start_idx)
    
    # 生成漂移数据（后半部分）
    drift_generator = RandomRBFGeneratorDrift(
        model_random_state=42, 
        sample_random_state=42, 
        n_classes=n_classes, 
        n_features=n_features, 
        n_centroids=50, 
        change_speed=change_speed,
        num_drift_centroids=50
    )
    
    X_drift, y_drift = drift_generator.next_sample(total_samples)
    X_drift = X_drift[drift_start_idx:]
    y_drift = y_drift[drift_start_idx:]
    
    # 拼接数据集：前半正常 + 后半漂移
    X_combined = np.vstack([X_normal, X_drift])
    y_combined = np.concatenate([y_normal, y_drift])

    
    
    # 创建数据保存目录
    data_dir = "datasets_RBF"
    os.makedirs(data_dir, exist_ok=True)
    
    # 创建完整数据集DataFrame（不包含漂移标记）
    df_combined = pd.DataFrame(X_combined, columns=[f'feature_{i+1}' for i in range(n_features)])
    df_combined['label'] = y_combined
    
    # 生成包含所有参数的文件名（不包含时间戳）
    filename = f"drift_dataset_samples{total_samples}_classes{n_classes}_features{n_features}_speed{change_speed}.csv"
    filepath = os.path.join(data_dir, filename)
    
    # 保存数据集
    df_combined.to_csv(filepath, index=False, encoding='utf-8-sig')
    print(f"\n数据集已保存: {filepath}")
    
    
    # 显示数据集信息
    print(f"\n数据集信息:")
    print(f"形状: {df_combined.shape}")
    print(f"特征列: {list(df_combined.columns[:-1])}")  # 排除label列
    print(f"标签列: label")
    print(f"文件命名格式: drift_dataset_samples[总数]_classes[类别数]_features[特征数]_speed[速度].csv")
    
    print("\n数据集创建完成！")