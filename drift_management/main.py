# !/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
concept drift injection main program
usage:
1. run script to view demonstration
2. import module and custom parameters
"""

import os
from utils.drift_utils import DriftInjectionUtil

def demo_basic():
    """basic demonstration: predefined drift configuration"""
    print("Basic demonstration: predefined drift configuration")
    print("=" * 50)

    # initialize tool class
    util = DriftInjectionUtil()

    # get predefined configurations
    configs = util.get_predefined_configs()

    # demonstration parameters
    dataset_name = "SEA"
    total_samples = 100000
    chunk_size = 1
    random_seed = 42

    # process each drift type
    results = []
    for i, config in enumerate(configs, 1):
        print(f"\n[{i}/{len(configs)}] {config['description']}")

        df, save_path = util.inject_single_drift(
            dataset_name=dataset_name,
            drift_type=config['drift_type'],
            drift_severity=config['drift_severity'],
            drift_position=config['drift_position'],
            drift_width=config.get('drift_width', 0.5),
            n_cycles=config.get('n_cycles', 3),
            total_samples=total_samples,
            chunk_size=chunk_size,
            random_seed=random_seed
        )

        results.append({
            'dataset': dataset_name,
            'drift_type': config['drift_type'],
            'filename': os.path.basename(save_path),
            'shape': df.shape,
            'path': save_path,
            'status': 'success'
        })

    # show results summary
    util.print_results_summary(results)
    return results


def demo_custom(dataset_name="SEA", drift_type="sudden", drift_severity=0.8, drift_position=0.4, total_samples=100000, chunk_size=50, random_seed=123):
    """custom demonstration: user specified parameters"""
    print("\nCustom presentation: user specified parameters")
    print("=" * 50)

    # initialize tool class
    util = DriftInjectionUtil()

    # user specified parameters
    df, save_path = util.inject_single_drift(
        dataset_name=dataset_name,
        drift_type=drift_type,
        drift_severity=drift_severity,
        drift_position=drift_position,
        total_samples=total_samples,
        chunk_size=chunk_size,
        random_seed=random_seed
    )

    print(f"Custom Demo Complete！")
    return df, save_path


def demo_batch(dataset_names=None, drift_configs=None, total_samples=500000, chunk_size=1, random_seed=456):
    """batch demonstration: multiple datasets and configurations"""
    print("\nBatch Demo: Multiple Datasets and Configurations")
    print("=" * 50)

    # initialize tool class
    util = DriftInjectionUtil()

    # batch processing
    results = util.batch_inject_drift(
        dataset_names=dataset_names,
        drift_configs=drift_configs,
        total_samples=total_samples,
        chunk_size=chunk_size,
        random_seed=random_seed
    )

    # show results summary
    util.print_results_summary(results)
    return results


def interactive_demo(choice):
    """interactive presentation"""
    print("\nInteractive presentation")
    print("=" * 50)

    if choice == 1:
        demo_basic()
    elif choice == 2:
        demo_custom()
    elif choice == 3:
        demo_batch()
    elif choice == 0:
        print("Over!")
    else:
        print("Invalid selection, please re-enter")


def main():
    """main function"""
    print("Concept Drift Injection Tool")
    print("=" * 50)

    # run all demonstrations
    try:
        # 1. basic demonstration
        demo_basic()

        # 2. custom demonstration
        # demo_custom()

        # # 3. batch demonstration
        # demo_batch()

        print("\nAll demonstrations completed!")

    except Exception as e:
        print(f"Error occurred during demonstration: {str(e)}")

    # instructions
    print("\nInstructions:")
    print("   1. Run main() to view all demonstrations")
    print("   2. Run demo_basic() to view basic demonstrations")
    print("   3. Run demo_custom() to view custom demonstrations")
    print("   4. Run demo_batch() to view batch demonstrations")
    print("   5. Run interactive_demo() in interactive mode") 


if __name__ == "__main__":
    # you can choose to run all demonstrations or interactive mode
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        interactive_demo()
    else:
        main()
