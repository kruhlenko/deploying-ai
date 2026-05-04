MAX_TURNS = 20

def create_memory() -> list:
    return []

def add_turn(memory: list, role: str, content: str) -> None:
    memory.append({"role": role, "content": content})


def get_history(memory: list) -> list:
    sliced = memory[-MAX_TURNS:]
    flat = []
    for item in sliced:
        if isinstance(item, list):
            flat.extend(item)
        else:
            flat.append(item)
    return flat


def reset_memory(memory: list) -> None:
    memory.clear()
