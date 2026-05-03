import random
from typing import List, Callable, Optional, Tuple
from plant import Plant, GrowthStage


class GameEvent:
    def __init__(self, name: str, description: str, probability: float):
        self.name = name
        self.description = description
        self.probability = probability
        self.is_positive = True
    
    def can_trigger(self, plants: List[Plant], energy: int) -> bool:
        return random.random() < self.probability
    
    def execute(self, plants: List[Plant], energy: int) -> Tuple[str, int]:
        raise NotImplementedError("Subclasses must implement execute method")


class MutationEvent(GameEvent):
    def __init__(self):
        super().__init__(
            name="【突变奇迹】",
            description="神秘的能量波动让一株植物发生了惊人的变异！",
            probability=0.08
        )
    
    def can_trigger(self, plants: List[Plant], energy: int) -> bool:
        if not super().can_trigger(plants, energy):
            return False
        active_plants = [p for p in plants if p.stage != GrowthStage.WITHERED and not p.is_special]
        return len(active_plants) > 0
    
    def execute(self, plants: List[Plant], energy: int) -> Tuple[str, int]:
        active_plants = [p for p in plants if p.stage != GrowthStage.WITHERED and not p.is_special]
        if not active_plants:
            return "没有合适的植物可以发生突变。", energy
        
        plant = random.choice(active_plants)
        plant.mutate()
        
        messages = [
            f"{self.name}",
            self.description,
            f"",
            f"「{plant.name}」在神秘能量的影响下，展现出了非凡的特质！"
        ]
        
        if plant.special_name:
            messages.append(f"它获得了「{plant.special_name}」的称号，能量产出翻倍！")
        
        messages.append(f"")
        messages.append(f"属性变化：")
        messages.append(f"  稳定度 +20，表达力 +20")
        
        return "\n".join(messages), energy


class WitherEvent(GameEvent):
    def __init__(self):
        super().__init__(
            name="【枯萎风暴】",
            description="一场无形的风暴席卷了花园，威胁着植物的生命...",
            probability=0.10
        )
    
    def can_trigger(self, plants: List[Plant], energy: int) -> bool:
        if not super().can_trigger(plants, energy):
            return False
        active_plants = [p for p in plants if p.stage != GrowthStage.WITHERED]
        return len(active_plants) > 0
    
    def execute(self, plants: List[Plant], energy: int) -> Tuple[str, int]:
        active_plants = [p for p in plants if p.stage != GrowthStage.WITHERED]
        if not active_plants:
            return "花园中没有活跃的植物。", energy
        
        messages = [
            f"{self.name}",
            self.description,
            f""
        ]
        
        affected_count = 0
        for plant in active_plants:
            if plant.check_wither():
                affected_count += 1
                messages.append(f"「{plant.name}」无法承受风暴的侵袭，枯萎了...")
        
        if affected_count == 0:
            messages.append(f"但你的植物们足够坚强，全部挺过了这场危机！")
        else:
            messages.append(f"")
            messages.append(f"共有 {affected_count} 株植物枯萎了。")
        
        return "\n".join(messages), energy


class FusionEvent(GameEvent):
    def __init__(self):
        super().__init__(
            name="【融合奇迹】",
            description="两株植物在神秘力量的牵引下，开始了融合...",
            probability=0.05
        )
        self.is_positive = True
    
    def can_trigger(self, plants: List[Plant], energy: int) -> bool:
        if not super().can_trigger(plants, energy):
            return False
        active_plants = [p for p in plants if p.stage != GrowthStage.WITHERED and p.stage != GrowthStage.SEED]
        return len(active_plants) >= 2
    
    def execute(self, plants: List[Plant], energy: int) -> Tuple[str, int]:
        active_plants = [p for p in plants if p.stage != GrowthStage.WITHERED and p.stage != GrowthStage.SEED]
        if len(active_plants) < 2:
            return "需要至少两株非种子阶段的植物才能触发融合。", energy
        
        plant1, plant2 = random.sample(active_plants, 2)
        
        messages = [
            f"{self.name}",
            self.description,
            f"",
            f"「{plant1.name}」和「{plant2.name}」相互吸引，开始融合..."
        ]
        
        if plant1.is_special or plant2.is_special:
            primary = plant1 if plant1.is_special else plant2
            secondary = plant2 if plant1.is_special else plant1
            
            primary.stability = min(primary.stability + secondary.stability // 2, primary.max_stability)
            primary.expression = min(primary.expression + secondary.expression // 2, primary.max_expression)
            primary.mutation_rate = min(primary.mutation_rate + secondary.mutation_rate // 2, primary.max_mutation_rate)
            
            plants.remove(secondary)
            
            messages.append(f"融合完成！")
            messages.append(f"「{primary.name}」吸收了「{secondary.name}」，属性大幅提升！")
            messages.append(f"")
            messages.append(f"属性变化：")
            messages.append(f"  稳定度 +{secondary.stability // 2}")
            messages.append(f"  表达力 +{secondary.expression // 2}")
            messages.append(f"  变异率 +{secondary.mutation_rate // 2}")
        else:
            plant1.stability = min(plant1.stability + plant2.stability // 3, plant1.max_stability)
            plant1.expression = min(plant1.expression + plant2.expression // 3, plant1.max_expression)
            plant1.mutation_rate = min(plant1.mutation_rate + plant2.mutation_rate // 3, plant1.max_mutation_rate)
            
            plants.remove(plant2)
            
            messages.append(f"融合完成！")
            messages.append(f"「{plant1.name}」与「{plant2.name}」融为一体，变得更加强大！")
            messages.append(f"")
            messages.append(f"属性变化：")
            messages.append(f"  稳定度 +{plant2.stability // 3}")
            messages.append(f"  表达力 +{plant2.expression // 3}")
            messages.append(f"  变异率 +{plant2.mutation_rate // 3}")
        
        return "\n".join(messages), energy


class EnergySurgeEvent(GameEvent):
    def __init__(self):
        super().__init__(
            name="【能量潮涌】",
            description="来自未知深处的能量波动，为花园带来了额外的能量！",
            probability=0.12
        )
    
    def execute(self, plants: List[Plant], energy: int) -> Tuple[str, int]:
        bonus = random.randint(15, 40)
        energy += bonus
        
        messages = [
            f"{self.name}",
            self.description,
            f"",
            f"你感受到一股温暖的能量涌入花园...",
            f"获得了 {bonus} 点回声能量！"
        ]
        
        return "\n".join(messages), energy


class GrowthSpurtEvent(GameEvent):
    def __init__(self):
        super().__init__(
            name="【生长浪潮】",
            description="花园中的植物们感受到了春天的呼唤，开始加速生长！",
            probability=0.08
        )
    
    def can_trigger(self, plants: List[Plant], energy: int) -> bool:
        if not super().can_trigger(plants, energy):
            return False
        active_plants = [p for p in plants if p.stage != GrowthStage.WITHERED and p.stage != GrowthStage.MATURE]
        return len(active_plants) > 0
    
    def execute(self, plants: List[Plant], energy: int) -> Tuple[str, int]:
        active_plants = [p for p in plants if p.stage != GrowthStage.WITHERED and p.stage != GrowthStage.MATURE]
        if not active_plants:
            return "花园中没有可以成长的植物。", energy
        
        messages = [
            f"{self.name}",
            self.description,
            f""
        ]
        
        grown_count = 0
        for plant in active_plants:
            original_stage = plant.stage
            if plant.grow(increase_age=False):
                grown_count += 1
                messages.append(f"「{plant.name}」从「{original_stage.value}」成长为「{plant.stage.value}」！")
        
        if grown_count == 0:
            messages.append(f"但植物们还没有准备好成长...")
        else:
            messages.append(f"")
            messages.append(f"共有 {grown_count} 株植物成长了！")
        
        return "\n".join(messages), energy


class MysteryGiftEvent(GameEvent):
    def __init__(self):
        super().__init__(
            name="【神秘馈赠】",
            description="一位神秘的旅者路过你的花园，留下了一份礼物...",
            probability=0.06
        )
    
    def execute(self, plants: List[Plant], energy: int) -> Tuple[str, int]:
        gift_type = random.choice(["energy", "mutation", "stability"])
        
        messages = [
            f"{self.name}",
            self.description,
            f""
        ]
        
        if gift_type == "energy":
            bonus = random.randint(30, 60)
            energy += bonus
            messages.append(f"旅者留下了 {bonus} 点回声能量作为祝福！")
        
        elif gift_type == "mutation":
            active_plants = [p for p in plants if p.stage != GrowthStage.WITHERED and not p.is_special]
            if active_plants:
                plant = random.choice(active_plants)
                plant.mutation_rate = min(plant.mutation_rate + 30, plant.max_mutation_rate)
                messages.append(f"旅者对「{plant.name}」施展了神秘的祝福，变异率 +30！")
            else:
                bonus = 20
                energy += bonus
                messages.append(f"旅者留下了 {bonus} 点回声能量作为祝福！")
        
        else:
            active_plants = [p for p in plants if p.stage != GrowthStage.WITHERED]
            if active_plants:
                plant = random.choice(active_plants)
                plant.stability = min(plant.stability + 30, plant.max_stability)
                messages.append(f"旅者对「{plant.name}」施展了守护魔法，稳定度 +30！")
            else:
                bonus = 20
                energy += bonus
                messages.append(f"旅者留下了 {bonus} 点回声能量作为祝福！")
        
        return "\n".join(messages), energy


class EventManager:
    def __init__(self):
        self.events: List[GameEvent] = [
            MutationEvent(),
            WitherEvent(),
            FusionEvent(),
            EnergySurgeEvent(),
            GrowthSpurtEvent(),
            MysteryGiftEvent()
        ]
    
    def check_and_trigger(self, plants: List[Plant], energy: int) -> Tuple[Optional[str], int]:
        triggered_events = []
        
        for event in self.events:
            if event.can_trigger(plants, energy):
                result, energy = event.execute(plants, energy)
                triggered_events.append(result)
        
        if triggered_events:
            return "\n\n" + "\n\n".join(triggered_events), energy
        
        return None, energy
