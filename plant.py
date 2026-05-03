import random
from enum import Enum
from typing import Optional


class GrowthStage(Enum):
    SEED = "种子"
    SPROUT = "幼苗"
    SAPLING = "树苗"
    MATURE = "成熟"
    WITHERED = "枯萎"


class Plant:
    def __init__(self, plant_type: str, name: str):
        self.type = plant_type
        self.name = name
        self.stage = GrowthStage.SEED
        self.age = 0
        
        self.stability = random.randint(30, 70)
        self.expression = random.randint(20, 50)
        self.mutation_rate = random.randint(5, 20)
        
        self.max_stability = 100
        self.max_expression = 100
        self.max_mutation_rate = 100
        
        self.is_special = False
        self.special_name: Optional[str] = None
    
    def grow(self, increase_age: bool = True) -> bool:
        if self.stage == GrowthStage.WITHERED:
            return False
        
        if increase_age:
            self.age += 1
        
        growth_stages = [
            GrowthStage.SEED,
            GrowthStage.SPROUT,
            GrowthStage.SAPLING,
            GrowthStage.MATURE
        ]
        
        current_index = growth_stages.index(self.stage)
        if current_index >= len(growth_stages) - 1:
            return False
        
        roll = random.randint(1, 100)
        if roll <= self.stability:
            self.stage = growth_stages[current_index + 1]
            return True
        
        return False
    
    def cultivate(self, direction: str) -> str:
        if self.stage == GrowthStage.WITHERED:
            return "这株植物已经枯萎了。"
        
        messages = []
        
        if direction == "stability":
            increase = random.randint(10, 25)
            self.stability = min(self.stability + increase, self.max_stability)
            messages.append(f"稳定度提升了 {increase} 点！")
            
            self.expression = max(self.expression - random.randint(0, 5), 0)
            self.mutation_rate = max(self.mutation_rate - random.randint(0, 5), 0)
            
        elif direction == "expression":
            increase = random.randint(10, 25)
            self.expression = min(self.expression + increase, self.max_expression)
            messages.append(f"表达力提升了 {increase} 点！")
            
            self.stability = max(self.stability - random.randint(0, 5), 0)
            self.mutation_rate = min(self.mutation_rate + random.randint(0, 3), self.max_mutation_rate)
            
        elif direction == "mutation":
            increase = random.randint(10, 25)
            self.mutation_rate = min(self.mutation_rate + increase, self.max_mutation_rate)
            messages.append(f"变异率提升了 {increase} 点！")
            
            self.stability = max(self.stability - random.randint(5, 10), 0)
            messages.append("警告：稳定性有所下降！")
        
        return " ".join(messages)
    
    def harvest_energy(self) -> int:
        if self.stage == GrowthStage.WITHERED:
            return 0
        
        if self.stage in [GrowthStage.SEED, GrowthStage.SPROUT]:
            return 0
        
        base_energy = {
            GrowthStage.SAPLING: 5,
            GrowthStage.MATURE: 15
        }
        
        energy = base_energy.get(self.stage, 0)
        energy += int(self.expression / 10)
        
        if self.is_special:
            energy *= 2
        
        self.expression = max(self.expression - random.randint(5, 15), 0)
        
        return energy
    
    def check_wither(self) -> bool:
        if self.stage == GrowthStage.WITHERED:
            return False
        
        wither_chance = (100 - self.stability) // 2
        roll = random.randint(1, 100)
        if roll <= wither_chance:
            self.stage = GrowthStage.WITHERED
            return True
        
        return False
    
    def mutate(self) -> bool:
        if self.stage == GrowthStage.WITHERED:
            return False
        
        roll = random.randint(1, 100)
        if roll <= self.mutation_rate:
            self.is_special = True
            
            special_names = [
                "星辉", "月华", "风吟", "雨落", "雪舞",
                "火焰", "水晶", "金辉", "梦境", "幻影"
            ]
            self.special_name = random.choice(special_names)
            
            self.stability = min(self.stability + 20, self.max_stability)
            self.expression = min(self.expression + 20, self.max_expression)
            
            return True
        
        return False
    
    def get_status(self) -> str:
        status_lines = [
            f"【{self.name}】"
        ]
        
        if self.is_special and self.special_name:
            status_lines[0] = f"【✦{self.special_name}·{self.name}✦】"
        
        status_lines.extend([
            f"类型: {self.type}",
            f"阶段: {self.stage.value}",
            f"年龄: {self.age}",
            f"",
            f"属性:",
            f"  稳定度: {self.stability}/{self.max_stability}",
            f"  表达力: {self.expression}/{self.max_expression}",
            f"  变异率: {self.mutation_rate}/{self.max_mutation_rate}"
        ])
        
        if self.is_special:
            status_lines.append(f"状态: ✨ 特殊变异，能量产出翻倍！")
        
        if self.stage == GrowthStage.WITHERED:
            status_lines.append(f"状态: 💀 已枯萎")
        
        return "\n".join(status_lines)
