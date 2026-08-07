\# Core



The Core module contains framework-wide infrastructure shared across every Aryntra application.



It intentionally contains no business logic.



\---



\## Modules



\### config/



Configuration management.



Examples:



\- Environment loading

\- Settings

\- Feature flags



\---



\### logging/



Logging infrastructure.



Examples:



\- Logger configuration

\- Structured logging

\- Log formatting



\---



\### exceptions/



Shared exception hierarchy.



Examples:



\- ValidationError

\- ConfigurationError

\- FrameworkError



\---



\### constants/



Framework-wide constants.



Examples:



\- Default values

\- Enums

\- Shared identifiers



\---



\## Rule



Core modules should never depend on application-specific code.

