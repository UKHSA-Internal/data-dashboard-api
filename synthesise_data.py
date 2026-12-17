from enum import Enum
import questionary
from questionary import Style

from validation.enums import ParentTheme, ChildTheme, Topic

# --- Styling ---
custom_style = Style([
    ("qmark", "fg:#ff9d00 bold"),
    ("question", "bold"),
    ("pointer", "fg:#00ffff bold"),
    ("highlighted", "fg:#ffffff bg:#444444 bold"),
    ("opt_even", "fg:#00d7ff"),
    ("opt_odd", "fg:#ffaf00"),
    ("back_btn", "fg:#ff5f5f italic"),
])


# --- Helper to extract (name, value) pairs from either Enum or plain class ---
def get_options(target_cls):
  if isinstance(target_cls, type) and issubclass(target_cls, Enum):
    return [(m.name, m.value, m) for m in target_cls]
  # Handles plain classes like _TriangleTheme / _Dorrito
  return [
      (k, v, v)
      for k, v in vars(target_cls).items()
      if not k.startswith("_") and not callable(v)
  ]


# --- Interactive Prompt Helper ---
def prompt_layer(title, options, allow_back=False):
  choices = []
  for idx, (name, label, raw_obj) in enumerate(options):
    row_style = "class:opt_even" if idx % 2 == 0 else "class:opt_odd"
    choices.append(
        questionary.Choice(
            title=[(row_style, str(label))],
            value=(name, label, raw_obj),
        )
    )

  if allow_back:
    choices.append(
        questionary.Choice(title=[("class:back_btn", "← Back")], value="BACK")
    )

  return questionary.select(
      title, choices=choices, style=custom_style, use_indicator=True
  ).ask()


# --- Main Menu Builder ---
def build_hierarchy_menu(parent_enum, child_lookup_enum, topics_lookup_enum):
  step = 1
  selections = {}

  while True:
    # LAYER 1: ParentTheme (e.g., TRIANGLE -> "Triangle")
    if step == 1:
      res = prompt_layer(
          "Step 1 - Select Parent Theme:",
          get_options(parent_enum),
          allow_back=False,
      )
      if res is None:
        return None
      selections["parent"] = res
      step = 2

    # LAYER 2: ChildTheme lookup via Parent's .name (e.g., ChildTheme["TRIANGLE"].value -> _TriangleTheme)
    elif step == 2:
      parent_name, parent_label, _ = selections["parent"]
      child_container = child_lookup_enum[parent_name].value

      res = prompt_layer(
          f"[{parent_label}] Step 2 - Select Sub-Theme:",
          get_options(child_container),
          allow_back=True,
      )
      if res is None:
        return None
      if res == "BACK":
        step = 1
        continue

      selections["child"] = res
      step = 3

    # LAYER 3: Topics lookup via Child's .name (e.g., Topics["DORRITO"].value -> _Dorrito)
    elif step == 3:
      _, parent_label, _ = selections["parent"]
      child_name, child_label, _ = selections["child"]
      topic_container = topics_lookup_enum[child_name].value

      res = prompt_layer(
          f"[{parent_label} > {child_label}] Step 3 - Select Topic:",
          get_options(topic_container),
          allow_back=True,
      )
      if res is None:
        return None
      if res == "BACK":
        step = 2
        continue

      selections["topic"] = res
      return selections


# --- Run ---
if __name__ == "__main__":
  # Pass your three root classes directly
  result = build_hierarchy_menu(ParentTheme, ChildTheme, Topic)

  if result:
    questionary.print("\n--- Final Selection ---", style="bold fg:#00ff87")
    for layer, (name, label, obj) in result.items():
      questionary.print(
          f"{layer.title()}: {name} ('{label}')", style="fg:#00d7ff"
      )