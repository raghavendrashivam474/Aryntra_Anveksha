# Utility Framework

`backend/utils`

Generic, reusable utility functions for all Aryntra projects.

---

## Modules

| Module          | Purpose                              |
|-----------------|--------------------------------------|
| `validators.py` | Boolean validation functions         |
| `parsers.py`    | Type-safe parsing with safe defaults |
| `converters.py` | Format and type conversions          |
| `helpers.py`    | General-purpose utility functions    |

---

## Usage

```python
from backend.utils import is_valid_email, parse_bool, to_snake_case
from backend.utils import generate_id, chunk, safe_get

# Validate
is_valid_email("user@example.com")   # True
is_valid_email("not-an-email")       # False

# Parse
parse_bool("yes")                    # True
parse_int("42")                      # 42
parse_list("a, b, c")               # ["a", "b", "c"]

# Convert
to_snake_case("CamelCase")          # "camel_case"
bytes_to_human(1048576)             # "1.0 MB"
truncate("Hello, world!", 8)        # "Hello..."

# Helpers
generate_id("req")                  # "req_a1b2c3..."
chunk([1,2,3,4,5], 2)              # [[1,2],[3,4],[5]]
safe_get({"a": {"b": 1}}, "a","b") # 1
