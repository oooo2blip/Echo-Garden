import sys
import os
from typing import Optional

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from garden import Garden
from seed import SeedManager


class GameUI:
    def __init__(self):
        self.garden = Garden()
        self.running = True
    
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self):
        print("="*50)
        print(f"        🌿 回声花园 - 第 {self.garden.turn} 轮 🌿")
        print("="*50)
        print(f"回声能量: {self.garden.energy}")
        print(f"植物数量: {len(self.garden.plants)}/{self.garden.max_plants}")
        print("="*50)
        print()
    
    def print_menu(self):
        print("\n【主菜单】")
        print("1. 查看花园")
        print("2. 种子商店")
        print("3. 培养植物")
        print("4. 收获能量")
        print("5. 清理枯萎")
        print("6. 结束回合")
        print("7. 游戏说明")
        print("0. 退出游戏")
        print()
    
    def get_input(self, prompt: str, valid_options: Optional[list] = None) -> str:
        while True:
            choice = input(prompt).strip()
            
            if valid_options is None:
                if choice:
                    return choice
                print("输入不能为空，请重新输入。")
                continue
            
            if choice in valid_options:
                return choice
            
            print(f"无效输入。请选择: {', '.join(valid_options)}")
    
    def view_garden(self):
        self.clear_screen()
        print(self.garden.get_all_plants_status())
        print()
        input("按回车键返回主菜单...")
    
    def seed_shop(self):
        while True:
            self.clear_screen()
            print("【种子商店】")
            print("="*50)
            print(f"当前能量: {self.garden.energy}")
            print()
            
            seed_names = SeedManager.get_seed_names()
            for i, name in enumerate(seed_names, 1):
                seed = SeedManager.get_seed_by_name(name)
                if seed:
                    price = seed.get_price()
                    can_afford = "✓" if self.garden.energy >= price else "✗"
                    print(f"{i}. [{can_afford}] {seed.rarity} - {name} ({price}能量)")
            
            print()
            print(f"{len(seed_names) + 1}. 神秘种子（随机品质）")
            print("0. 返回主菜单")
            print()
            
            choice = self.get_input("请选择要购买的种子: ", 
                                   [str(i) for i in range(len(seed_names) + 2)])
            
            if choice == "0":
                return
            
            if choice == str(len(seed_names) + 1):
                custom_name = input("为这株植物起个名字（直接回车使用默认名称）: ").strip()
                result = self.garden.buy_random_seed(custom_name if custom_name else None)
                self.clear_screen()
                print(result)
                print()
                input("按回车键继续...")
                continue
            
            seed_index = int(choice) - 1
            if 0 <= seed_index < len(seed_names):
                seed_name = seed_names[seed_index]
                seed = SeedManager.get_seed_by_name(seed_name)
                if seed:
                    print()
                    print(f"你选择了: {seed_name}")
                    print(f"价格: {seed.get_price()} 能量")
                    
                    custom_name = input("为这株植物起个名字（直接回车使用默认名称）: ").strip()
                    result = self.garden.buy_seed(seed_name, custom_name if custom_name else None)
                    self.clear_screen()
                    print(result)
                    print()
                    input("按回车键继续...")
    
    def cultivate_plant(self):
        if not self.garden.plants:
            self.clear_screen()
            print("花园中还没有植物！先去种子商店买一些吧。")
            print()
            input("按回车键返回主菜单...")
            return
        
        while True:
            self.clear_screen()
            print("【培养植物】")
            print("="*50)
            print(f"当前能量: {self.garden.energy}")
            print(f"培养费用: 10 能量/次")
            print()
            
            active_plants = []
            for i, plant in enumerate(self.garden.plants):
                if plant.stage.value != "枯萎":
                    active_plants.append((i, plant))
                    status = f"[{i+1}] {plant.name} - {plant.stage.value}"
                    print(f"{status}")
                    print(f"    稳定度:{plant.stability} 表达力:{plant.expression} 变异率:{plant.mutation_rate}")
                    print()
            
            if not active_plants:
                print("没有可以培养的植物（所有植物都已枯萎）。")
                print()
                input("按回车键返回主菜单...")
                return
            
            print("0. 返回主菜单")
            print()
            
            choice = self.get_input("请选择要培养的植物编号: ", 
                                   [str(i) for i in range(len(self.garden.plants) + 1)])
            
            if choice == "0":
                return
            
            plant_index = int(choice) - 1
            if 0 <= plant_index < len(self.garden.plants):
                plant = self.garden.plants[plant_index]
                
                if plant.stage.value == "枯萎":
                    print(f"\n「{plant.name}」已经枯萎了，无法培养。")
                    input("按回车键继续...")
                    continue
                
                print()
                print(f"【培养方向】")
                print("1. 稳定度 - 提升稳定性，降低枯萎风险")
                print("2. 表达力 - 提升能量产出")
                print("3. 变异率 - 提升特殊进化概率（但会降低稳定性）")
                print("0. 取消")
                print()
                
                direction_choice = self.get_input("请选择培养方向: ", ["0", "1", "2", "3"])
                
                if direction_choice == "0":
                    continue
                
                direction_map = {
                    "1": "stability",
                    "2": "expression",
                    "3": "mutation"
                }
                
                result = self.garden.cultivate_plant(plant_index, direction_map[direction_choice])
                self.clear_screen()
                print(result)
                print()
                input("按回车键继续...")
    
    def harvest_energy(self):
        self.clear_screen()
        result = self.garden.harvest_energy()
        print(result)
        print()
        input("按回车键返回主菜单...")
    
    def remove_withered(self):
        self.clear_screen()
        result = self.garden.remove_withered()
        print(result)
        print()
        input("按回车键返回主菜单...")
    
    def end_turn(self):
        self.clear_screen()
        print("【回合结束】")
        print("="*50)
        result = self.garden.end_turn()
        print(result)
        print()
        input("按回车键继续...")
    
    def show_help(self):
        help_text = """
【游戏说明】

🌿 回声花园 🌿

欢迎来到回声花园！这是一个充满神秘与奇迹的地方，
你可以在这里种植记忆种子，培养独特的植物，
收集珍贵的回声能量。

【核心玩法】
1. 种植种子 - 在种子商店购买种子，种植到花园中
2. 培养植物 - 选择不同方向培养植物，提升其属性
3. 收获能量 - 成熟的植物会产出回声能量
4. 应对事件 - 每回合可能触发随机事件

【植物属性】
• 稳定度 - 影响植物是否会枯萎，越高越安全
• 表达力 - 影响能量产出，越高产出越多
• 变异率 - 影响特殊进化概率，越高越可能变异

【培养方向】
• 稳定度方向 - 提升稳定性，降低其他属性
• 表达力方向 - 提升产出，略微降低稳定性
• 变异率方向 - 提升变异概率，大幅降低稳定性

【种子品质】
• 普通种子 - 基础属性加成
• 稀有种子 - 双重属性加成
• 史诗种子 - 全面属性加成
• 传说种子 - 超高属性加成

【随机事件】
每回合结束后可能触发各种随机事件：
• 突变奇迹 - 植物获得特殊能力，产出翻倍
• 枯萎风暴 - 稳定性低的植物可能枯萎
• 融合奇迹 - 两株植物融合，属性大幅提升
• 能量潮涌 - 获得额外能量
• 生长浪潮 - 植物加速成长
• 神秘馈赠 - 神秘旅者留下礼物

【游戏目标】
培养你的花园，收集更多能量，
培育出珍稀的特殊植物，
享受每一轮的惊喜与挑战！

祝你游戏愉快！🌱
"""
        self.clear_screen()
        print(help_text)
        print()
        input("按回车键返回主菜单...")
    
    def run(self):
        welcome_message = """
╔══════════════════════════════════════════════╗
║                                                ║
║           🌿 欢迎来到回声花园 🌿             ║
║                                                ║
║     在这里，每一颗种子都承载着一段记忆，      ║
║     每一株植物都诉说着一个故事。               ║
║                                                ║
║     种下你的记忆种子，让它们在花园中绽放，     ║
║     收集珍贵的回声能量，创造属于你的奇迹。     ║
║                                                ║
╚══════════════════════════════════════════════╝
"""
        self.clear_screen()
        print(welcome_message)
        print()
        input("按回车键开始游戏...")
        
        while self.running:
            self.clear_screen()
            self.print_header()
            self.print_menu()
            
            choice = self.get_input("请选择操作: ", ["0", "1", "2", "3", "4", "5", "6", "7"])
            
            if choice == "0":
                print("\n感谢游玩回声花园！再见！🌿")
                self.running = False
            elif choice == "1":
                self.view_garden()
            elif choice == "2":
                self.seed_shop()
            elif choice == "3":
                self.cultivate_plant()
            elif choice == "4":
                self.harvest_energy()
            elif choice == "5":
                self.remove_withered()
            elif choice == "6":
                self.end_turn()
            elif choice == "7":
                self.show_help()


def main():
    game = GameUI()
    game.run()


if __name__ == "__main__":
    main()
