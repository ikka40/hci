import time
import random

class MemoryChunk:
    def __init__(self, content):
        self.content = content
        self.strength = 1.0  # Initial strength (0.0 to 1.0)
        self.rehearsal_count = 0
        self.in_ltm = False

    def __repr__(self):
        status = "LTM" if self.in_ltm else f"STM (Strength: {self.strength:.2f}, Rehearsals: {self.rehearsal_count})"
        return f"['{self.content}' | {status}]"

class CognitiveMemorySystem:
    def __init__(self, stm_capacity=7, decay_rate=0.1, ltm_threshold=3):
        """
        :param stm_capacity: Average human STM limit (7 ± 2)
        :param decay_rate: Rate at which unrehearsed items decay per tick
        :param ltm_threshold: Number of rehearsals required to consolidate into LTM
        """
        self.stm_capacity = stm_capacity
        self.decay_rate = decay_rate
        self.ltm_threshold = ltm_threshold
        
        self.stm = []
        self.ltm = []

    def add_chunk(self, content):
        """Adds a new item to STM. If capacity is exceeded, weakest item is forgotten."""
        # Check if item already exists
        for chunk in self.stm:
            if chunk.content == content:
                print(f"-> Item '{content}' already in STM. Rehearsing instead.")
                self.rehearse(content)
                return

        new_chunk = MemoryChunk(content)
        
        # Enforce STM Capacity Limit (Miller's Law)
        if len(self.stm) >= self.stm_capacity:
            # Drop the item with the lowest strength (displacement/forgetting)
            weakest_chunk = min(self.stm, key=lambda c: c.strength)
            self.stm.remove(weakest_chunk)
            print(f"⚠️ STM Capacity ({self.stm_capacity}) exceeded! Forgotten/Displaced: '{weakest_chunk.content}'")

        self.stm.append(new_chunk)
        print(f"➕ Added to STM: '{content}'")

    def rehearse(self, content):
        """Rehearsing an item refreshes its strength and increments rehearsal count."""
        for chunk in self.stm:
            if chunk.content == content:
                chunk.strength = 1.0  # Refresh strength
                chunk.rehearsal_count += 1
                print(f"🔄 Rehearsed: '{content}' (Count: {chunk.rehearsal_count})")
                
                # Check for consolidation into Long-Term Memory
                if chunk.rehearsal_count >= self.ltm_threshold:
                    chunk.in_ltm = True
                    self.ltm.append(chunk)
                    self.stm.remove(chunk)
                    print(f"🧠 CONSOLIDATED TO LTM: '{content}'")
                return
        
        print(f"❓ Rehearsal failed: '{content}' is not currently in STM.")

    def tick_time(self):
        """Simulates time passing: STM items decay. Unrehearsed weak items fade away."""
        print("\n--- Time Passes (Decay Step) ---")
        to_forget = []
        for chunk in self.stm:
            chunk.strength -= self.decay_rate
            if chunk.strength <= 0:
                to_forget.append(chunk)
        
        for chunk in to_forget:
            self.stm.remove(chunk)
            print(f"💨 Forgotten due to decay: '{chunk.content}'")

    def display_memory(self):
        print("\n=== CURRENT MEMORY STATE ===")
        print(f"Short-Term Memory ({len(self.stm)}/{self.stm_capacity}):")
        for item in self.stm:
            print(f"  - {item}")
        print(f"Long-Term Memory ({len(self.ltm)} items):")
        for item in self.ltm:
            print(f"  - {item.content}")
        print("===========================\n")


# --- Demonstration ---
if __name__ == "__main__":
    # Initialize system with standard Miller capacity of 7
    brain = CognitiveMemorySystem(stm_capacity=7, decay_rate=0.3, ltm_threshold=3)

    # 1. Fill STM up to capacity
    digits = ["9", "4", "7", "1", "3", "8", "2"]
    for d in digits:
        brain.add_chunk(d)

    brain.display_memory()

    # 2. Exceed capacity (Miller's limit: overflow displacing weakest item)
    brain.add_chunk("5")
    brain.add_chunk("6")

    # 3. Rehearse specific items so they don't decay and eventually enter LTM
    brain.rehearse("5")
    brain.rehearse("5")
    brain.rehearse("5")  # Moves '5' to LTM

    # 4. Simulate time passing and decay
    brain.tick_time()
    brain.display_memory()