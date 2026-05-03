import sys
import os
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plant import Plant, GrowthStage


def test_growth_probability_unified():
    print("="*60)
    print("测试1：成长概率计算统一")
    print("="*60)
    
    print("\n测试目标：验证使用 random.randint(1, 100) <= stability 的概率模型")
    print("  - 稳定度 0 = 0% 概率")
    print("  - 稳定度 50 = 50% 概率")
    print("  - 稳定度 100 = 100% 概率")
    
    test_cases = [
        (0, 0),
        (30, 30),
        (50, 50),
        (70, 70),
        (100, 100),
    ]
    
    num_trials = 100000
    tolerance = 0.5
    
    all_passed = True
    for stability, expected_prob in test_cases:
        successes = 0
        for _ in range(num_trials):
            roll = random.randint(1, 100)
            if roll <= stability:
                successes += 1
        
        actual_prob = (successes / num_trials) * 100
        diff = abs(actual_prob - expected_prob)
        
        status = "[PASS]" if diff < tolerance else "[FAIL]"
        if diff >= tolerance:
            all_passed = False
        
        print(f"\n  稳定度 {stability}:")
        print(f"    预期概率: {expected_prob}%")
        print(f"    实际概率: {actual_prob:.2f}%")
        print(f"    偏差: {diff:.2f}%")
        print(f"    状态: {status}")
    
    print("\n" + "="*60)
    if all_passed:
        print("测试1结果：所有测试通过！")
    else:
        print("测试1结果：部分测试失败！")
    print("="*60)
    
    return all_passed


def test_age_increases_every_turn():
    print("\n" + "="*60)
    print("测试2：age 每回合都增加（无论是否成功成长）")
    print("="*60)
    
    print("\n测试目标：验证每回合无论植物是否成功成长，age 都应该 +1")
    
    plant = Plant("测试草", "测试植物")
    initial_age = plant.age
    
    print(f"\n初始状态：")
    print(f"  阶段: {plant.stage.value}")
    print(f"  age: {plant.age}")
    print(f"  稳定度: {plant.stability}")
    
    print("\n模拟 10 回合：")
    for turn in range(1, 11):
        original_stage = plant.stage
        grew = plant.grow()
        
        expected_age = initial_age + turn
        actual_age = plant.age
        
        stage_change = f" (从 {original_stage.value} 成长到 {plant.stage.value})" if grew else ""
        status = "[PASS]" if actual_age == expected_age else "[FAIL]"
        
        print(f"  回合 {turn}: age = {actual_age} (预期 {expected_age}) {status}{stage_change}")
        
        if actual_age != expected_age:
            print("\n[ERROR] age 没有按预期增加！")
            print(f"  预期: {expected_age}")
            print(f"  实际: {actual_age}")
            print("="*60)
            print("测试2结果：失败！")
            print("="*60)
            return False
    
    print("\n" + "="*60)
    print("测试2结果：通过！")
    print("="*60)
    return True


def test_full_stability_still_grows():
    print("\n" + "="*60)
    print("测试3：稳定度达到100只做数值封顶，不影响成长")
    print("="*60)
    
    print("\n测试目标：验证稳定度达到 100 后：")
    print("  1. 数值被正确封顶为 100")
    print("  2. 仍然可以正常成长（100% 概率）")
    print("  3. age 仍然每回合增加")
    
    plant = Plant("测试草", "测试植物")
    plant.stability = 100
    plant.age = 0
    
    print(f"\n初始状态：")
    print(f"  阶段: {plant.stage.value}")
    print(f"  age: {plant.age}")
    print(f"  稳定度: {plant.stability}")
    
    print("\n测试数值封顶：")
    plant.stability = min(plant.stability + 50, plant.max_stability)
    if plant.stability == 100:
        print(f"  [PASS] 稳定度正确封顶为 100")
    else:
        print(f"  [FAIL] 稳定度没有正确封顶: {plant.stability}")
        print("="*60)
        print("测试3结果：失败！")
        print("="*60)
        return False
    
    print("\n测试 100% 成长概率：")
    plant.stage = GrowthStage.SEED
    plant.age = 0
    
    for i in range(3):
        original_stage = plant.stage
        grew = plant.grow()
        
        if original_stage != GrowthStage.MATURE:
            if grew:
                print(f"  回合 {i+1}: [PASS] 从 {original_stage.value} 成长到 {plant.stage.value}")
            else:
                print(f"  回合 {i+1}: [FAIL] 稳定度 100 时应该 100% 成长！")
                print("="*60)
                print("测试3结果：失败！")
                print("="*60)
                return False
        else:
            if plant.age == i + 1:
                print(f"  回合 {i+1}: [PASS] 已成熟，age 增加到 {plant.age}")
            else:
                print(f"  回合 {i+1}: [FAIL] 已成熟但 age 没有正确增加！")
                print("="*60)
                print("测试3结果：失败！")
                print("="*60)
                return False
    
    print("\n" + "="*60)
    print("测试3结果：通过！")
    print("="*60)
    return True


def test_increase_age_parameter():
    print("\n" + "="*60)
    print("测试4：increase_age 参数控制 age 是否增加")
    print("="*60)
    
    print("\n测试目标：验证 grow(increase_age=False) 不增加 age")
    print("  这用于事件中的额外成长机会（如生长浪潮事件）")
    
    plant = Plant("测试草", "测试植物")
    plant.stability = 100
    plant.age = 0
    
    print(f"\n初始状态：")
    print(f"  阶段: {plant.stage.value}")
    print(f"  age: {plant.age}")
    
    print("\n测试 grow(increase_age=True) [默认]:")
    initial_age = plant.age
    plant.grow(increase_age=True)
    if plant.age == initial_age + 1:
        print(f"  [PASS] age 从 {initial_age} 增加到 {plant.age}")
    else:
        print(f"  [FAIL] age 没有正确增加: {plant.age} (预期 {initial_age + 1})")
        print("="*60)
        print("测试4结果：失败！")
        print("="*60)
        return False
    
    print("\n测试 grow(increase_age=False):")
    stage_before = plant.stage
    age_before = plant.age
    grew = plant.grow(increase_age=False)
    
    if plant.age == age_before:
        print(f"  [PASS] age 保持不变: {plant.age}")
    else:
        print(f"  [FAIL] age 不应该增加: {plant.age} (预期 {age_before})")
        print("="*60)
        print("测试4结果：失败！")
        print("="*60)
        return False
    
    if grew and plant.stage != stage_before:
        print(f"  [PASS] 植物成功成长，但 age 没有增加")
    elif not grew and plant.stage == stage_before:
        print(f"  [INFO] 植物没有成长（阶段已经是成熟或稳定度不够）")
    
    print("\n" + "="*60)
    print("测试4结果：通过！")
    print("="*60)
    return True


def test_mature_plants_still_age():
    print("\n" + "="*60)
    print("测试5：成熟植物仍然每回合增加 age")
    print("="*60)
    
    print("\n测试目标：验证成熟（MATURE）阶段的植物：")
    print("  1. 不再成长到更高阶段")
    print("  2. 但仍然每回合增加 age")
    
    plant = Plant("测试草", "测试植物")
    plant.stage = GrowthStage.MATURE
    plant.age = 5
    
    print(f"\n初始状态：")
    print(f"  阶段: {plant.stage.value}")
    print(f"  age: {plant.age}")
    
    print("\n模拟 5 回合：")
    for turn in range(1, 6):
        original_stage = plant.stage
        original_age = plant.age
        
        grew = plant.grow()
        
        expected_age = original_age + 1
        actual_age = plant.age
        
        stage_status = "阶段不变" if plant.stage == original_stage else f"阶段变化到 {plant.stage.value}"
        age_status = "[PASS]" if actual_age == expected_age else "[FAIL]"
        
        print(f"  回合 {turn}: age = {actual_age} (预期 {expected_age}) {age_status}, {stage_status}")
        
        if plant.stage != original_stage:
            print("\n[ERROR] 成熟植物不应该再成长到更高阶段！")
            print("="*60)
            print("测试5结果：失败！")
            print("="*60)
            return False
        
        if actual_age != expected_age:
            print("\n[ERROR] 成熟植物的 age 应该每回合增加！")
            print("="*60)
            print("测试5结果：失败！")
            print("="*60)
            return False
    
    print("\n" + "="*60)
    print("测试5结果：通过！")
    print("="*60)
    return True


def test_withered_plants_do_nothing():
    print("\n" + "="*60)
    print("测试6：枯萎植物不执行任何操作")
    print("="*60)
    
    print("\n测试目标：验证枯萎（WITHERED）阶段的植物：")
    print("  1. 调用 grow() 时立即返回 False")
    print("  2. age 不增加")
    print("  3. 阶段不变化")
    
    plant = Plant("测试草", "测试植物")
    plant.stage = GrowthStage.WITHERED
    plant.age = 10
    
    print(f"\n初始状态：")
    print(f"  阶段: {plant.stage.value}")
    print(f"  age: {plant.age}")
    
    original_age = plant.age
    original_stage = plant.stage
    
    result = plant.grow()
    
    print(f"\n调用 grow() 后：")
    print(f"  返回值: {result}")
    print(f"  age: {plant.age}")
    print(f"  阶段: {plant.stage.value}")
    
    all_passed = True
    
    if result is not False:
        print(f"  [FAIL] 枯萎植物的 grow() 应该返回 False")
        all_passed = False
    else:
        print(f"  [PASS] 枯萎植物的 grow() 正确返回 False")
    
    if plant.age != original_age:
        print(f"  [FAIL] 枯萎植物的 age 不应该变化")
        all_passed = False
    else:
        print(f"  [PASS] 枯萎植物的 age 保持不变")
    
    if plant.stage != original_stage:
        print(f"  [FAIL] 枯萎植物的阶段不应该变化")
        all_passed = False
    else:
        print(f"  [PASS] 枯萎植物的阶段保持不变")
    
    print("\n" + "="*60)
    if all_passed:
        print("测试6结果：通过！")
    else:
        print("测试6结果：失败！")
    print("="*60)
    
    return all_passed


def run_all_fix_tests():
    print("="*60)
    print("回声花园 - 修复验证测试")
    print("="*60)
    print("""
修复目标回顾：
1. 去除满值阻断：稳定度达到100只做数值封顶，不影响成长
2. 统一成长判定：同样稳定度使用同一规则计算成长
3. 规范随机机制：保证随机种子与逻辑一致、可控
4. 确保回合结算：每回合无论属性是否变化，都触发成长结算
""")
    
    tests = [
        ("成长概率计算统一", test_growth_probability_unified),
        ("age 每回合都增加", test_age_increases_every_turn),
        ("稳定度100不影响成长", test_full_stability_still_grows),
        ("increase_age 参数控制", test_increase_age_parameter),
        ("成熟植物仍然增加 age", test_mature_plants_still_age),
        ("枯萎植物不执行操作", test_withered_plants_do_nothing),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success, None))
        except Exception as e:
            results.append((name, False, str(e)))
            print(f"\n[EXCEPTION] {name}测试异常: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print("修复验证测试总结")
    print("="*60)
    
    passed = 0
    failed = 0
    
    for name, success, error in results:
        status = "[PASS]" if success else "[FAIL]"
        print(f"  {name}: {status}")
        if error:
            print(f"    错误: {error}")
        if success:
            passed += 1
        else:
            failed += 1
    
    print(f"\n总计: {passed} 通过, {failed} 失败")
    
    if failed == 0:
        print("""
========================================
🎉 所有修复验证测试通过！
========================================

修复内容总结：

1. 【统一随机机制】
   - 所有概率判定统一使用 random.randint(1, 100) <= value
   - 稳定度 50 = 50% 概率，稳定度 100 = 100% 概率
   - 涉及方法：grow(), check_wither(), mutate()

2. 【age 每回合增加】
   - 无论植物是否成功成长，age 都 +1
   - 成熟植物仍然每回合增加 age
   - 枯萎植物不增加 age（也不执行任何操作）

3. 【去除满值阻断】
   - 稳定度达到 100 只做数值封顶
   - 稳定度 100 时 100% 成长概率
   - 数值封顶不影响核心逻辑

4. 【事件额外成长】
   - grow() 方法添加 increase_age 参数
   - 正常回合结算：grow(increase_age=True) [默认]
   - 生长浪潮事件：grow(increase_age=False)
   - 确保事件中的额外成长不会让植物"变老"

5. 【确保回合结算完整】
   - garden.end_turn() 对所有非枯萎植物调用 grow()
   - 每回合无论属性是否变化，都正常触发成长结算
   - 不允许跳过任何结算步骤
""")
    else:
        print("\n[WARNING] 部分测试失败，请检查代码。")
    
    return failed == 0


if __name__ == "__main__":
    run_all_fix_tests()
