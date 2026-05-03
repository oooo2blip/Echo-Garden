from typing import List, Optional, Dict, Any
from plant import Plant, GrowthStage
from seed import SeedManager, SeedType
from event import EventManager


class Garden:
    def __init__(self):
        self.plants: List[Plant] = []
        self.energy = 100
        self.turn = 1
        self.max_plants = 10
        self.event_manager = EventManager()
        self.name = "回声花园"
    
    def buy_seed(self, seed_name: str, custom_name: Optional[str] = None) -> str:
        seed = SeedManager.get_seed_by_name(seed_name)
        if not seed:
            return f"错误：没有找到名为「{seed_name}」的种子。"
        
        price = seed.get_price()
        if self.energy < price:
            return f"能量不足！需要 {price} 点能量，但你只有 {self.energy} 点。"
        
        if len(self.plants) >= self.max_plants:
            return f"花园已满！最多只能种植 {self.max_plants} 株植物。"
        
        self.energy -= price
        plant = seed.create_plant(custom_name)
        self.plants.append(plant)
        
        messages = [
            f"成功种植了「{plant.name}」！",
            f"",
            f"初始属性：",
            f"  稳定度: {plant.stability}",
            f"  表达力: {plant.expression}",
            f"  变异率: {plant.mutation_rate}",
            f"",
            f"剩余能量: {self.energy}"
        ]
        
        return "\n".join(messages)
    
    def buy_random_seed(self, custom_name: Optional[str] = None) -> str:
        seed = SeedManager.get_random_seed()
        price = seed.get_price()
        
        if self.energy < price:
            return f"能量不足！随机种子需要 {price} 点能量，但你只有 {self.energy} 点。"
        
        if len(self.plants) >= self.max_plants:
            return f"花园已满！最多只能种植 {self.max_plants} 株植物。"
        
        self.energy -= price
        plant = seed.create_plant(custom_name)
        self.plants.append(plant)
        
        messages = [
            f"神秘的种子飘落，化作了「{plant.name}」！",
            f"",
            f"【{seed.rarity}】品质",
            f"",
            f"初始属性：",
            f"  稳定度: {plant.stability}",
            f"  表达力: {plant.expression}",
            f"  变异率: {plant.mutation_rate}",
            f"",
            f"剩余能量: {self.energy}"
        ]
        
        return "\n".join(messages)
    
    def cultivate_plant(self, plant_index: int, direction: str) -> str:
        if plant_index < 0 or plant_index >= len(self.plants):
            return "无效的植物编号。"
        
        plant = self.plants[plant_index]
        
        if plant.stage == GrowthStage.WITHERED:
            return f"「{plant.name}」已经枯萎了，无法培养。"
        
        valid_directions = ["stability", "expression", "mutation"]
        if direction not in valid_directions:
            direction_names = {
                "stability": "稳定度",
                "expression": "表达力",
                "mutation": "变异率"
            }
            return f"无效的培养方向。可选：{', '.join([direction_names[d] for d in valid_directions])}"
        
        cost = 10
        if self.energy < cost:
            return f"能量不足！培养需要 {cost} 点能量，但你只有 {self.energy} 点。"
        
        self.energy -= cost
        result = plant.cultivate(direction)
        
        direction_names = {
            "stability": "稳定度",
            "expression": "表达力",
            "mutation": "变异率"
        }
        
        messages = [
            f"对「{plant.name}」进行了【{direction_names[direction]}】方向的培养。",
            f"",
            result,
            f"",
            f"剩余能量: {self.energy}"
        ]
        
        return "\n".join(messages)
    
    def harvest_energy(self) -> str:
        total_harvested = 0
        harvested_plants = []
        
        for plant in self.plants:
            if plant.stage in [GrowthStage.SAPLING, GrowthStage.MATURE]:
                energy = plant.harvest_energy()
                if energy > 0:
                    total_harvested += energy
                    harvested_plants.append(f"「{plant.name}」产出 {energy} 点能量")
        
        self.energy += total_harvested
        
        if harvested_plants:
            messages = [
                "【能量收获】",
                "",
                "\n".join(harvested_plants),
                f"",
                f"总计收获: {total_harvested} 点回声能量",
                f"当前能量: {self.energy}"
            ]
        else:
            messages = [
                "【能量收获】",
                "",
                "花园中没有可以收获的植物。",
                "植物需要成长到「树苗」或「成熟」阶段才能产出能量。",
                f"",
                f"当前能量: {self.energy}"
            ]
        
        return "\n".join(messages)
    
    def end_turn(self) -> str:
        messages = []
        
        grown_plants = []
        for plant in self.plants:
            if plant.stage != GrowthStage.WITHERED:
                original_stage = plant.stage
                if plant.grow():
                    grown_plants.append(f"「{plant.name}」从「{original_stage.value}」成长为「{plant.stage.value}」")
        
        if grown_plants:
            messages.append("【植物成长】")
            messages.extend(grown_plants)
            messages.append("")
        
        event_result, self.energy = self.event_manager.check_and_trigger(self.plants, self.energy)
        if event_result:
            messages.append(event_result)
            messages.append("")
        
        self.turn += 1
        
        if not messages:
            messages.append("这一轮平静地过去了...")
        
        messages.append("")
        messages.append(f"【第 {self.turn} 轮开始】")
        messages.append(f"当前能量: {self.energy}")
        
        return "\n".join(messages)
    
    def get_plant_status(self, plant_index: int) -> str:
        if plant_index < 0 or plant_index >= len(self.plants):
            return "无效的植物编号。"
        
        return self.plants[plant_index].get_status()
    
    def get_all_plants_status(self) -> str:
        if not self.plants:
            return "花园中还没有植物。去种子商店买一些吧！"
        
        messages = [
            f"【{self.name}】- 第 {self.turn} 轮",
            f"植物数量: {len(self.plants)}/{self.max_plants}",
            f"能量: {self.energy}",
            f"",
            f"{'='*40}"
        ]
        
        for i, plant in enumerate(self.plants):
            status = plant.get_status()
            lines = status.split("\n")
            lines[0] = f"[{i+1}] {lines[0]}"
            messages.extend(lines)
            messages.append("")
        
        messages.append(f"{'='*40}")
        
        return "\n".join(messages)
    
    def remove_withered(self) -> str:
        withered_plants = [p for p in self.plants if p.stage == GrowthStage.WITHERED]
        
        if not withered_plants:
            return "花园中没有枯萎的植物。"
        
        removed_count = len(withered_plants)
        for plant in withered_plants:
            self.plants.remove(plant)
        
        return f"清理了 {removed_count} 株枯萎的植物，花园恢复了生机。"
    
    def get_stats(self) -> Dict[str, Any]:
        stats = {
            "turn": self.turn,
            "energy": self.energy,
            "total_plants": len(self.plants),
            "max_plants": self.max_plants,
            "withered_count": 0,
            "mature_count": 0,
            "special_count": 0
        }
        
        for plant in self.plants:
            if plant.stage == GrowthStage.WITHERED:
                stats["withered_count"] += 1
            if plant.stage == GrowthStage.MATURE:
                stats["mature_count"] += 1
            if plant.is_special:
                stats["special_count"] += 1
        
        stats["active_plants"] = stats["total_plants"] - stats["withered_count"]
        
        return stats
    
    def get_catalog(self) -> str:
        return SeedManager.display_catalog()
