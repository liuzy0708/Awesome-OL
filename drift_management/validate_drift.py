#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Concept drift validation script
验证生成的数据是否真的包含概念漂移
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
import os
import warnings
warnings.filterwarnings('ignore')

def validate_drift_detection(csv_path, drift_type, window_size=100):
    """
    validate if concept drift is successfully injected
    by analyzing data distribution and classifier performance change
    """
    print(f"Validate {drift_type} drift data: {os.path.basename(csv_path)}")
    
    # read data
    df = pd.read_csv(csv_path)
    X = df.iloc[:, :-1].values
    y = df.iloc[:, -1].values
    
    print(f"   Dataset shape: {X.shape}")
    print(f"   Number of classes: {len(np.unique(y))}")
    
    # calculate sliding window statistics
    n_samples = len(X)
    n_windows = n_samples // window_size
    
    # store statistics for each window
    window_means = []
    window_stds = []
    window_accuracies = []
    window_labels = []
    
    # train initial classifier
    scaler = StandardScaler()
    clf = LogisticRegression(random_state=42, max_iter=1000)
    
    # train classifier with first two windows
    if n_windows >= 2:
        train_X = X[:2*window_size]
        train_y = y[:2*window_size]
        train_X_scaled = scaler.fit_transform(train_X)
        clf.fit(train_X_scaled, train_y)
    
    # analyze each window
    for i in range(n_windows):
        start_idx = i * window_size
        end_idx = min((i + 1) * window_size, n_samples)
        
        window_X = X[start_idx:end_idx]
        window_y = y[start_idx:end_idx]
        
        # calculate feature statistics
        mean_features = np.mean(window_X, axis=0)
        std_features = np.std(window_X, axis=0)
        
        window_means.append(np.mean(mean_features))
        window_stds.append(np.mean(std_features))
        
        # calculate classification accuracy
        if len(window_X) > 0:
            window_X_scaled = scaler.transform(window_X)
            y_pred = clf.predict(window_X_scaled)
            accuracy = accuracy_score(window_y, y_pred)
            window_accuracies.append(accuracy)
        else:
            window_accuracies.append(0.0)
        
        # calculate label distribution
        label_dist = np.bincount(window_y.astype(int))
        window_labels.append(label_dist)
    
    # analyze results
    print(f"   Analyzed {n_windows} windows")
    print(f"   Average feature mean change: {np.std(window_means):.4f}")
    print(f"   Average feature std change: {np.std(window_stds):.4f}")
    print(f"   Accuracy change: {np.std(window_accuracies):.4f}")
    print(f"   Lowest accuracy: {np.min(window_accuracies):.4f}")
    print(f"   Highest accuracy: {np.max(window_accuracies):.4f}")
    
    # detect drift point
    drift_detected = False
    if len(window_accuracies) > 2:
        # check if accuracy has significant drop
        accuracy_changes = np.diff(window_accuracies)
        significant_drops = np.where(accuracy_changes < -0.1)[0]
        
        if len(significant_drops) > 0:
            drift_detected = True
            print(f"   Detected drift point: window {significant_drops}")
    
    # feature change detection
    if len(window_means) > 2:
        mean_changes = np.diff(window_means)
        significant_mean_changes = np.where(np.abs(mean_changes) > np.std(mean_changes) * 2)[0]
        
        if len(significant_mean_changes) > 0:
            drift_detected = True
            print(f"   Detected feature distribution change: window {significant_mean_changes}")
    
    if drift_detected:
        print(f"Successfully detected concept drift!")
    else:
        print(f"No obvious concept drift detected")
    
    return {
        'drift_type': drift_type,
        'window_means': window_means,
        'window_stds': window_stds,
        'window_accuracies': window_accuracies,
        'drift_detected': drift_detected,
        'n_windows': n_windows
    }

def compare_with_original(original_dataset='Waveform', n_samples=10000, drift_files=[]):
    """
    compare with original dataset
    """
    print(f"\nCompare with original {original_dataset} dataset...")
    
    # generate original data
    from skmultiflow.data import SEAGenerator
    original_stream = SEAGenerator(random_state=42)
    X_original, y_original = original_stream.next_sample(n_samples)
    
    # calculate statistics of original data
    original_mean = np.mean(X_original.flatten())
    original_std = np.std(X_original.flatten())
    
    print(f"   Original data - mean: {original_mean:.4f}, std: {original_std:.4f}")
    
    # compare drift data
    if len(drift_files) <= 0:
        print(f"   No drift files provided")
        return

    for filename, drift_type in drift_files:
        print(f"   Compare with {filename}...")
        filepath = os.path.join('drift_datasets', filename)
        if os.path.exists(filepath):
            df = pd.read_csv(filepath)
            X_drift = df.iloc[:, :-1].values
            
            drift_mean = np.mean(X_drift.flatten())
            drift_std = np.std(X_drift.flatten())
            
            print(f"   {filename.split('_')[1]:12} - mean: {drift_mean:.4f}, std: {drift_std:.4f}")
            print(f"   {'':12}   mean difference: {abs(drift_mean - original_mean):.4f}, std difference: {abs(drift_std - original_std):.4f}")

def main():
    """main validation function"""
    print("Concept drift validation tool")
    print("=" * 50)
    
    # Validate all generated drift data
    # choose your drift files here
    drift_files = [ 
    ('SEA_sudden_severity0.9_pos0.5_width0.1.csv', 'sudden'),
    ('SEA_gradual_severity0.9_pos0.5_width0.2.csv', 'gradual'),
    ('SEA_incremental_severity0.9_pos0.5_width0.1.csv', 'incremental'),
    ('SEA_recurring_severity0.9_pos0.5_width0.1.csv', 'recurring')
    ]
    
    results = []
    
    for filename, drift_type in drift_files:
        filepath = os.path.join('drift_datasets', filename)
        if os.path.exists(filepath):
            result = validate_drift_detection(filepath, drift_type)
            results.append(result)
            print()
    
    # Compare with original data
    # choose your datasets here such as:
    compare_with_original('SEA', 10000, drift_files)
    
    # Summary report
    print(f"\nValidation summary")
    successful_detections = sum(1 for r in results if r['drift_detected'])
    total_tests = len(results)
    
    print(f"   Successfully detected drift: {successful_detections}/{total_tests}")
    
    for result in results:
        status = "Detected" if result['drift_detected'] else "Not detected"
        print(f"   {result['drift_type']:12} | {status}")
    
    if successful_detections == total_tests:
        print("\nAll drifts were successfully detected! \nDrift injection tool is working properly.")
    elif successful_detections > 0:
        print(f"\nSome drifts were detected. It may need to adjust the drift parameters.")
    else:
        print(f"\nNo drifts were detected. Please check the drift injection logic.")

if __name__ == "__main__":
    main() 