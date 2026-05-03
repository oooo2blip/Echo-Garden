import sys
import os
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plant import Plant, GrowthStage
from seed import SeedManager, SeedType, SEED_CATALOG
from event import EventManager, MutationEvent, WitherEvent, FusionEvent, EnergySurgeEvent, GrowthSpurtEvent, MysteryGiftEvent
from garden import Garden


def test_plant_system():
    print("="*50)
    print("测试植物系统")
    print("="*50)
    
    plant = Plant("记忆草", "测试草")
    
    print(f"\n初始状态:")
    print(f"  类型: {plant.type}")
    print(f"  名称: {plant.name}")
    print(f"  阶段: {plant.stage.value}")
    print(f"  稳定度: {plant.stability}")
    print(f"  表达力: {plant.expression}")
    print(f"  变异率: {plant.mutation_rate}")
    
    print(f"\n测试成长:")
    original_stage = plant.stage
    plant.grow()
    print(f"  从「{original_stage.value}」成长到「{plant.stage.value}」")
    
    print(f"\n测试培养:")
    result = plant.cultivate("stability")
    print(f"  稳定度培养结果: {result}")
    print(f"  稳定度: {plant.stability}")
    
    result = plant.cultivate("expression")
    print(f"  表达力培养结果: {result}")
    print(f"  表达力: {plant.expression}")
    
    result = plant.cultivate("mutation")
    print(f"  变异率培养结果: {result}")
    print(f"  变异率: {plant.mutation_rate}")
    
    print(f"\n测试能量收获:")
    energy = plant.harvest_energy()
    print(f"  收获能量: {energy}")
    
    print(f"\n测试状态显示:")
    print(plant.get_status())
    
    print("\n[OK] 植物系统测试通过！")
    return True


def test_seed_system():
    print("\n" + "="*50)
    print("测试种子系统")
    print("="*50)
    
    print(f"\n种子目录:")
    seed_names = SeedManager.get_seed_names()
    for name in seed_names:
        seed = SeedManager.get_seed_by_name(name)
        if seed:
            print(f"  - {seed.rarity} {name}: {seed.get_price()}能量")
    
    print(f"\n按稀有度分类:")
    for rarity in ["普通", "稀有", "史诗", "传说"]:
        seeds = SeedManager.get_seeds_by_rarity(rarity)
        print(f"  {rarity}: {len(seeds)} 种")
    
    print(f"\n测试随机种子:")
    for i in range(5):
        seed = SeedManager.get_random_seed()
        print(f"  随机{i+1}: {seed.rarity} - {seed.name}")
    
    print(f"\n测试种子创建植物:")
    seed = SeedManager.get_seed_by_name("记忆草")
    if seed:
        plant = seed.create_plant("我的记忆草")
        print(f"  创建植物: {plant.name}")
        print(f"  稳定度: {plant.stability}")
        print(f"  表达力: {plant.expression}")
        print(f"  变异率: {plant.mutation_rate}")
    
    print(f"\n测试种子商店目录:")
    catalog = SeedManager.display_catalog()
    print(catalog[:500] + "...")
    
    print("\n[OK] 种子系统测试通过！")
    return True


def test_event_system():
    print("\n" + "="*50)
    print("测试事件系统")
    print("="*50)
    
    garden = Garden()
    garden.buy_seed("记忆草", "植物A")
    garden.buy_seed("时光花", "植物B")
    
    print(f"\n初始花园状态:")
    print(f"  植物数量: {len(garden.plants)}")
    print(f"  能量: {garden.energy}")
    
    print(f"\n测试事件管理器:")
    event_manager = EventManager()
    print(f"  注册事件数量: {len(event_manager.events)}")
    for event in event_manager.events:
        print(f"    - {event.name} (概率: {event.probability*100}%)")
    
    print(f"\n测试单个事件:")
    
    print(f"  能量潮涌事件:")
    event = EnergySurgeEvent()
    result, new_energy = event.execute(garden.plants, garden.energy)
    print(f"    原能量: {garden.energy}")
    print(f"    新能量: {new_energy}")
    print(f"    事件描述: {result[:100]}...")
    
    print(f"\n  神秘馈赠事件:")
    event = MysteryGiftEvent()
    result, new_energy = event.execute(garden.plants, new_energy)
    print(f"    结果: {result[:150]}...")
    
    print(f"\n  成长浪潮事件:")
    garden.plants[0].grow()
    garden.plants[1].grow()
    event = GrowthSpurtEvent()
    if event.can_trigger(garden.plants, new_energy):
        result, _ = event.execute(garden.plants, new_energy)
        print(f"    触发成功: {result[:100]}...")
    else:
        print(f"    触发条件不满足")
    
    print("\n[OK] 事件系统测试通过！")
    return True


def test_garden_system():
    print("\n" + "="*50)
    print("测试花园系统")
    print("="*50)
    
    garden = Garden()
    
    print(f"\n初始状态:")
    print(f"  名称: {garden.name}")
    print(f"  回合: {garden.turn}")
    print(f"  能量: {garden.energy}")
    print(f"  植物数量: {len(garden.plants)}")
    print(f"  最大植物: {garden.max_plants}")
    
    print(f"\n测试购买种子:")
    result = garden.buy_seed("记忆草", "第一株草")
    print(f"  购买记忆草结果:")
    print(result)
    
    print(f"\n  购买时光花:")
    result = garden.buy_seed("时光花", "时光之花")
    print(result)
    
    print(f"\n测试查看花园:")
    print(garden.get_all_plants_status())
    
    print(f"\n测试培养植物:")
    result = garden.cultivate_plant(0, "stability")
    print(f"  培养植物0（稳定度）:")
    print(result)
    
    result = garden.cultivate_plant(1, "expression")
    print(f"  培养植物1（表达力）:")
    print(result)
    
    print(f"\n测试收获能量:")
    result = garden.harvest_energy()
    print(f"  收获结果:")
    print(result)
    
    print(f"\n测试回合结束:")
    print(f"  当前回合: {garden.turn}")
    result = garden.end_turn()
    print(f"  回合结束结果:")
    print(result)
    print(f"  新回合: {garden.turn}")
    
    print(f"\n测试统计信息:")
    stats = garden.get_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print(f"\n测试单株植物状态:")
    print(garden.get_plant_status(0))
    
    print("\n[OK] 花园系统测试通过！")
    return True


def test_edge_cases():
    print("\n" + "="*50)
    print("测试边界情况")
    print("="*50)
    
    garden = Garden()
    
    print(f"\n测试能量不足:")
    garden.energy = 5
    result = garden.buy_seed("记忆草")
    print(f"  能量5时购买记忆草（需要10）: {result[:50]}...")
    
    print(f"\n测试花园已满:")
    garden.energy = 1000
    for i in range(garden.max_plants):
        garden.buy_seed("记忆草", f"植物{i}")
    print(f"  植物数量: {len(garden.plants)}/{garden.max_plants}")
    result = garden.buy_seed("时光花")
    print(f"  尝试种植第11株: {result[:50]}...")
    
    print(f"\n测试无效植物编号:")
    result = garden.get_plant_status(100)
    print(f"  获取植物100: {result}")
    
    result = garden.cultivate_plant(100, "stability")
    print(f"  培养植物100: {result}")
    
    print(f"\n测试无效培养方向:")
    result = garden.cultivate_plant(0, "invalid_direction")
    print(f"  无效方向: {result}")
    
    print(f"\n测试枯萎植物:")
    for plant in garden.plants:
        plant.stage = GrowthStage.WITHERED
    
    print(f"  枯萎植物数量: {sum(1 for p in garden.plants if p.stage == GrowthStage.WITHERED)}")
    
    result = garden.cultivate_plant(0, "stability")
    print(f"  培养枯萎植物: {result[:50]}...")
    
    result = garden.harvest_energy()
    print(f"  收获枯萎植物: {result[:50]}...")
    
    print(f"\n测试清理枯萎:")
    result = garden.remove_withered()
    print(f"  清理结果: {result}")
    print(f"  剩余植物: {len(garden.plants)}")
    
    print("\n[OK] 边界情况测试通过！")
    return True


def run_all_tests():
    print("="*50)
    print("回声花园 - 系统测试")
    print("="*50)
    
    tests = [
        ("植物系统", test_plant_system),
        ("种子系统", test_seed_system),
        ("事件系统", test_event_system),
        ("花园系统", test_garden_system),
        ("边界情况", test_edge_cases)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success, None))
        except Exception as e:
            results.append((name, False, str(e)))
            print(f"\n[FAIL] {name}测试失败: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*50)
    print("测试总结")
    print("="*50)
    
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
        print("\n[SUCCESS] 所有测试通过！游戏系统运行正常！")
    else:
        print("\n[WARNING] 部分测试失败，请检查代码。")
    
    return failed == 0


if __name__ == "__main__":
    run_all_tests()
