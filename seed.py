import random
from typing import Dict, List, Optional
from plant import Plant


class SeedType:
    def __init__(self, name: str, base_price: int, rarity: str, 
                 stability_bonus: int = 0, expression_bonus: int = 0, 
                 mutation_bonus: int = 0):
        self.name = name
        self.base_price = base_price
        self.rarity = rarity
        self.stability_bonus = stability_bonus
        self.expression_bonus = expression_bonus
        self.mutation_bonus = mutation_bonus
    
    def get_price(self) -> int:
        price_multiplier = {
            "普通": 1.0,
            "稀有": 1.5,
            "史诗": 2.5,
            "传说": 4.0
        }
        multiplier = price_multiplier.get(self.rarity, 1.0)
        return int(self.base_price * multiplier)
    
    def create_plant(self, custom_name: Optional[str] = None) -> Plant:
        plant = Plant(self.name, custom_name or self.name)
        
        plant.stability = min(plant.stability + self.stability_bonus, plant.max_stability)
        plant.expression = min(plant.expression + self.expression_bonus, plant.max_expression)
        plant.mutation_rate = min(plant.mutation_rate + self.mutation_bonus, plant.max_mutation_rate)
        
        return plant
    
    def get_description(self) -> str:
        lines = [
            f"【{self.rarity}】{self.name}种子",
            f"价格: {self.get_price()} 回声能量"
        ]
        
        bonuses = []
        if self.stability_bonus > 0:
            bonuses.append(f"稳定度+{self.stability_bonus}")
        if self.expression_bonus > 0:
            bonuses.append(f"表达力+{self.expression_bonus}")
        if self.mutation_bonus > 0:
            bonuses.append(f"变异率+{self.mutation_bonus}")
        
        if bonuses:
            lines.append(f"属性加成: {', '.join(bonuses)}")
        
        return "\n".join(lines)


SEED_CATALOG: Dict[str, SeedType] = {
    "记忆草": SeedType(
        name="记忆草",
        base_price=10,
        rarity="普通",
        stability_bonus=5
    ),
    "时光花": SeedType(
        name="时光花",
        base_price=15,
        rarity="普通",
        expression_bonus=5
    ),
    "星空藤": SeedType(
        name="星空藤",
        base_price=20,
        rarity="普通",
        mutation_bonus=5
    ),
    "情感树": SeedType(
        name="情感树",
        base_price=30,
        rarity="稀有",
        stability_bonus=10,
        expression_bonus=5
    ),
    "梦境莲": SeedType(
        name="梦境莲",
        base_price=35,
        rarity="稀有",
        expression_bonus=10,
        mutation_bonus=5
    ),
    "幻影木": SeedType(
        name="幻影木",
        base_price=40,
        rarity="稀有",
        stability_bonus=5,
        mutation_bonus=10
    ),
    "永恒心": SeedType(
        name="永恒心",
        base_price=80,
        rarity="史诗",
        stability_bonus=20,
        expression_bonus=15,
        mutation_bonus=5
    ),
    "命运轮": SeedType(
        name="命运轮",
        base_price=100,
        rarity="史诗",
        stability_bonus=10,
        expression_bonus=20,
        mutation_bonus=15
    ),
    "创世种": SeedType(
        name="创世种",
        base_price=200,
        rarity="传说",
        stability_bonus=25,
        expression_bonus=25,
        mutation_bonus=25
    )
}


class SeedManager:
    @staticmethod
    def get_seed_names() -> List[str]:
        return list(SEED_CATALOG.keys())
    
    @staticmethod
    def get_seed_by_name(name: str) -> Optional[SeedType]:
        return SEED_CATALOG.get(name)
    
    @staticmethod
    def get_seeds_by_rarity(rarity: str) -> List[SeedType]:
        return [seed for seed in SEED_CATALOG.values() if seed.rarity == rarity]
    
    @staticmethod
    def get_random_seed() -> SeedType:
        weights = {
            "普通": 60,
            "稀有": 25,
            "史诗": 12,
            "传说": 3
        }
        
        weighted_seeds = []
        for seed in SEED_CATALOG.values():
            weighted_seeds.extend([seed] * weights.get(seed.rarity, 10))
        
        return random.choice(weighted_seeds)
    
    @staticmethod
    def display_catalog() -> str:
        lines = ["【种子商店】", ""]
        
        rarity_order = ["普通", "稀有", "史诗", "传说"]
        for rarity in rarity_order:
            seeds = SeedManager.get_seeds_by_rarity(rarity)
            if seeds:
                lines.append(f"{'='*10} {rarity} {'='*10}")
                for seed in seeds:
                    lines.append(seed.get_description())
                    lines.append("")
        
        return "\n".join(lines)
