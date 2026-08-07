\# Constants Framework



`backend/core/constants`



Reusable constants for all Aryntra projects.



\---



\# Purpose



The Constants Framework provides a centralized location for reusable constants, enumerations, and default values shared across the Aryntra ecosystem.



Its objectives are to:



\- Eliminate magic values.

\- Improve readability.

\- Promote consistency.

\- Provide strongly typed shared values.

\- Remain completely domain independent.



The framework contains only reusable framework-level constants.



Business-specific constants belong inside consuming applications.



\---



\# Architecture



```text

core/constants/

├── \_\_init\_\_.py

├── api.py

├── environments.py

├── defaults.py

└── README.md

```



\---



\# Responsibilities



\## api.py



Contains reusable API-related constants.



Examples



\- HttpMethod

\- HttpStatus

\- ContentType



\---



\## environments.py



Contains runtime environment constants.



Examples



\- EnvironmentName

\- LogLevel



\---



\## defaults.py



Contains reusable default values.



Examples



\- PaginationDefaults

\- TimeoutDefaults

\- RetryDefaults



\---



\## \_\_init\_\_.py



Expose the public constants API.



Consumers should simply import:



```python

from backend.core.constants import HttpStatus

```



\---



\# Usage



```python

from backend.core.constants import (

&#x20;   HttpMethod,

&#x20;   HttpStatus,

&#x20;   ContentType,

&#x20;   EnvironmentName,

&#x20;   LogLevel,

&#x20;   PaginationDefaults,

&#x20;   TimeoutDefaults,

&#x20;   RetryDefaults,

)



if response\_code == HttpStatus.NOT\_FOUND:

&#x20;   pass

```



\---



\# Available Constants



| Class | Module | Purpose |

|-------|--------|---------|

| HttpMethod | api.py | HTTP method strings |

| HttpStatus | api.py | HTTP status codes |

| ContentType | api.py | Content-Type values |

| EnvironmentName | environments.py | Runtime environments |

| LogLevel | environments.py | Logging levels |

| PaginationDefaults | defaults.py | Pagination defaults |

| TimeoutDefaults | defaults.py | Timeout defaults |

| RetryDefaults | defaults.py | Retry defaults |



\---



\# Design Principles



The Constants Framework follows:



\- Clean Architecture

\- Domain Independence

\- Strong Typing

\- No Business Logic

\- Reusability



\---



\# Design Constraints



The Constants Framework must remain independent of:



\- Flask

\- FastAPI

\- Database Layer

\- Decision Engine

\- AI Providers

\- Business Logic



Other framework modules may depend upon the Constants Framework.



The Constants Framework must not depend upon any other framework module.



\---



\# Adding New Constants



When introducing a new constant:



1\. Place it in the correct module.

2\. Group related constants together.

3\. Document it.

4\. Export it through `\_\_init\_\_.py`.

5\. Add unit tests.



\---



\# Acceptance Criteria



The framework is complete when:



\- Constants are grouped logically.

\- No magic values remain.

\- Public API is documented.

\- Unit tests pass.

\- Framework remains domain agnostic.



\---



\# Future Enhancements



Potential future additions include:



\- MIME type catalog

\- Date \& time formats

\- Regex constants

\- Feature flags

\- Internationalisation constants



\---



\# Summary



The Constants Framework provides reusable, centralized constants that improve consistency, readability, and maintainability across all Aryntra projects.

