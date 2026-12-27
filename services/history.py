from collections.abc import MutableMapping


def initialize(state: MutableMapping) -> None:
    for key, value in {"history": [], "result": None, "selected_input": None,
                       "route": "Beranda", "input_generation": 0}.items():
        if key not in state:
            state[key] = value


def save_result(state: MutableMapping, result: dict) -> None:
    if not any(row["id"] == result["id"] for row in state["history"]):
        state["history"] = [result, *state["history"]]
    state["result"] = result


def remove_result(state: MutableMapping, record_id: str) -> None:
    state["history"] = [row for row in state["history"] if row["id"] != record_id]


def clear_history(state: MutableMapping) -> None:
    state["history"] = []


def reset_input(state: MutableMapping) -> None:
    state["selected_input"] = None
    state["result"] = None
    state["input_generation"] += 1
